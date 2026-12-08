#include <Arduino.h>
#include <Wire.h>
#include <driver/gpio.h>
#include <SimpleFOC.h>
#include "haptics.h"

using namespace console_knob;
namespace {
constexpr int standby = 5, diag = 34, rx = 14, tx = 13;
constexpr uint8_t hall = 0x22;
// Exact OT-EM3215D2450Y1R-BEZE datasheet: eight magnetic poles.
BLDCMotor motor(4);
BLDCDriver6PWM driver(16,17,18,23,19,33,standby);
HardwareSerial link_uart(2);
Link controllerLink;
Parser parser;
Detents detents;
bool calibrated = false, fault = false, armed = false, running = false;
uint32_t last_sample = 0, sent = 0;
int16_t selected = 0;

void gateOff() { digitalWrite(standby, LOW); }
void trip() { gateOff(); fault = true; calibrated = false; armed = false; }

bool readRegs(uint8_t reg, uint8_t* out, uint8_t n) {
    Wire.beginTransmission(hall);
    Wire.write(reg);
    if (Wire.endTransmission(false)) return false;
    if (Wire.requestFrom(hall,n) != n) return false;
    for (unsigned i=0; i<n; ++i) out[i]=Wire.read();
    return true;
}
bool updateReg(uint8_t reg, uint8_t mask, uint8_t val) {
    uint8_t old;
    if (!readRegs(reg,&old,1)) return false;
    Wire.beginTransmission(hall);
    Wire.write(reg);
    Wire.write((old & ~mask)|(val & mask));
    return Wire.endTransmission() == 0;
}

struct HallSensor : Sensor {
    float reading = 0, temperature = 0;
    uint8_t sequence = 0xff;
    uint32_t fresh = 0;
    bool check() {
        uint8_t b[9];
        if (!readRegs(0x10,b,sizeof b)) return false;
        auto get = [&](int i) { return static_cast<int16_t>((b[i] << 8) | b[i+1]); };
        if (b[8] & 0x02) return false;
        if (!(b[8] & 0x01) && sequence == 0xff) return false;
        temperature = 25.f+(get(0)-17508)/60.1f;
        const float x=get(2), y=get(4);
        const float mag=x*x+y*y;
        // Broad raw-field sanity limits. Verify field trajectory on this exact kit.
        if (temperature < -10 || temperature > 55 || mag < 500.f*500.f ||
            std::fabs(x) > 32000 || std::fabs(y) > 32000) return false;
        const uint8_t n=b[8] >> 5;
        if (n != sequence) { sequence=n; fresh=millis(); }
        if (millis()-fresh > 15) return false;
        reading=std::atan2(y,x);
        if (reading < 0) reading+=turn;
        return true;
    }
    void initializeTracking() { Sensor::init(); }
    float getSensorAngle() override {
        if (!check()) trip();
        return reading;
    }
} sensor;

void stop() {
    if (running) motor.disable();
    gateOff();
    running=false;
    detents.profile=Profile::Off;
}

void commission() {
    stop();
    if (fault || controllerLink.enabled(millis())) { Serial.println("Disable host first; reboot after faults."); return; }
    if (calibrated) { armed=true; Serial.println("Armed."); return; }
    if (!sensor.check() || digitalRead(diag)) { trip(); return; }
    sensor.initializeTracking();
    if (fault || !driver.init()) { trip(); return; }
    motor.linkDriver(&driver);
    motor.linkSensor(&sensor);
    motor.voltage_limit=volts_max;
    motor.voltage_sensor_align=0.25f;
    motor.controller=MotionControlType::torque;
    motor.init(); // SimpleFOC 2.3.3: void; initFOC and pole-pair checks below gate operation.
    if (!motor.initFOC() || !motor.pp_check_result || fault || digitalRead(diag)) {
        trip(); motor.disable();
        Serial.println("Alignment, pole-pair check, or hardware diagnostic failed.");
        return;
    }
    motor.disable(); gateOff(); calibrated=armed=true;
    Serial.println("Calibrated and armed for this boot. Use a to disarm.");
}
}

void setup() {
    pinMode(standby,OUTPUT); gateOff();
    pinMode(diag,INPUT);
    Serial.begin(115200);
    link_uart.begin(115200,SERIAL_8N1,rx,tx);
    // Keep the UART pin matrix mapping and switch the pad to open-drain.
    if (gpio_set_direction(static_cast<gpio_num_t>(tx), GPIO_MODE_OUTPUT_OD) != ESP_OK) trip();
    Wire.begin(21,22,400000);
    Wire.setTimeOut(3);
    // TMAG5273: X/Y, temperature and continuous measurement, preserve other bits.
    if (!updateReg(0x02,0xf0,0x30) || !updateReg(0x07,0x01,0x01) ||
        !updateReg(0x01,0x03,0x02)) trip();
    driver.voltage_power_supply=3.3f; // ROB-22132's stock motor regulator
    driver.voltage_limit=3.3f;
    Serial.println("Motor off. c = supervised calibration/arm; a = disarm; ? = Hall report.");
}
void loop() {
    if (Serial.available()) {
        const int c=Serial.read();
        if (c=='c') commission();
        if (c=='a') { armed=false; stop(); }
        if (c=='?') {
            const bool ok=sensor.check();
            Serial.printf("hall=%d angle=%.3f sensor_temp=%.1f fault=%d\n",ok,sensor.reading,sensor.temperature,fault);
        }
    }
    Frame f;
    for (int i=0;i<32 && link_uart.available();++i)
        if (parser.read(link_uart.read(),host_tag,f)) controllerLink.accept(f,millis());
    const uint32_t now=millis();
    if (!fault && calibrated && digitalRead(diag)) trip();
    if (running && (!controllerLink.live(now) || micros()-last_sample > 10000)) { armed=false; stop(); }
    if (!armed || fault || !controllerLink.enabled(now)) stop();
    else {
        if (!running) {
            // Reacquire the shaft position with the gate off before engaging.
            sensor.update();
            if (!fault) { motor.enable(); running=true; }
        }
        if (running && !fault) {
            last_sample=micros();
            motor.loopFOC();
            const auto profile=static_cast<Profile>(controllerLink.command.mode);
            if (detents.profile!=profile)
                detents.reset(profile,motor.shaftAngle(),controllerLink.command.value);
            const auto o=detents.update(motor.shaft_angle,motor.shaft_velocity);
            selected=o.index;
            if (fault) stop(); else motor.move(o.volts);
        }
    }
    if (now-sent >= 25) {
        sent=now;
        uint8_t out[frame_size];
        encode({knob_tag,controllerLink.command.seq,static_cast<uint8_t>(detents.profile),
            static_cast<uint8_t>(selected),static_cast<uint8_t>((armed?Ready:0)|(running?Active:0)|(fault?Fault:0))},out);
        if (link_uart.availableForWrite() >= frame_size) link_uart.write(out,frame_size);
    }
}
