# V5 coordinator pad map

Use **pad numbers**, not left/right when the board is flipped. The square pad marks pin 1. The component-side and solder-side views are supplied separately; the solder-side PDF is mirrored as viewed from the underside. `Coordinator-Pads.csv` lists every electrical pad, including both ESP32 socket rows and the individual SMT pads.

## DevKit installation: components and USB up

Solder **two 1×22 female 2.54 mm sockets on the coordinator's component side**. Plug in the genuine ESP32-S3-DevKitC-1 v1.1 with its **male pins pointing down**, the **components and USB-C receptacles facing up/away from the coordinator**, and the USB end toward the `USB >` silkscreen arrow. Do not turn the DevKit over or rotate it end-for-end. The USB sockets are on the DevKit's +X short edge, not underneath it or the console's external USB-C inlet.

Looking down on the assembled coordinator with `USB >` pointing right: **upper row = carrier J2 / Espressif J3**, **lower row = carrier J1 / Espressif J1**. **Pin 1 is on the left on both rows**, opposite USB. The pin names on top are the DevKit's original labels (numbers are GPIOs). Underneath, the same pads are marked with their console functions; `NC` means not wired on the carrier. The CSV lists both. Source: [Espressif DevKitC-1 v1.1 J1/J3 tables](https://documentation.espressif.com/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html).

Before powering up, use continuity mode to check **lower-row pin 21 = 5 V host feed**, **lower-row pin 22 = GND** at the USB end, and **upper-row pin 1 = GND** at the opposite end. Leave J31 open while supplying USB power directly to the DevKit.

## Output and power connectors

| Connector | Pad order by number | What it connects to |
|---|---|---|
| J21–J24 | **1 +5V, 2 +5V, 3 GND, 4 GND, 5 DIN, 6 NC** | One straight-through 2×3 cable to each existing RGBW30 blade. Both +5V and both GND conductors are used. DIN is the data going **into the blade**; pin 6 is DOUT on the blade but intentionally disconnected on this PCB. |
| J32 | **1 +5V, 2 +5V, 3 GND, 4 GND** | Regulated LED 5 V supply, not raw USB‑C voltage. Both positive and both return contacts must be used. The LED ground and logic ground bond at the power distribution point, not on this PCB. |
| J30 | **1 +5V, 2 GND** | Regulated **logic** 5 V, separate from the LED supply. |
| J31 | **1 5VIN, 2 OUT** | Removable shunt: pad 1 is J30's incoming logic 5 V; pad 2 powers the DevKit. Remove shunt before using the DevKit USB port. |
| F1–F4 | **1 LED 5V input, 2 fused channel output** | One fuse for each LED connector. The fuse itself is not polarized. |

## Signal connectors

| Connector | Pad order by number | What it connects to |
|---|---|---|
| J11–J14 | **1 GND, 2 3V3, 3 SDA, 4 SCL** | Fader logic power and I²C. **No motor supply** on these pins. |
| J3 | **1 3V3, 2 GND, 3 MOSI, 4 CLK, 5 CS, 6 DC, 7 RST** | SPI OLED: supply, return, data, clock, chip select, data/command, reset. |
| J5 | **1 A, 2 B, 3 C, 4 D, 5 GND** | Four preset switch inputs; each switch connects its input to the common ground. |
| J6 | **1 GND, 2 TX, 3 RX** | UART from the coordinator's perspective. TX goes to knob GPIO14 (RX); RX comes from knob GPIO13 (TX). No knob power on this connector. |
| J1 / J2 | ESP32-S3 DevKit socket rows | See the pad-by-pad CSV. `NC` means the carrier makes no connection there, not that the DevKit has no pin function. |

For the **separate power guard**, `J1.1/+` is raw DC from Pier42 and `J1.2/G` is ground; `J2.1/+` is protected 28 V out and `J2.2/G` is ground; `J3.1/EN` is SHDN, which the master switch's NC contact pulls to `J3.2/G` when off. See [POWER-AND-WIRING.md](POWER-AND-WIRING.md).
