# Console coordinator — Rev C routed carrier

Open `console-coordinator.kicad_pro` in KiCad 10. The **90 × 62 mm two-layer PCB** is the console's physical coordinator. It sockets an [ESP32-S3-DevKitC-1 v1.1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) using two 1×22, 2.54 mm female headers with **22.86 mm row spacing**, pin 1 at the antenna end. The DevKit antenna overhangs the carrier. Fit the screws under the module before inserting it. Populate through-hole JST XH signal headers, the distinct 3.96 mm JST VH power header, and hand-solder the eight 0805 passives from the [BOM](BOM.csv); the Gerbers are for bare board ordering (1.6 mm FR-4, 1 oz copper), not turnkey assembly.

**This is a logic-only carrier, not the power distribution board.** For the **single-cable V4**, the power and fuses are in the [internal power bay](../../mechanical/console-v4-usbc/README.md). The [external distributor](POWER-DISTRIBUTOR.md) is only for legacy V3. Solder-side silk labels each connector pad; `NC` marks unwired DevKit pads. The controller gets regulated 5 V via J30, and the module sources 3.3 V logic. Motors, LEDs, and the haptic unit have separately fused power branches from a low-voltage distributor. No motor current or Blade 5 V is routed through this PCB. Connect grounds at the distribution point and keep power returns separate from signal cables. Remove the J31 shunt before powering/programming the DevKit by USB. Do not hot-plug loads or apply unregulated 12 V to J30.

| Port | Pin order, pin 1 first | Connection |
| --- | --- | --- |
| J11–J14 | GND, 3.3 V Vio, SDA, SCL | Fader J4/J5 (JST-SH harness). Separate regulated motor supply to fader J1 or J3: **pin 1 Vmot, pin 2 GND**. JP4 open; 0x20–0x23. |
| J21–J24 | GND, data | RGBW30 blade J1: data **pin 5**, ground **pins 3/4**. Feed separately fused LED 5 V to **pins 1/2**. Leave DOUT pin 6 disconnected. |
| J3 | 3.3 V, GND, MOSI, SCLK, CS, DC, RST | Waveshare 25742 OLED, wire by signal name. |
| J5 | A, B, C, D, GND | Four plain SPST-NO momentary preset switches, with common ground. |
| J6 | GND, host TX, host RX | SparkFun ROB-22132, GPIO14 RX / GPIO13 open-drain TX. The series resistor and pull-up are on the board. Its separate switched/current-limited 5 V feed goes to the ROB USB-C. |
| J30 / J31 | J30: regulated 5 V, GND (JST VH). J31: removable shunt | Logic supply only. The shunt disconnects external 5 V during USB service. |

Firmware is in [software/console-smartknob](../../software/console-smartknob/README.md). DevKit GPIO4/5 serve I²C, GPIO6/7/15/16 the LEDs, GPIO17/18/8/9 the presets, GPIO10–14 the OLED, and GPIO40/41 the haptic UART. Keep I²C short, start at 100 kHz. Four nominal 10 kΩ pull-ups in parallel give 2.5 kΩ, so the carrier adds none. Each blade already buffers its data input locally with an AHCT gate; the carrier supplies a 330 Ω resistor at the source. Verify the Vio rail stays regulated with the display and peripherals attached.

## Power to plan outside the carrier

- **LED:** 5 V rail, 12 A converter target, based on a conservative 9.6 A budgeting allowance for 120 RGBW emitters (not a measured load). Confirm voltage at the blades and wire both supply/return pins on each blade.
- **Faders:** 6 V motor rail, 8 A converter target subject to the real fader motor rating and transient current. The ATtiny/DRV8837 boards remain local. Guard regeneration overshoot during stops/reversals.
- **Logic:** regulated 5 V / 1 A provisional. Carrier feeds the module's regulator; never daisy chain Vmot through this feed.
- **SmartKnob:** its own fused, switched, current-limited 5 V branch via USB-C (up to 2 A provisional supply allocation, **not** a motor current setting).

A 12 V / 12.5 A external supply is an initial sizing target for the complete console after conversion and derating. Keep mains outside the printed case. Use independently sized fuses, keyed connectors, and conductors; do not route motor or LED load through the XH **signal** ports. Use supervised first motor power-up and the knob's physical cut-off. This is a first article, not hardware-validated current, noise, thermal or safety performance.

## Reproduce / checks

1. `python3 build_schematic.py && python3 verify_schematic.py` regenerates the schematic/symbol library and compares the KiCad XML netlist to the pin contract.
2. `python3 build_pcb.py /tmp/coordinator-work` (KiCad's `pcbnew` Python) writes placement and `.dsn`. Route with FreeRouting CLI 2.6.0: `freerouting-cli -de /tmp/coordinator-work/coordinator.dsn -do /tmp/coordinator-work/coordinator.ses -mp 18 -mt 2`.
3. `python3 finish_pcb.py /tmp/coordinator-work console-coordinator.kicad_pcb` imports tracks and fills the ground zones. Check with `kicad-cli pcb drc --schematic-parity --exit-code-violations console-coordinator.kicad_pcb`.

The checked-in layout has zero DRC violations, zero unconnected items, and zero schematic parity mismatches. Its populated STEP is integrated into the [V3 underframe](../../mechanical/console-v3/README.md). The PCB intentionally has no bulk power distribution or custom motor drivers.
