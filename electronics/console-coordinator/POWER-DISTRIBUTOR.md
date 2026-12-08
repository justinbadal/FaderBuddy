# Console power distributor — separate box, not on the PCB

**Physical location:** put an insulated, ventilated, low-voltage project box behind the console. The three DC converters, fused outputs, and return bus live in that box. They are not in the printed console or on the Rev C carrier, and JLC does not build this box. The external 12 V supply feeds the box through a keyed DC connector. Bring the labeled power branches into the rear of the console through strain relief. The printed rear opening is a cable entry, not a power-supply mount. No mains wiring goes in the console or this box.

## Buy and wire the distro box

| Label | Suggested implementation | Feeds |
| --- | --- | --- |
| `12V IN` | One regulated 12 V / 12.5 A external supply; current-rated keyed DC connector, suitably rated DC main switch, main fuse and strain relief | Inputs of the three converters |
| `5V LED` | Mean Well **RSD-60G-5**, 5 V / 12 A, subject to low-input-voltage/temperature derating. One WAGO **221-415** positive splitter (one converter input wire to splitter, four separately fused outputs) | `L1 +5V` through `L4 +5V`. Fuse each positive branch near the splitter. |
| `6V FADER` | Pololu **D42V110F6** (#5673), 6 V converter. Confirm output capability at 12 V input with the chosen cooling and a separate four-way fused positive splitter | `M1 +6V` through `M4 +6V`, to the individual MF100T PCBs. Use 6 V only for a motor that is rated for it. |
| `5V AUX` | Pololu **D24V50F5** (#2851), 5 V converter with two separately fused positive branches | `LOGIC +5V` to coordinator **J30** (VH); `KNOB +5V` to SparkFun USB-C via a separate reachable DC cut-off. |
| `0V RETURN` | Covered DC common busbar, at least **16 individually usable terminations**, suitable for aggregate current; mechanical fixation, not a bundle of wire twists | Supply return, required converter returns (including the isolated LED converter output return), and each load's own return. Do not connect any positive output to the bus. |

Use one fuse holder per positive output branch (4 LED + 4 motor + 2 auxiliary) and input protection. DC-rated holders, wiring, switches and connectors must be sized together: the branch fuse must protect the **smallest conductor or connector** on that branch. The per-rail supply allocations are design budgets, not measured current or final fuse ratings. Use a current-limited first startup and confirm converter derating, rail droop and regeneration at fader reversals. Do not use the 5 V logic feed or a USB host port for LED or fader power. Hold modules on standoffs, support the splices, cover live terminals, and keep the external box ventilated. Do not parallel 5 V converter outputs.

## Label the console-side harnesses

| Tag on both ends | Connects to | Pin order |
| --- | --- | --- |
| `L1 SIG`–`L4 SIG` | Coordinator J21–J24, JST XH **2-pin** | Pin 1 `G` = signal ground; pin 2 `D` = data. No power. |
| `L1 5V`–`L4 5V` | Distro-box fused 5 V LED output to the corresponding blade | Blade J1 **pins 1+2 = +5 V**, **3+4 = ground**. Connect the matching coordinator `D` to blade **pin 5**. Tie its `G` reference to the blade return. **Pin 6 = DOUT; leave open.** Use both supply pins and both return pins in the blade plug. |
| `M1 IO`–`M4 IO` | Coordinator J11–J14, 4-pin JST XH, to JST SH J4/J5 on the fader | GND, 3.3 V Vio, SDA, SCL. This is not motor power. |
| `M1 6V`–`M4 6V` | Separate motor power branch to J1 or J3 of that fader PCB | Pin 1 = Vmot, pin 2 = ground. **JP4 open**. |
| `LOGIC 5V` | Coordinator J30, physically different 2-pin **JST VH**, not XH | Pin 1 = +5 V, pin 2 = ground. Remove J31 power shunt for USB service. |
| `KNOB 5V` | SparkFun ROB-22132 USB-C power | Separate switched branch; coordinator J6 = UART and signal ground only. |

The connector housing still needs pin-1 identification on the physical harness. A 2×3 drawing is a **pin-number assignment, not a front/back mating-face pinout**; confirm with a meter before powering. Route a data/ground pair to each blade. Its LED load return runs to the distro box on its own conductors; the small coordinator signal ground wire is not the LED load return.

Source references: [Mean Well RSD-60G-5](https://www.trcelectronics.com/products/mean-well-rsd-60g-5), [Pololu 6 V #5673](https://www.pololu.com/product/5673), [Pololu 5 V #2851](https://www.pololu.com/product/2851). This is a wiring and parts specification, not an assembled or qualified power distributor.
