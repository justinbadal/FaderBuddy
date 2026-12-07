# R3 adjustable original-carrier / reverse-header Pico Decora

**R1 is rejected and its print recommendation is withdrawn. This R3 is the corrective engineering prototype, not a claim of physically proven fit.** R2 is forensic evidence only. Do not combine R1 retainers, supports, grooves or rails with these parts.

## Delivered files

- `R3-Adjustable-Pico-Decora.FCStd`: reopened native assembly, 13 prints + 102 dimensional references.
- `R3-Adjustable-Pico-Decora.step`: assembly interchange, including references.
- `R3-Pico-H2C-PETG.3mf`: genuine Bambu Studio project, 12 structural objects on one plate.
- `R3-Pico-H2C-PLA.3mf`: separate genuine project/plate, one transparent-PLA collector.
- `PETG/*.stl`, `PLA-Window/TransparentCollector.stl`: individually named, bed-oriented meshes.
- `assembly-front.png`, `assembly-rear.png`, `assembly-section.png`: actual native tessellation, not a product photograph.
- `PETG-actual-toolpaths.png`, `PLA-actual-toolpaths.png`: actual exported G-code, including arcs; not simulated paths from meshes.
- `verification.json`, `regression.json`, `slicer-verification.json`, `build-report.json`, `render-verification.json`: machine-readable evidence.

## What was actually wrong

Independent inspection of R1 CAD and delivered 3MF established an opaque retainer floor blocking 29 LED centers; an upper support blocks the remaining center. All30 normal-emission centerlines were obstructed. The array was 4mm above the optic center. The inherited mount retained TWO grooves, separated by4.58mm, allowing a plausible but mechanically incompatible carrier seat. Its carrier had no upward positive end-stop. The obsolete side-strip rail did not support this front-emitting blade. Saved board dielectric geometry also omitted0.09mm of each nominal board thickness.

Current native, original JLC export source and polarity export source agree on physical outlines, placed footprints/pads and nets. This is not evidence that a different broad board revision was purchased. Nor does it prove which old groove the physical sample entered. The precise observed contact is not reconstructed from a guessed installed gap. C1 placement was checked from the midpoint of its leads; it was NOT a demonstrated R1 defect.

## Source-bound geometry

Original30×68×1.6mm carrier;12×61×0.8mm blade; existing working reverse-header Pico. No Protected-P1 substitution, USB adapter, circuit change, header reversal or resoldering.

Current native hashes are locked in `inputs-sha256.json`. Fresh board-only KiCad STEP exports are included; builder expands their dielectric thickness to the full nominal board thickness. Both build and verifier compare the actual current native files, not only copied JSON.

Native XY to assembly XZ:

- blade: X=x−106; Z=125.2−y;
- carrier: X=x−15; Z=31.83−y.

The blade datum is the native emitter min/max midpoint; the carrier datum is independently derived from same-number J1/J2 pin1. All six native contacts are then checked coaxial. Blade front/back Y=11.99/12.79mm. Carrier front/back are shown at24.08/25.68mm only as the illustrated adjustable position, not an asserted measured soldered gap.

The old FCStd is retained as a locked *input*: only its outside Decora mounting interface/front optic tongue and independently source-compared electronic references are reused. The interior is recut and rebuilt. None of its old retainer, rail, groove mount, support or spacer is a print in R3.

## Mechanical correction and travel

- Four removable blade clips and a separate cradle capture the blade; four carrier clips and a single recess capture the carrier independently of connector friction, including upward motion.
- Four axial M3 screws and nuts on both sides of the floating frame set the carrier depth to the **already naturally seated existing connector stack**. The enclosure follows the stack; screws must never pull connectors together or apart.
- Verified mechanical carrier-front to blade-back travel is **10.4–15.0mm**. This is mechanical adjustment capacity, NOT an instruction to partially unmate to an endpoint.
- No rear cover/fixed-height Pico retainer: the existing reverse-header Pico stays removable and its installed spacing does not become a housing datum.
- Window, keeper and removable cradle install before the populated blade. There is no trapped wide optic that must pass through a narrow fixed cradle.

### Exact selected connector sources versus engineering allowances

