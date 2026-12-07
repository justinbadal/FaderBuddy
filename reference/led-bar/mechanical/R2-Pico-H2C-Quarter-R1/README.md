# Original R2 + reverse-header Pico — quarter-window H2C print prototype R1

## Print files

Open **as projects**, not as geometry-only imports, in Bambu Studio:

- `R2-Pico-H2C-PETG.3mf` — one arranged plate, **nine PETG pieces**, one of each (including both spacers).
- `R2-Pico-H2C-PLA.3mf` — separate plate/project, **one transparent PLA window**. Load transparent PLA even though its preview color is white.

These are genuine **Bambu Studio 02.09.02.62-generated, sliced and reopened/re-sliced projects**, containing meshes, H2C machine/process/material settings and toolpaths. They are not STL ZIPs renamed 3MF. Two projects intentionally keep the materials and temperatures separate; do not print both materials together as one plate.

Selected machine: **Bambu Lab H2C, 0.4mm nozzles, standard-flow tool variant, Textured PEI Plate**. Generic PETG/PLA profiles are starting points because filament brand/SKU was not supplied. Both use 0.20mm layers and four walls. PETG uses 30% gyroid and automatic normal supports; PLA uses 100% rectilinear and no supports. Lowered speeds are saved in the projects. Floating-vertical-shell detection is disabled to avoid the vendor FloatingConcentric clipping diagnostics observed during testing; vertical shell thickness remains enabled and internal solid infill is limited to 40mm/s. Preserve the supplied flat orientations, 100% scale and millimetres. The window's broad rear flange faces the bed; its visible face faces upward. Review the live slicer preview, support removal, filament/nozzle mapping and your actual spool's temperature requirements before starting the physical printer. No print was remotely started.

## Exact scope

**Original working compact R2 30×68mm carrier + 30-pixel blade + Waveshare ESP32-S3-Pico with reverse-installed headers. NOT Protected-P1 and NOT stock AMOLED.** No AC adapter enclosure, USB power-adapter integration, electrical redesign or mains-boundary changes. The historical top-service nine-piece mechanical geometry is retained because the corrected nominal Pico screening model clears it; this revision replaces the incorrect display module, not the working electronics.

The default **6.35mm quarter-window opening** is retained. This is an aperture-width variant, not a request for 6.35mm optic thickness. The unchanged historical optic solid is exported as a transparent-PLA prototype: overall approximately **10.15×55.52×8mm**, with approximately 6.15mm tongue width for the 6.35mm opening. A printed clear PLA part will scatter light and is **not optically equivalent to machined acrylic**. Textured PEI marks its rear face. No optical clarity or temperature qualification is claimed.

Native CAD: `R2-Pico-Quarter-Assembly.FCStd` and matching `.step`. Electronics and fasteners in these files are **references, never additional prints**. `PETG/` and `PLA-Window/` hold all ten bed-oriented, manifold STLs.

## Verified digital evidence

- FreeCAD 1.1.4 actually recomputed, saved and reopened **40 valid closed objects**; ten printable parts are each single solids.
- Ten reloaded STLs are closed, every undirected mesh edge occurs twice, bed Z is zero, and mesh volume differs from BREP by less than 0.5%.
- OEM plan dimensions: **51×21mm**, header row centers **17.78mm**, 20 contacts/row at **2.54mm** pitch, first-row center **1.37mm** from the top board edge. The archived OEM dimension image is in `Inputs/`.
- All forty modeled pin axes are checked against original carrier native datums. Carrier H2-2 maps to Pico physical pin39 VSYS; H1-14 maps to pin14 GPIO35. Components/USB face the carrier; long pins point toward it; USB connectors are at the same end. Do not revive the unsafe stock-AMOLED orientation.
- Six blade/carrier mating axes are independently checked against cylindrical drill faces in the actual saved board BREP.
- `independent-verification.json`: **2,634** populated-part, window, contact-corridor and service checks passed. Module withdrawal and carrier/mount withdrawal are sampled at 0/2/4/6/8mm. Intended generic pin/contact overlap is permitted only inside the forty radius-0.5mm socket corridors. The module must be removed before carrier service.
- `slicer-verification.json`: both real Bambu reopens/re-slices exit0; exact H2C/0.4/PEI/material settings read back; nine PETG objects plus one PLA object; embedded meshes manifold, zero recorded mesh repairs, within the printer bed, all objects included, real G-code present.

