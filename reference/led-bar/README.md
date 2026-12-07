# LED Bar × FaderBuddy reference assets

A curated snapshot of Justin's LED Bar models, bench builds, and four-channel console mockup. Everything here is reference material; the FaderBuddy firmware, electronics, and build configuration are unchanged.

## Start here

- [Four-channel console mockup](console-mockup/console-unlabeled.html) · [reference layout](console-mockup/reference-unlabeled.png) · [compact layout](console-mockup/compact-unlabeled.png). Four separate fader/bar pairs, blank preset buttons, and a selector knob. Browser simulation only; no connection to hardware. The mockup uses Behringer MF100T 100 mm travel, while this repository's standard FaderBuddy targets 60 mm faders. Motor, mount, pinout and firmware compatibility have not been established.
- [BroadTray R1](mechanical/Decora-FrontDatum-BroadTray-R1/README.md) is the broad-support enclosure and deeper clear collector for the original RGBW30 R2 blade, carrier and reverse-header ESP32-S3-Pico. The native assembled CAD, print-only CAD, STEP, STLs, and separate H2C PETG/PLA projects are included. **Unpowered bench-fit prototype only.** The unplugged B114R drawing-based screen is not a cable-connected fit approval; optical and thermal checks remain open.
- [Original R2 board references](electronics/original-r2/) contain the original export-source KiCad blade and carrier boards for physical integration reference. The blade has male pins and the carrier has the female socket in the working stack. These are not a fabrication release or complete native PCB project.
- [WLED r2 presets](wled/r2/presets.json) are the single-bar preset snapshot including Rainbow Wave and revised Pulse. [r1](wled/r1/presets.json) preserves the earlier set. These target the original 3×10 RGBW mapping; they are not four-fader firmware or ready-made four-bar presets. Do not overwrite another device's presets without backing them up and checking IDs and mapping.

## Older models and studies

- [Acrylic quarter-window](mechanical/Acrylic-8mm-QuarterWindow/): pre-PCB optical/mechanical baseline.
- [KeySlide DFM AsBuilt](mechanical/Decora-FrontDatum-KeySlide-DFM-AsBuilt/): earlier connector-corrected enclosure. [OpenRoute Final](mechanical/Decora-FrontDatum-KeySlide-DFM-Final/) required a separate rear-access panel; it is not a single-gang box solution. [Captive R1](mechanical/Decora-FrontDatum-KeySlide-Captive-R1/) was the intervening retention build.
- [B114R DirectSupport](mechanical/Decora-B114R-DirectSupport/): interrupted study; CAD and print files are preserved for comparison, not released or recommended for printing.
- [Pico Quarter R1](mechanical/R2-Pico-H2C-Quarter-R1/) and [R3](mechanical/R2-Pico-H2C-Quarter-R3/): rejected physical designs, **do not print**. Retained only as reference for the iterations.

[Source and SHA-256 manifest](SOURCE-MANIFEST.json). This is an asset snapshot, not a mirror or reproducible copy of the whole LED Bar repository. The original project retains the generators, vendor references, detailed manufacturing records and full package ZIPs. Some original guides link to those omitted materials. No private flash backups, device configuration, credentials, or supplier CAM packages are included. The capacitive slider remains a concept, not a released model here.
