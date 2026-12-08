"""FreeCAD packaging study. Execute in FreeCAD with INPUTS set as documented."""
from pathlib import Path
import FreeCAD as App
import Part

ROOT = Path(INPUTS['repo'])
OUT = Path(INPUTS['out'])
OUT.mkdir(parents=True, exist_ok=True)
V = App.Vector
W, D, T = 382, 176, 4
SEAM, FLOOR = 177, -57
YC = 88
FADERS = [52, 120, 188, 256]
BARS = [x + 34 for x in FADERS]
DISPLAY = (346, 134)
KNOB = (346, 66)
PANEL_FIXINGS = [(x, y) for x in (9, 164, 194, 373) for y in (8, 168)]

def box(w, d, h, x, y, z):
    return Part.makeBox(w, d, h, V(x, y, z))

def cyl(r, h, x, y, z):
    return Part.makeCylinder(r, h, V(x, y, z))

def centered(w, d, h, x, y, z):
    return box(w, d, h, x-w/2, y-d/2, z)

def move(shape, position, rotation=None):
    result = shape.copy()
    result.Placement = App.Placement(V(*position), rotation or App.Rotation()).multiply(result.Placement)
    return result

def compound(*shapes):
    return Part.makeCompound(list(shapes))

def add(name, label, shape, color, alpha=0, group=None):
    obj = doc.addObject('Part::Feature', name)
    obj.Label, obj.Shape = label, shape
    if App.GuiUp:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = alpha
        obj.ViewObject.DisplayMode = 'Flat Lines'
    if group:
        group.addObject(obj)
    return obj

led_file = ROOT/'reference/led-bar/mechanical/Decora-FrontDatum-BroadTray-R1/MatingReference.FCStd'
led = next((d for d in App.listDocuments().values() if d.FileName == str(led_file)), None)
led = led or App.openDocument(str(led_file))
# Keep the full reusable cassette, but omit its wall plate and wall-box screws.
exclude = {'PlateGauge', 'BoxScrewLower', 'BoxScrewUpper', 'CoverScrewLower',
           'CoverScrewUpper', 'TransparentCollector'}
led_body = compound(*(obj.Shape for obj in led.RootObjects
                      if hasattr(obj, 'Shape') and obj.Name not in exclude))
optic = led.getObject('TransparentCollector').Shape
fader_pcb = Part.read(str(INPUTS['pcb_step']))
tft = Part.read(str(INPUTS['tft_step']))
# Both KiCad STEP and Adafruit STEP need an XY swap with flipped Z.
swap = App.Rotation(V(1, 1, 0), 180)
flip = App.Rotation(V(1, 0, 0), 180)

doc = App.newDocument('FaderBuddyConsoleV0')
doc.Label = 'FaderBuddy | four-channel console V0 (packaging study)'
App.setActiveDocument(doc.Name)
refs = doc.addObject('App::DocumentObjectGroup', 'References')
refs.Label = 'Hardware references (not print geometry)'

# One shared cut list: format, center, overall dimensions. All in mm.
cuts = []
def hole(x, y, dia):
    cuts.append(('circle', x, y, dia, dia))

def rect(x, y, w, d, slot=False):
    cuts.append(('slot' if slot else 'rect', x, y, w, d))

for x, bx in zip(FADERS, BARS):
    rect(x, YC, 3.4, 112, slot=True)
    for k in (-60, 60):
        hole(x, YC+k, 3.4)
    rect(bx, YC, 6.6, 52)
    # BroadTray existing device mounting axes, not the cover screw axes.
    for k in (-41.672, 41.672):
        hole(bx, YC+k, 3.6)
for y in (43, 73, 103, 133):
    hole(22, y, 12.2)  # reserved for nominal 12 mm pushbuttons
for x, y in PANEL_FIXINGS:
    hole(x, y, 3.4)
hole(*KNOB, 7.2)
# 40.8 x 30.6 mm active rectangle comes from OEM STEP. Oversize the
# opening for off-axis view through the 4 mm acrylic; review the edge web.
dx, dy = DISPLAY
rect(dx+1.9447, dy, 44, 33.6)
for ex in (2.54, 33.02):
    hole(dx+56.515-29.5275, dy+ex-17.78, 2.6)

panel = box(W, D, T, 0, 0, 0)
for kind, x, y, w, depth in cuts:
    if kind == 'circle':
        tool = cyl(w/2, T+2, x, y, -1)
    elif kind == 'slot':
        tool = centered(w, depth-w, T+2, x, y, -1)
        for sign in (-1, 1):
            tool = tool.fuse(cyl(w/2, T+2, x, y+sign*(depth-w)/2, -1))
    else:
        tool = centered(w, depth, T+2, x, y, -1)
    panel = panel.cut(tool)
add('Acrylic', '4 mm laser-cut acrylic | V0 review', panel, (0.16, 0.19, 0.23))

# Two bed-flat open-top trays; the acrylic bridges their open seam.
base = box(W, D, 3, 0, 0, FLOOR)
wall = box(W, D, -FLOOR-3, 0, 0, FLOOR+3).cut(box(W-6, D-6, -FLOOR, 3, 3, FLOOR+3))
# Top-entry cable notch, no enclosed horizontal bridge to print.
wall = wall.cut(box(25, 5, 16, 331, D-4, -16))
tray = base.fuse(wall)
for x, y in PANEL_FIXINGS:
    # Insert pilot starts at underside of acrylic. Short gussets tie bosses to edge.
    boss = cyl(4.5, -FLOOR-3, x, y, FLOOR+3)
    gusset_y = 0 if y < D/2 else y
    rib = box(3.0, 8, -FLOOR-3, x-1.5, gusset_y, FLOOR+3)
    tray = tray.fuse(boss).fuse(rib)
    tray = tray.cut(cyl(2.3, 6, x, y, -5.5))
