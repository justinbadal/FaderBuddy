## PCB Fabrication
If you're in the US, the easiest way to get started is to purchase the FaderBuddy PCBA [pre-assembled and pre-flashed from the Bezek Labs store](bezeklabs.etsy.com/listing/4506790932), which also helps support development of this and other open-source projects. FaderBuddy boards from Bezek Labs have firmware installed and tested, and include the through-hold right-angle pin headers for chaining, so they're ready to go out of the box!

If you'd like to build your own, the FaderBuddy PCB is designed for easy JLCPCB SMT assembly. Note that an order from JLCPCB will NOT include firmware and will [require firmware flashing](ABOUT_UPDATING_FIRMWARE.md) before it can be used! All surface-mount components are placed by the factory, but the through-hole daisy-chain pin headers are omitted by default. You'll need to **order** and solder the pin headers separately (or add them to your JLCPCB assembly order):

| Item | Qty | Notes |
|------|-----|-------|
| 5 pin right-angle male pin headers 0.1" spacing | 1 each | Included with Bezek Labs FaderBuddy boards, can be purchased separately from electronics suppliers like [LCSC - 40-pin break-apart headers](https://www.lcsc.com/product-detail/C429956.html)|
| 5 pin right-angle female pin headers 0.1" spacing | 1 each | Included with Bezek Labs FaderBuddy boards, can be purchased separately from electronics suppliers like [LCSC](https://www.lcsc.com/product-detail/C2935995.html) |