Included `Inputs/C5116479-vendor.pdf`/drawing PNG: ZHOURI2.54-2*3, C5116479, male insulation2.54mm, mating pin6.0±0.2mm, tail3.0±0.2mm. Source identity: <https://www.lcsc.com/product-detail/Pin-Headers_ZHOURI-2-54-2-3_C5116479.html>; drawing recovery endpoint <https://jlcpcb.com/api/file/downloadByFileSystemAccessId/8756582861896069120>.

Included `Inputs/DS1023.pdf`/drawing PNG: CONNFLY DS1023-2*3SF11, C92272. SF11 selects8.5mm body/3.0±0.2mm tails; double-row body5.00mm wide and(3×2.54+0.5)=8.12±0.30mm long. Drawing general tolerances are X.X±0.38 and X.XX±0.25mm. Source <https://www.connfly.com/static/upload/file/pdf/DS1023.pdf>; selected part <https://www.lcsc.com/product-detail/Female-Headers_CONNFLY-Elec-DS1023-2-3SF11_C92272.html>.

The nominal face gap at touching plastic bodies is8.5+2.54=11.04mm. A3mm engineering pin-penetration reserve gives a nominal upper geometric screen11.04+6−3=14.04mm. **3mm is not a vendor-certified minimum contact engagement.** Applying the female±0.38, male-pin±0.20 and an explicit±0.20 engineering allowance for male-insulator seating/height (not a tolerance printed for2.54) gives10.46–14.82mm. The10.4–15.0mm mechanical travel encloses that screen. Preserve the already working connector engagement; this is not cross-vendor mating certification.

The female maximum envelope is5.25×8.42×8.88mm; untrimmed tail projection2.4mm is screened on the other blade face. Other populated envelopes and Pico component thickness remain labeled dimensional screens, not supplier-perfect geometry. Open rear construction avoids using the uncertain Pico gap as a fixed restraint.

## Optical correction

The30-emitter array is centered atZ0. A12.2mm-wide,50mm-high clear rear collector accepts the complete3.6mm-square output envelope of all30 LEDs, atY7.5 with2.79mm air space to the nominal emitter faces. No structural PETG crosses these paths. The collector feeds the retained narrow Decora tongue through transparent material; it is a light bar/mixing collector, **not a promise of30 individually resolved pixels**.

Printed transparent PLA may scatter, show layer lines or mix unevenly, especially through the narrowing section. Transmission, brightness uniformity and powered temperature require physical qualification. Solid100% infill and the separate material plate are set; transparent filament must actually be loaded. White viewport color is only a slicer display color.

## Print setup and parts

Bambu H2C,0.4mm nozzle, textured PEI. Genuine vendor02.09.02.62 presets with inherited/includes resolved, original H2C machine G-code preserved. PETG:4 walls/30% gyroid. PLA:4 walls/100% zig-zag. Supports enabled on both, no mixed-material plate. Objects are explicitly bed-oriented. Remove support/brim completely from locating recesses, light aperture and screw passages.

PETG: FrontHousing, BladeCradle, WindowKeeper, FloatingCarrierFrame, four BladeClip parts and four CarrierClip parts. PLA: TransparentCollector. Print one of every named object. Do not print electronics/reference objects from STEP/FCStd.

### Hardware envelope/BOM

- 4×M3×45 fully threaded button-head screws for depth adjustment, heads no larger thanØ5.7×2mm.
- 16×M3 nuts, across-corners≤6.4mm and thickness≤2.4mm:4 housing locks,8 frame depth locks,4 carrier-clip nuts.
- 8×M3×8 button-head screws:4 window keeper,4 cradle.
- 4×M3×6 button-head screws: blade clips.
- 4×M3×10 button-head screws: carrier clips.
- 12×M3 heat-set inserts compatible withØ4.6mm pilot and≤4mm length:4 window,4 cradle,4 blade clips. Select inserts for the supplied pilot; actual insert interference/heat-setting in PETG is a print-process qualification, not implied by the cylindrical hole model.

Fastener heads/nut maximum clearance envelopes are included and checked against electronics and prints; threads are not a strength simulation. Existing wall/faceplate mounting interface is retained. The rear frame is42.6mm wide. Actual wallbox/cable occupancy and mains segregation are not qualified by a Decora outer profile. Low-voltage prototype only; no mains barrier claim.

