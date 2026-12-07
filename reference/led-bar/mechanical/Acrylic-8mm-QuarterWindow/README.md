# New quarter-inch flush acrylic Decora

## One-piece Elecrow CNC and separate printable pane dummy

- Elecrow CNC package: `Acrylic-Manufacturing/Elecrow-CNC-QuarterWindow-Package.zip`.
- Ponoko CNC package: `Acrylic-Manufacturing/Ponoko-CNC-QuarterWindow-Upload.zip`. Extract STEP/PDF and explicitly request **CNC milling**, not projected-outline laser cutting. Provider-specific quote notes are included; no order submitted.
- Upload the extracted `.step` directly to Elecrow's **CNC** portal; attach the dimensioned PDF. The CNC portal does not accept ZIP as its model input. Do not use the outline-only laser-cutting service for this stepped part.
- Full acrylic-pane fit dummy: `STLs/06-ACRYLIC-DUMMY-QuarterWindow-8mm-rear-face-down.stl`.
- Separate convenient print bundle: `Acrylic-QuarterWindow-FitDummy-STL.zip`.
- Print at 100% in millimeters, broad rear flange on the bed, tongue upward, no supports intended. Read the adjacent `06-ACRYLIC-DUMMY-PRINT-INSTRUCTIONS.md`.
- Acrylic/housing geometry is unchanged. R3 uses nine physical assembly pieces, three coupons and an optional full-pane dummy; print TWO copies of the universal support file.
- STEP re-import, exported STL sections, dimensions, volume and closed-solid checks passed; physical print fit and optical/material properties remain unverified. Drawing tolerances are supplier-confirmation requests, not promised capabilities.

Front opening6.35 mm (1/4 inch), centered.8 mm stepped acrylic, nominal front flush,0.1 mm hairline fitting allowance per side.

Acrylic tongue6.15 x51.52; rear flange10.15 x55.52,6 mm thick plus2 mm front step. Custom machining required; not a plain rectangle. STEP in Acrylic-Manufacturing/.

**Current retainer: R3 socketed plate with TWO identical flat-print glue-in supports.** Print `STLs/00C-PRINT-FIRST-R3-support-socket-clearance-coupon.stl`, TWO copies of `STLs/07-PRINT-TWO-Acrylic-Support-R3-flat-side-down.stl`, and the updated `STLs/02-Acrylic8-Quarter-Retainer-rear-down.stl`. The support length prints in XY; the part is only 2.1 mm tall in its supplied orientation. Straight-in orientation-keyed sockets have 0.15 mm nominal normal clearance, 3.10 mm depth and a 2.10 mm remaining back wall. Seating shoulders transfer acrylic load into the plate; compatible adhesive retains the keys. Contact faces, 0.15 mm pad gap, housing, acrylic/CNC files, carrier, hardware and assembled depth are unchanged. Minimum support-to-bracket-boss clearance is 4.873 mm. Read `STLs/R3-GLUE-IN-SUPPORTS-PRINT-AND-ASSEMBLE.md` before gluing. R1/R2 CAD and parts are preserved under `Previous-Revisions/`. Geometry passed CAD and independent STL checks; physical fit, bond and strength still require testing. Original full-window acrylic retainer is fixed separately in ../Acrylic-8mm-FlushWindow/ with side contacts relocated and3 mm boss clearance.

CAD: DecoraLED-Acrylic8mm-QuarterWindow.FCStd
STLs/: matching print parts, coupons, detailed instructions and clearance/section audits.
Acrylic-Manufacturing/: STEP, reference STL and dimensions.

Print the new quarter-specific fit coupon before machining. Check actual acrylic and rear-pad preload; do not overtighten. Printed depth37.3 mm plus cable allowance. Physical fit, thermal and optical tests required. Don't mix the full-window and quarter-specific panes/housings/retainers.
