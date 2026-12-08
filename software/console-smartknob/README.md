# Console V2 firmware: real SmartKnob haptics

Two ESP32s total: the console's ESP32-S3 is the host, and the [SparkFun ROB-22132](https://www.sparkfun.com/products/22132) is the knob. The module already has the gimbal motor, TMAG5273 angle sensor, ESP32 and TMC6300. Its local FOC loop does not depend on the host refreshing an OLED or LED blade. Keep the original MF100T ATtiny boards and bare LED blades; no extra ESP32 per fader or bar. This is first-article firmware, not a calibrated production controller.

## Connection and power

| Console carrier | SparkFun ROB-22132 |
| --- | --- |
| J6.1 GND | GND |
| J6.2, ESP32-S3 GPIO40 through **1 kΩ** | GPIO14, UART RX, labeled JTAG TMS |
| J6.3, ESP32-S3 GPIO41 with **4.7 kΩ pull-up to host 3.3 V** | GPIO13, open-drain UART TX, labeled JTAG TCK |
| No power on J6 | Dedicated switched, current-limited **5 V via ROB USB-C** |

GPIO13/14 also connect to the SparkFun on-board auxiliary buttons. Don't use those buttons in the console. Open drain on GPIO13 and the series resistor on GPIO14 avoid a hard output short if a button is accidentally pressed. Power the host and module before enabling the UART/haptics; don't hot-plug J6. Do not inject the 6 V fader rail into the knob. The module uses its own stock **3.3 V motor rail**. Keep the dedicated knob power cut-off accessible while testing. A serial `x` is a software stop, not the hardware cut-off.

Provision a separate 5 V / 2 A knob branch **for supply sizing only**. Start first-article testing with a current-limited supply and measure module input idle, alignment and instructed stalls. The ROB power budget is separate from the 5 V blade load. The sidecar voltage limit (0.35 V torque request, 0.25 V alignment) is **not a phase-current limit**; motor current and torque must be measured before any gain or voltage increase. The temperature monitor reads the Hall IC die, not the winding. A completed hardware design still needs the input power cut-off, final current limits and verified fault behavior.

## Bring-up

1. Build with `pio run` from this folder; environments `knob` (ESP32 on the SparkFun board) and `host` (ESP32-S3 DevKitC-1). Upload individually to the correct unpowered-to-motion unit using `pio run -e knob -t upload` / `-e host`, with power connector and motor rail conditions checked first. The sources are compatible with the [routed Rev C coordinator](../../electronics/console-coordinator/README.md).
2. First boot **without the cap installed**. Check `?` on the knob's USB serial at 115200. With the driver gated off, manually sweep the rotor: verify near-full angular range, no flips/dropouts and sane die temperature. The ROB firmware uses four pole pairs from the exact OT-EM3215D2450Y1R-BEZE datasheet (8 magnetic poles), not the vendor open-loop example's generic 7. The SimpleFOC pole-pair check must pass; stop if the hardware is a different variant.
3. Keep the host off (`x`) and the motor unobstructed. Issue `c` on the knob USB serial for supervised FOC alignment. It moves during calibration. Alignment and local arming are deliberate and **not persisted**; reboot/fault never automatically aligns. `a` disarms. After alignment, use `h` on the host serial to begin heartbeat requests. Cut knob power if direction, heat, vibration, or current is abnormal. With the knob running, disconnect host UART or stop the host and verify the motor goes limp. Re-arm locally after a timeout.
4. Normal UI: turn through 21 master detents (0–100% in 5% steps). Four normal button taps recall A–D directly. Hold D to enter four-position scene preview, and hold D again to apply the selected scene. Rotation alone never moves the faders in preview. Neither boot nor attaching the knob recalls a scene. The host firmware draws fader positions on the SPI OLED and on each blade; the bring-up pattern limits output to a single RGBW white channel at up to 48/255. Confirm the actual pixel order and current before changing the limit. Use four simple normally-open presets without LED pins; see the mechanical notes for the stock switch.

## Digital checks and guardrails

`g++ -std=c++11 -Wall -Wextra -Werror -Iinclude test_haptics.cpp -o /tmp/test-haptics && /tmp/test-haptics` checks detent centering, hysteresis, range, clamping, saturated end stops, damaged-frame recovery and heartbeat timeout including clock wrap. Frames are fixed 7 bytes with direction tags, sequence, CRC-8 and a 150 ms watchdog. The receiver rejects duplicate live sequences; bad Hall samples, stale conversions, active-high DIAG, and sensor temperature above 55 °C deassert gate enable. This firmware is not a certified safety controller. Commissioning requires proving the physical power switch and measuring real current/temperature, latency, and stationary torque without and with the cap.