These are **dimensional screening results**, not measured sample fit or vendor-certified mating.

## Explicit assumptions and physical gates

The OEM plan drawing does not establish assembled component heights or the exact hand-installed male header. The model uses **assumed 1.6mm Pico board thickness, a 4mm-high full central component screening strip, 2.54mm male insulators, 6mm long pins and a 0.25mm socket-to-insulator gap**. The USB screen is 8.95mm wide and 4mm tall. Nominal engagement is 5.75mm. Confirm actual installed board-to-carrier spacing, USB/component heights, solder tails and contact engagement against these values during unpowered dry fit. If the real assembly differs, do not force it or call this report a fit approval. Generic carrier/blade envelopes remain nominal except the inherited manufacturer-max C1/fuse checks; this is not a supplier-exact electronic digital twin.

No continuous insertion-path proof, actual cable bending/strain relief, screw torque/pull-out, heat-set fit, wall-box fit, PLA thermal deformation, sustained powered current/temperature, RF or optical qualification is claimed. The working bench light does not qualify the closed assembly. Keep mains separate: this is low-voltage-only, not a mains-rated enclosure/barrier. No simultaneous carrier and module USB power. Do not change the working electronics for this mechanical trial.

## Hardware / assembly

`Inputs/hardware-BOM.csv` preserves the original mechanical hardware list. Per assembly: four **DIN7984 low-head M3×12** (head max Ø5.5×2mm, not 3mm-high DIN912); two M3×10 keeper screws through the supplied 4.4mm spacers; two M3×6 LED-rail screws; ten established R4 M3 inserts, nominal 5mm OD×4mm length; compatible wall plate/screws; compliant optic pads/bonding adhesive if used. The external decorative Decora wall plate is not an eleventh print.

Install/cool inserts before optics or electronics. Remove supports and elephant's foot; dry-fit without bending boards. Blade rear socket tail/solder projection on its front must remain ≤1mm. The blade's upper keeper restrains the bare board edge, not emitters. Slide the original carrier into the rear grooves and mate all six blade contacts, then secure the rear mount. Fit the existing reverse-header Pico last without forcing it. For service, unplug external power, unplug the Pico rearward, remove four rear-mount screws, and withdraw carrier and rear holder together; the blade and its socket stay fixed until separately released.

## Slicer diagnostics, not hidden

The source-build attempt failed when the Nix daemon disconnected; the official Linux AppImage runs successfully in an isolated Nix FHS runner with WebKit4.1. No host package upgrade was performed. The final CLI logs preserve its `Invalid T1001/T65535/T65279` diagnostics for the **unaltered vendor H2C control commands**. The project creation's Wayland/GLFW thumbnail initialization also fails in this headless environment. Geometry and G-code export/reopen/re-slice succeed, but **slicer thumbnails and visual toolpath review were not validated here**. Do not treat these diagnostics as physical printer verification. Open/re-slice for your actual machine/filament before printing.

## Reproduce / provenance

`Inputs/` snapshots the original source assembly, source verification, native datums, hardware list, OEM drawing and current working-build note. Historical source files are unchanged. `build_pico.py` writes only this revision; run it with an absolute path through `/home/justin/.nix-profile/bin/freecadcmd`, then run `verify_pico.py`. Require JSON pass flags and the actual stdout markers, not FreeCAD exit0 alone.

`slice_projects.py` recursively resolves official Bambu preset inheritance and included H2C G-code templates, invokes real slicing, and writes the two projects. `Profiles/` retains its resolved settings. `verify_projects.py` parses the resulting packages and re-slices them using the real slicer. Tool locations are explicit in those scripts; the official binary is isolated in profile scratch and is not bundled. Publisher: https://github.com/bambulab/BambuStudio/releases/tag/v02.09.02.62 . OEM: https://www.waveshare.com/wiki/ESP32-S3-Pico . Input and deliverable hashes are recorded in `SHA256-MANIFEST.json`.

Branch: `feat/working-pico-decora-h2c-print-r1`. Prototype only: no supplier release, order, payment, push, main merge or qualification approval.
