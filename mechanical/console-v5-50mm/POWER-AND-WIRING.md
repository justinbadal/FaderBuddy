# V5 power, parts and first-article wiring

This is a buildable **first-article candidate**, not a tested supply. Order one set before ordering batches. Do not substitute the old V4 logic-only coordinator, the V4 LED jack board or the V4 power tray.

## Parts that change from V4

| Qty | Part | Notes |
|---:|---|---|
| 1 | [YINGAYOU B0HGCVV6RQ](https://www.amazon.com/dp/B0HGCVV6RQ) | Exterior flange, 305 mm overall and 25 mm flange. Electrical rating of this exact variant is unverified. **Do not energize through it unless 28 V / 5 A EPR or 240 W EPR support is documented.** EPR charger and e-marked 240 W source cable still required. For bench work connect to Pier42 directly with the case open, away from moving parts. |
| 1 | [Pier42 assembled 140 W EPR sink](https://lectronz.com/products/usb-c-pd-sink-epr) | Original module; keep the mounting tabs. Set 28 V / 5 A before connecting a charger. |
| 1 | APIELE B079HLLDYD latching 16 mm / 12 V ring | Rear power button. Controls the guard, not the full load. |
| 1 each | Pololu [5671](https://www.pololu.com/product/5671), [5673](https://www.pololu.com/product/5673), [4091](https://www.pololu.com/product/4091) | Separate **5.0 V** LED, nominal 6 V motors, 5 V auxiliary. Do not substitute 5672 (5.3 V). Use short low-entry lead dress and verify heatsinking/current at 28 V. |
| 1 each | Pololu [3778](https://www.pololu.com/product/3778), [4945](https://www.pololu.com/product/4945) | Motor shunt and switch-ring 12 V boost. Motor shunt starts at 7.0 V, set before connecting the motor rail; validate regeneration and peak/DCR heating. |
| 1 | Panasonic EEU-FR1C102 | Motor 1000 µF / 16 V reservoir, held horizontally with an insulating strap. Do not use the guard's 50 V capacitor as a substitute. |
| 1 | Sunon MF25100V1-1000U-A99 | 25 × 25 × 10 mm, 5 V rear exhaust. Retain at both ears with a tie clear of the rotor. Leave inlet slots under the case unobstructed (feet). |
| 1 | C&K 7301SYZQE | Internal knob service cutoff only. Opens VUSB and both UARTs; ground stays connected. |
| 4 | 2 A motor branch fuses | Inline ATO holders e.g. Littelfuse 01550300LXN, retain in loom. Fuse protects the wiring; prove actual MF100T voltage/current and driver stall protection. |
| 3 | AUX feed fuses and holders | 1 A logic, 2 A knob, 1 A fan/ring boost first-article candidates. |
| 1 set | 28 V distribution and negative star splices | Use insulated manufacturer-rated splices (e.g. WAGO 221-415 / 221-413 where enough ports) and 16 AWG input trunks / 18 AWG power branches, with strain relief. Do not stack loose splices under the LED jacks. Cut lengths after dry fit. |
| 4 existing | RGBW30-R2 straight-through 2×3 six-position cables and blades | No additional blade order. Check that the existing cable and all paired power contacts can carry the measured branch current. |

Power guard and coordinator component BOMs are in their board directories. The MF100T and acrylic fabrication files are reused. The 3 mm acrylic and 2 mm frosted inserts remain separate parts.

## Wire in this order

1. **28 V input:** Rear Amazon inlet internally plugs into the Pier42. The Pier42's `VOUT+ / GND` goes to **guard J1 pin 1 / pin 2**. No unprotected 28 V anywhere else. Guard **J2 pin 1 / pin 2** is switched protected `P28_SW / GND` to the three regulator inputs. This board is fixed-polarity and uses no external reverse-current blocking MOSFET: verify the color and polarity of the internal loom; it is not a backfeed or reverse-polarity isolator.
2. **Master switch:** Guard **J3 pin 1 → yellow NC** and **pin 2 → green COMMON**; cap blue NO. OFF must close NC-to-COM and pull SHDN low. ON opens it. Disconnecting the harness may turn the load on—unplug the external cable before opening the console. Red and black go to **12 V** and ground from the boost, fed from the protected 5 V fan/ring fuse. Never put 28 V on the ring.
3. **LED feed:** The Pololu 5671 output pair feeds the V5 coordinator **J32 pins 1+2 +5 V and pins 3+4 LED return**. Use both positions of each polarity with matching crimp terminals and gauge. F1–F4 protect the four individual positive runs. Use **J21–J24 → corresponding blade J1** with one straight-through cable per blade, no tap or adapter. At both ends: 1/2 +5 V, 3/4 GND, 5 DIN, 6 isolated at the coordinator (DOUT at blade). Mark pin 1 and check continuity before energizing. Keep LED return separate on the PCB; bond to logic ground at the shared power-distribution point so the data signals have a common reference.
4. **Motors:** 5673 → motor bus and shunt/reservoir before the four fuses → four fader `J1/J3` pin 1 Vmot, pin 2 GND. JP4 stays open. Coordinator J11–J14 use the unchanged logical GND/3.3 V/SDA/SCL wiring to fader JST-SH and addresses 0x20–0x23. No motor current through the coordinator.
5. **Auxiliary:** 4091 feeds three individually fused branches: logic → coordinator J30 (J31 normal fitted); knob → internal cutoff → SparkFun VUSB/GND; fan/ring → 5 V fan and 4945 VIN. For programming disconnect sole USB-C supply and open J31 before attaching host USB. Leave knob cutoff off until commissioning; do not power its VUSB from both operating and programming feeds.

## Bench gates (before closed-case use)

- Verify polarity, fader footprint and ratings, fuse/contact ratings, grounding, straight-through blade leads, and real plug and screw fit. Inspect guard QFN placement and thermal pad soldering; ask the fab about its in-pad plated holes, specified 0.20 mm drill and 2 oz outer copper.
- With a current-limited supply and electronic load, verify the guard's ~25.24 V rising / 23.60 V falling UVLO, internal 34.3 V nominal OVP, 4.5 A nominal current limit, and latch/reset on switch toggle. The guard uses 22 nF dV/dt and 100 µF bulk on its output; verify startup/inrush with all three chosen converters connected, not just with no load. Discharge before service.
- Verify 28 V / 5 A negotiation and startup with the complete extension path in both plug orientations. No useful load-rail power on 20 V fallback, an under-rated charger/cable, or a lost contract. Test input current, motor reverse/brake spikes, shunt heat, all-rail ripple and closed-case temperatures. Check fan-failure response before prolonged use. Stop if any part fails its rating or motor rail exceeds 8 V on this build.
- Initial operating budget remains **9 A LED, 4.5 A motors total, 2.5 A auxiliary**; those are test acceptance ceilings, not converter or fuse ratings. Confirm whether the actual LED buck/enclosure can support the full LED allocation; do not increase the existing firmware brightness limit to compensate. Never use this prototype unattended before the gates pass.

Guard design basis: [TI TPS2663 datasheet](https://www.ti.com/lit/ds/symlink/tps2663.pdf) and [TPS26630 EVM guide](https://www.ti.com/lit/pdf/slvubi8). Layout checks are not surge, thermal or safety certification.
