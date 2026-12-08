#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <U8g2lib.h>
#include <Adafruit_NeoPixel.h>
#include <FaderBuddyHost.h>
#include "haptics.h"

using namespace console_knob;
using namespace faderbuddy;
namespace {
HardwareSerial haptic(1);
Parser parser;
U8G2_SSD1309_128X64_NONAME0_F_4W_HW_SPI oled(U8G2_R0,10,13,14);
WireTransport t0(Wire,0x20),t1(Wire,0x21),t2(Wire,0x22),t3(Wire,0x23);
ArduinoPlatform platform;
FaderBuddy f0(t0,platform),f1(t1,platform),f2(t2,platform),f3(t3,platform);
FaderBuddy* const channels[]={&f0,&f1,&f2,&f3};
Adafruit_NeoPixel p0(30,6,NEO_GRBW+NEO_KHZ800),p1(30,7,NEO_GRBW+NEO_KHZ800),
    p2(30,15,NEO_GRBW+NEO_KHZ800),p3(30,16,NEO_GRBW+NEO_KHZ800);
Adafruit_NeoPixel* const bars[]={&p0,&p1,&p2,&p3};
constexpr uint8_t keys[]={17,18,8,9};
constexpr uint8_t preset[4][4]={{32,64,96,128},{180,140,100,60},{0,84,168,252},{128,128,128,128}};
struct Switch { bool raw=false, stable=false; uint32_t changed=0, began=0; };
Switch sw[4];
Profile mode=Profile::Master;
uint8_t master=12, scene=0, seq=0, state=0;
uint32_t heartbeat=0, response=0, displayAt=0, pixelsAt=0, acceptAt=0;
bool enabled=false;  // Explicit serial 'h' enables requests on first article.

bool online(const FaderBuddy& f) {
    return !f.is_awaiting_device() && !f.is_bootloader_resident() && !f.is_incompatible();
}
void recall(uint8_t s) {
    scene=s;
    // Only explicit button action recalls a preset. No motion at boot or just
    // because the motor knob has crossed a scene detent.
    for (unsigned i=0;i<4;++i)
        if (online(*channels[i])) channels[i]->remote_move_to(preset[s][i],0,128);
}
void switches(uint32_t now) {
    for (unsigned i=0;i<4;++i) {
        const bool raw=!digitalRead(keys[i]);
        auto &k=sw[i];
        if (raw!=k.raw) { k.raw=raw; k.changed=now; }
        if (raw==k.stable || now-k.changed<25) continue;
        k.stable=raw;
        if (raw) k.began=now;
        else if (i==3 && now-k.began>=650) {
            if (mode==Profile::Scenes) { recall(scene); mode=Profile::Master; }
            else mode=Profile::Scenes;
            acceptAt=now;
        } else {
            recall(i);
            if (mode!=Profile::Master) { mode=Profile::Master; acceptAt=now; }
        }
    }
}
void io(uint32_t now) {
    Frame f;
    for (int i=0;i<48 && haptic.available();++i)
        if (parser.read(haptic.read(),knob_tag,f)) {
            const uint8_t lag=seq-f.seq;
            if (lag>5) continue;
            response=now; state=f.flags;
            if (!(state&Active) || f.mode!=static_cast<uint8_t>(mode) || now-acceptAt<75) continue;
            if (mode==Profile::Master && f.value<=20) master=f.value;
            if (mode==Profile::Scenes && f.value<=3) scene=f.value;
        }
    if (now-response>watchdog_ms) state=0;
    if (now-heartbeat<25) return;
    heartbeat=now;
    uint8_t b[frame_size];
    encode({host_tag,++seq,static_cast<uint8_t>(mode), mode==Profile::Master?master:scene,
            static_cast<uint8_t>(enabled)},b);
    if (haptic.availableForWrite()>=frame_size) haptic.write(b,frame_size);
}
void meters(uint32_t now) {
    if (now-pixelsAt<33) return;
    pixelsAt=now;
    for (unsigned i=0;i<4;++i) {
        auto &b=*bars[i];
        const unsigned rows=online(*channels[i])?(channels[i]->get_last_state().position*10u+127)/255:0;
        // One RGBW white component at no more than 48/255 for bring-up.
        for (unsigned j=0;j<30;++j) b.setPixelColor(j,0,0,0,j<rows*3?master*48/20:0);
        b.show();
    }
}
void screen(uint32_t now) {
    if (now-displayAt<100) return;
    displayAt=now;
    oled.clearBuffer();
    oled.setFont(u8g2_font_6x12_tf);
    char line[24];
    snprintf(line,sizeof line,"MASTER %3u%%  %s",master*5u,(state&Fault)?"FAULT":(state&Active)?"HAPTIC":"OFF");
    oled.drawStr(0,11,line);
    snprintf(line,sizeof line,mode==Profile::Scenes?"PREVIEW %c (hold D)":"PRESET %c",'A'+scene);
    oled.drawStr(0,29,line);
    for (unsigned i=0;i<4;++i) {
        if (online(*channels[i])) snprintf(line,sizeof line,"%3u",channels[i]->get_last_state().position*100u/255u);
        else snprintf(line,sizeof line," --");
        oled.drawStr(i*30,50,line);
    }
    oled.sendBuffer();
}
}
void setup() {
    Serial.begin(115200);
    haptic.begin(115200,SERIAL_8N1,41,40);
    for (auto k:keys) pinMode(k,INPUT_PULLUP);
    Wire.begin(4,5,100000);
    Wire.setTimeOut(5);
    SPI.begin(12,-1,11,10);
    oled.begin();
    for (auto *b:bars) { b->begin(); b->clear(); b->show(); }
    for (auto *f:channels) { f->set_poll_interval(20); f->begin(); }
    Serial.println("Console: h enables haptic requests, x disables. Preset buttons directly recall A-D.");
}
void loop() {
    if (Serial.available()) {
        const int c=Serial.read();
        if (c=='h') enabled=true;
        if (c=='x') enabled=false;
    }
    const auto now=millis();
    io(now);
    switches(now);
    for (auto *f:channels) f->loop();
    meters(now);
    screen(now);
}
