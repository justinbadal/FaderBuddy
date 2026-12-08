# Four straight-through 2×3 LED cables

Keep the uploaded Rev C coordinator unchanged. `LED-Jacks-Gerbers.zip` is a separate **78 × 22 mm bare PCB**, two-layer FR-4, **1.6 mm and 2 oz outer copper**. Hand-solder the eight connectors; no SMT assembly, BOM upload, or CPL required. Do not order more blades.

| Qty | Part | Purpose |
|--:|---|---|
| 4 | Straight 2×3 male 2.54 mm square-pin headers, e.g. ZHOURI 2.54-2×3 (LCSC C5116479) | J1–J4; mate the existing six-wire plugs |
| 4 | JST B3P-VH, mating VHR-3N housing and correctly sized crimp contacts | J11–J14; each brings fused +5 V, star return and its Rev C data lead |
| 4 existing | 2×3 2.54 mm six-conductor straight-through cable | One per blade; mark pin 1 at both ends. Do not cross numbering or use a mirrored cable |
| 4 | M3 × 5 pan head and upper tray inserts | Mount the jack PCB inside the upper tray |

Going **from jack-board J1–J4 to blade J1**, the rows in pin-number order are:

```text
1  +5 V   2  +5 V
3  GND    4  GND
5  DIN    6  NC at jack board (DOUT at blade)
```

All six positions can stay populated in the cable. The jack board leaves pin 6 unconnected so the blade cannot drive anything upstream. Pins 1/2 and 3/4 share current: use rated contacts and conductors on both pin pairs, never a single thin return. Check the exact mating style, pin-to-pin continuity (including pin 1 at both ends), cable rating and voltage at each powered blade. Do not plug or unplug a blade live. Use one fused +5 V feed to each J11–J14 pin 1, its branch return to pin 2, and Rev C J21–J24 D (pad 2) to pin 3. The only common ground connection required between channels is at the star return. The jack PCB does not carry fader motor power, data in from DOUT, or the EPR rail. See `wiring.csv` for the complete table.

KiCad DRC: zero reported violations and zero unconnected pads. The PCB uses no components requiring polarity except pin indexing and the netlist is defined explicitly in `build_led_jacks.py`; the board and cables are not physically tested. All loads and rail limits remain subject to commissioning.