Use the files from the [latest release](https://github.com/scottbez1/FaderBuddy/releases) when ordering!

> [!CAUTION]
> The files below are auto-generated from the current (untested) design files, and are provided for design reference ONLY. They are NOT considered stable for manufacturing. Use the latest stable release linked above! 

Latest auto-generated (untested and likely broken!) artifacts⚠️:
- Review
  - [Schematic](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-schematic.pdf)
  - [Interactive BOM](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-ibom.html)
  - [PCB Packet](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-pcb-packet.pdf)
- Ordering (Configured for JLCPCB)
  - 1.6mm, any color, HASL lead-free
  - [Untested gerbers](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-jlc/gerbers.zip)
  - [Untested BOM csv](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-jlc/bom.csv)
  - [Untested CPL (POS) csv](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-jlc/pos.csv)

<details>
<summary><b>Advanced: panelized ordering (10 boards per panel)</b></summary>

Only relevant if you're ordering FaderBuddy PCBs in bulk - for a handful of boards, use the single-board files above.

For larger quantities there's also a panelized version of the board: a 2x5 grid of FaderBuddy PCBs (10 per panel) joined by mousebite tabs, surrounded by breakaway rails for the assembly machine. This is usually cheaper per-board than ordering the single board, since JLCPCB charges per panel, and it means less setup fee overhead for assembly.

The panel is generated automatically by CI using [KiKit](https://github.com/yaqwsx/KiKit); see `electronics/fader_buddy_main-kikit_panelize.json` for the panelization settings (grid size, tab/mousebite parameters, rail width).

- Ordering (Configured for JLCPCB) - when ordering, indicate the boards are panelized by the customer, 10 boards per panel
  - [Untested panelized gerbers](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-jlc/gerbers.zip)
  - [Untested panelized BOM csv](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-jlc/bom.csv)
  - [Untested panelized CPL (POS) csv](https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-jlc/pos.csv)

<a href="https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-3D_top.png">
    <img src="https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-3D_top.png" width="400" />
</a>
<a href="https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-3D_bottom.png">
    <img src="https://motorfader-artifacts.s3.amazonaws.com/master/electronics/fader_buddy_main-panelized-3D_bottom.png" width="400" />
</a>

To depanelize: snap off the top and bottom rails first, then the left and right rails, and finally separate the individual boards at the remaining mousebite tabs. Each board is held by one tab on each short edge plus two tabs along each long edge, all placed to keep the mousebite drills clear of the LEDs, test pads, tooling holes and nearby vias. Sand or file the leftover mousebite nubs flush if they interfere with mounting.

</details>

### 100 mm MF100T prototype

The [Me-Phew 100 mm layout](https://github.com/Me-Phew/FaderBuddy/commit/f19ce710321c7c0421c431bc799edb9c026f9756) is available locally as `electronics/fader_buddy_100mm.kicad_pro` (with matching schematic and PCB). It targets the Soundwell SM10001-style fader footprint (`SM10001NKA0X-HA1`). The linked design is untested, and interchangeability with a particular Behringer MF100T sample has **not** been verified. The normal release artifacts and panelization still target the 60 mm board.

The 100 mm schematic has the same net connections and non-fader components as the 60 mm schematic. KiCad 10 reports zero PCB errors, unconnected items or schematic parity issues, and one back-silkscreen warning for the knockout version text. Schematic ERC reports the same nine warnings as the 60 mm project, with no errors. These checks do not validate the physical fader footprint.

#### Drawing and power review

The [Soundwell catalog drawing](https://www.soundwell.hk/action/download?file=299) for the **SM10001NKA0X-HA1** matches all eight hole locations and drill diameters in the exported PCB solid. From the four-pin row, the chassis tabs are 7.15 mm toward the motor and the motor pins are 93.35 mm away. The four-pin row is spaced at 3.75 mm; the motor pair is spaced at 8 mm. The six electrical holes are Ø1.5 mm and the two chassis tab holes are Ø2 mm. The fader has 120 mm panel mounting centers (M3), a 146.5 mm overall length and 100 mm travel. These are fader dimensions, not PCB mounting screw locations. The drawing also shows a distinct **SM10002** variant; do not substitute that variant based on travel alone.

[Behringer's MF100T photos and specs](https://www.behringer.com/en/products/0701-abv) show the same terminal arrangement and a 10 kΩ linear track, but do not identify the Soundwell part number or give mounting dimensions. So the drawing match justifies a direct-mount prototype, not a production order or a claim of verified MF100T fit.

[Soundwell specifies 6–10 V DC](https://www.soundwell-cn.com/en/m/products/detail/384) for this motor. The standard FaderBuddy 5 V rail is below that range. For a prototype, use separate supplies with common ground, **JP4 open**, logic voltage matched to the I²C bus, and a current-limited **6 V Vmot** starting point for the Soundwell part (check the actual motor marking before applying power to an MF100T). The [DRV8837](https://www.ti.com/lit/ds/symlink/drv8837.pdf) supports up to 11 V on VM, and the specified motor-rail caps are 16 V ([C3](https://www.lcsc.com/product-detail/C340722.html)), 50 V ([C4](https://www.lcsc.com/product-detail/C14663.html)), and 25 V ([C5](https://www.lcsc.com/product-detail/C602037.html)). This does not qualify the assembled board at higher voltage: watch startup current and rail overshoot during stops/reversals. Do not connect a 6 V motor rail to Vio.

#### First-article fabrication (PROTO A)

From the repo root, with KiCad 10 and KiKit 1.8 installed, generate the single-board package:

```sh
python3 ci/electronics/export_jlcpcb.py --release-prefix '' \
  --assembly-schematic electronics/fader_buddy_100mm.kicad_sch \
  --assembly-ignore A1 J1 J3 -- electronics/fader_buddy_100mm.kicad_pcb
```

Use `gerbers.zip`, `bom.csv`, and `pos.csv` from `electronics/build/fader_buddy_100mm-jlc/`. The BOM and placement data contain 16 SMT locations. `A1` (the fader) and `J1`/`J3` (the optional through-hole daisy-chain connectors) are hand-installed and remain in the drill/copper files, not the SMT order. Review orientations and part availability in the assembler's preview. Use the same 1.6 mm, lead-free HASL stackup as the 60 mm board; this prototype is not panelized.

Build one unit before ordering an assembled batch. Check that the fader seats without forcing pins and that components and connectors clear the chassis. With power off, verify the potentiometer ends and wiper (`1`/`3` and `2`), motor (`A`/`B`), touch (`T`), and chassis tabs (`MP`). The board expects `1` on VCC and `3` and `MP` on GND. Then try the existing firmware: check feedback direction, run self-calibration, read the motor characterization result, and test full-stroke moves, touch takeover, and haptics before changing gains.

### Assembly

The PCB comes fully assembled from Bezek Labs LLC and JLCPCB. The only soldering required is attaching the PCB to the fader itself and the optional daisy-chaining headers, which are all through-hole connections:

- **2 connections** for the motor
- **4 connections** for the fader potentiometer
- 2 optional mechanical-only connections (I recommend skipping these)
- **5 connections** for the female daisy-chaining pin headers
- **5 connections** for the male daisy-chaining pin headers

No fine-pitch or SMD soldering is required.