## Assembly, with power disconnected

1. Remove all support. Heat-set inserts before installing electronics or the PLA window. Install the four long adjustment screws and housing locking nuts.
2. Insert the collector from the rear into FrontHousing. Its broad shoulder seats behind the front tongue. Attach WindowKeeper with four M3×8 screws; do not crush PLA.
3. Attach BladeCradle with four M3×8 screws. Insert populated blade from the rear, LEDs toward the collector, into its unique locating recess. Install four blade clips with M3×6 screws. Clips capture bare edges, not packages.
4. Capture the carrier in FloatingCarrierFrame with its four clips, M3×10 screws and nuts. Use the frame's USB opening at the USB end. Stage the four front adjustment nuts on the long screws.
5. Slide the carrier cassette along the screws to its natural existing connector-seated position, keeping the boards parallel. Bring front/rear frame nuts against the frame and lock gently **without changing that seated position**. The screws support the frame; they are not connector presses. Do not select an endpoint just because it is in the mechanical travel interval.
6. Preserve the existing working Pico orientation/header installation. It inserts/removes from the open rear. Inspect unpowered for clean seating and no pinched cables/board flex before any existing electrical commissioning procedure.

Reverse the sequence for service. The software tests model30mm rearward paths for collector/cradle/blade/carrier with their named keepers removed, and20mm for Pico; no flexing/forcing or desoldering is part of the sequence.

## Verification actually executed

`python reproduce.py` completed successfully in this directory:

- Native reopened115 objects;13 print solids/meshes valid and manifold.
- 2,751 collision checks, zero reported intersections;595 continuous swept-envelope checks over the entire stated adjustment range. The frame's four-bar conservative envelope is independently proven to contain its actual BREP before sweeping, so its central opening is not incorrectly filled by a whole-frame bounding box.
- All30 finite LED output apertures clear; geometric capture in all six axis directions for blade/carrier/collector; obsolete wrong-depth position is not another captured seat.
- Five insertion/removal paths sampled every0.5mm, zero intersections. This sampling is distinct from the continuous adjustment-range proof.
- Same optical regression rejects R1 with30/30 blocked and passes R3 with0/30 blocked.
- Both actual exported3MFs reopened and re-sliced by Bambu. Exact object sets match; no mesh repairs; all objects on bed/in bounds. Delivered3MF vertices independently match their source STLs within0.000003439mm, with matching triangle counts.
- Actual assembly front/rear/center-section and actual G-code layer renders inspected. Slicer estimates only: PETG9896seconds/40.53g; PLA3106seconds/11.76g.

Known tool diagnostics retained in logs: Bambu CLI reports its own vendor T1001/T65535/T65279 commands and cannot initialize Wayland thumbnails. Both projects nevertheless exported/reopened/re-sliced successfully. CPU renders of actual CAD and G-code supply visual inspection; no printer connection or machine print was attempted.

## Reproduction and limits

Run `python reproduce.py` from this directory or its absolute path. Uses installed `/home/justin/.nix-profile/bin/freecadcmd`, FreeCAD1.1.4/OCC7.9.3, the isolated Bambu AppImage and Nix runner named in `slice_projects.py`, plus Python NumPy/Pillow for renders. The slicer scratch installation is an external tooling dependency; `Profiles/` preserves the resolved settings. No OS/printer configuration is changed. Native inputs and old interface/reference source are hash-locked. Fresh board STEP inputs were generated with KiCad10.0.7 `pcb export step --board-only --force` from the current boards.

A CAD-kernel crash during an intermediate face-extrusion sweep was resolved by the independently coverage-checked conservative four-bar envelope; it was not converted into a zero collision result. The wrapper requires stage markers because FreeCADCmd can exit0 after a Python assertion.

**Completed software-verified adjustable prototype, not physically certified hardware.** Printed tolerances, insert grip, fastener strength/creep, actual connector contact force, transparent-PLA optical/thermal performance and wallbox integration remain physical qualifications. There is no renewed request for soldered face-gap measurements and no claim that a modeled nominal gap was measured.