tray = tray.removeSplitter()
trays = []
for name, x, w in [('Left', 0, SEAM-0.15), ('Right', SEAM+0.15, W-SEAM-0.15)]:
    shape = tray.common(box(w, D, -FLOOR, x, 0, FLOOR))
    assert shape.isValid() and len(shape.Solids) == 1, name
    trays.append(shape)
    add('Tray'+name, f'Printed {name.lower()} tray | packaging study', shape, (0.21, 0.23, 0.28))

for i, (x, bx) in enumerate(zip(FADERS, BARS), 1):
    # Nominal outline from the SM10001 drawing, not full OEM CAD. Thin top
    # and broad below-panel gauge reserve the body without claiming exact contours.
    y0 = YC-74
    body = box(17.2, 146.5, 2, x-8.6, y0, -2)
    under = box(18, 143, 24, x-9, y0+1, -26)
    fader = add(f'Fader{i}', f'CH{i} | MF100T candidate envelope', compound(body, under), (0.64, 0.66, 0.68), 62, refs)
    # fader PCB STEP keeps absolute KiCad XY. SM10001 panel datum is x=120/y=-50;
    # PCB top face (z=1.51 in this export) meets the fader terminal shoulder at -26.
    pcb = add(f'PCB{i}', f'CH{i} | MF100T PROTO A PCB', move(fader_pcb, (x+50, YC-120, -24.49), swap), (0.18, 0.36, 0.28), 0, refs)
    # Center position only; travel is carried by the panel slot and checked separately.
    add(f'Cap{i}', f'CH{i} | 22 mm cap placeholder', centered(22, 12, 8, x, YC, T+0.8), (0.78, 0.77, 0.73), 0, refs)
    cassette = add(f'Cassette{i}', f'CH{i} | BroadTray R1 LED cassette', move(led_body, (bx, YC, 0), flip), (0.29, 0.34, 0.34), 0, refs)
    add(f'Optic{i}', f'CH{i} | original BroadTray collector (recessed)', move(optic, (bx, YC, 0), flip), (0.36, 0.79, 0.98), 26, refs)
    # Use the actual cassette and fader PCB shapes to screen obstruction by the trays.
    for o in (fader, pcb, cassette):
        for shell in trays:
            if o.Shape.BoundBox.intersect(shell.BoundBox):
                assert o.Shape.common(shell).Volume < 0.05, f'{o.Label}: chassis interference'
    for candidate in (fader, pcb):
        assert candidate.Shape.common(cassette.Shape).Volume < .05, f'{candidate.Label}: LED interference'

module = move(tft, (dx-29.5275, dy-17.78, -3.0412), swap)
add('TFT', 'Adafruit #4311 | OEM STEP', module, (0.19, 0.29, 0.38), 0, refs)
add('Pixels', 'Display active-area reference', centered(40.8,30.6,0.05,dx+1.9447,dy,-0.53), (0.10, 0.38, 0.55), 0, refs)
kx, ky = KNOB
add('Encoder', 'PEC11R | 15 mm shaft and body allowance', compound(
    centered(16, 16, 15, kx, ky, -15), cyl(3, 15, kx, ky, 0)), (0.65, 0.65, 0.61), 0, refs)
add('Knob', '36 mm knob | set-screw / 6 mm D-shaft candidate', cyl(18, 16, kx, ky, T+1), (0.72, 0.73, 0.77), 0, refs)
for i, y in enumerate((43, 73, 103, 133), 1):
    add(f'Preset{i}', f'Preset {i} | switch placeholder', cyl(8, 4, 22, y, T), (0.62, 0.66, 0.71), 0, refs)

for o in doc.Objects:
    if hasattr(o, 'Shape'):
        assert o.Shape.isValid(), o.Name
assert len(panel.Solids) == 1
assert all(panel.common(o.Shape).Volume < .05 for o in refs.Group if o.Name.startswith(('Cassette', 'Optic', 'TFT')))
for shell in trays:
    assert module.common(shell).Volume < .05, 'Display intersects chassis'
for o in refs.Group:
    if o.Name.startswith('Cassette'):
        assert module.common(o.Shape).Volume < .05, 'Display intersects LED cassette'
if App.GuiUp:
    refs.Visibility = True
    for obj in refs.Group:
        obj.Visibility = True
doc.recompute()
doc.saveAs(str(OUT/'FaderBuddy-Console-V0.FCStd'))

# SVG is a 1:1 review drawing, not a cut release. Geometry matches the solid.
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{D}mm" viewBox="0 0 {W} {D}">',
       '<title>FaderBuddy V0 acrylic — review only, not for fabrication</title>',
       '<g fill="none" stroke="#ea2531" stroke-width="0.12">',
       f'<rect x="0" y="0" width="{W}" height="{D}"/>']
for kind, x, y, w, d in cuts:
    if kind == 'circle':
        svg.append(f'<circle cx="{x}" cy="{D-y}" r="{w/2}"/>')
    else:
        rx = w/2 if kind == 'slot' else 0
        svg.append(f'<rect x="{x-w/2}" y="{D-y-d/2}" width="{w}" height="{d}" rx="{rx}"/>')
svg += ['</g>', '</svg>']
(OUT/'Panel-V0-REVIEW.svg').write_text('\n'.join(svg)+'\n')
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewAxonometric()
    Gui.activeDocument().activeView().fitAll()
print(f'Console V0 saved in {OUT} ({len(cuts)} panel openings)')
