"""FreeCAD packaging study. Execute in FreeCAD with INPUTS set as documented."""
from pathlib import Path
import FreeCAD as App
import Part

ROOT = Path(INPUTS['repo'])
OUT = Path(INPUTS['out'])
OUT.mkdir(parents=True, exist_ok=True)
V = App.Vector
W, D, T = 312, 176, 4
SEAM, FLOOR = 128, -52
YC = 88
FADERS = [42, 92, 142, 192]
BARS = [x + 22 for x in FADERS]
DISPLAY = (270, 134)
KNOB = (270, 82)
# SparkFun board drawing in inches, origin at lower left. Map the long
# axis toward the rear of the console (90-degree CCW rotation).
MOTOR_DATUM = (2.70*25.4, .65*25.4)

def knob_board_xy(x, y):
    return KNOB[0] + MOTOR_DATUM[1]-y, KNOB[1] + x-MOTOR_DATUM[0]

KNOB_FIXINGS = [knob_board_xy(x*25.4,y*25.4) for x in (.1,3.25) for y in (.1,2.30)]
PANEL_FIXINGS = [(x, y) for x in (9, 111, 150, 303) for y in (8, 168)]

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
# Reuse only the populated blade, including its original male connector.
# No collector, carrier, Pico, Decora housing or fasteners are carried over.
led_body = compound(*(o.Shape for o in led.RootObjects if hasattr(o, 'Shape') and
                      (o.Name == 'BladePCB' or o.Name.startswith('Blade_'))))
fader_pcb = Part.read(str(INPUTS['pcb_step']))
oled = Part.read(str(INPUTS['oled_step']))
swap = App.Rotation(V(1, 1, 0), 180)
flip = App.Rotation(V(1, 0, 0), 180)

doc = App.newDocument('FaderBuddyConsoleV2')
doc.Label = 'FaderBuddy | four-channel console V2 (SmartKnob prototype layout)'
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
    rect(bx, YC, 12.6, 53)
    for k in (-41, 41):
        hole(bx, YC+k, 2.8)  # M2.5 through acrylic, baffle and rear cradle
for y in (43, 73, 103, 133):
    hole(17, y, 12.1)  # PV0 nominal +0.1 mm; verify kerf on a coupon
for x, y in PANEL_FIXINGS:
    hole(x, y, 3.4)
hole(*KNOB, 33.5)
for hx, hy in KNOB_FIXINGS:
    hole(hx, hy, 3.2)
# Mount the OLED from behind; the published hole axes are under the glass
# footprint. The panel holes are outboard and connect to a separate bracket.
# AA center is near X=30.75, Y=22.5 from the lower-left PCB datum.
dx, dy = DISPLAY
active_y = dy + 2.675
rect(dx, active_y, 57.1, 29.6)
for sx in (-1, 1):
    for sy in (-1, 1):
        hole(dx+sx*35, dy+sy*16.25, 2.8)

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
add('Acrylic', '4 mm laser-cut acrylic | V2 review', panel, (0.16, 0.19, 0.23))

# Two bed-flat open-top trays; the acrylic bridges their open seam.
base = box(W, D, 3, 0, 0, FLOOR)
wall = box(W, D, -FLOOR-3, 0, 0, FLOOR+3).cut(box(W-6, D-6, -FLOOR, 3, 3, FLOOR+3))
# Top-entry cable notch, no enclosed horizontal bridge to print.
wall = wall.cut(box(25, 5, 16, 254, D-4, -16))
# The ROB-22132 USB-C port faces the front; leave access to the plug.
wall = wall.cut(box(16, 5, 25, 238, -1, -25))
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
    blade = add(f'Blade{i}', f'CH{i} | bare RGBW30 blade + header', move(led_body, (bx, YC, 12.3), flip), (0.29, 0.34, 0.34), 0, refs)
    add(f'Optic{i}', f'CH{i} | 3 mm frosted acrylic insert, nominal 3 mm air gap', centered(12.2,52.6,3,bx,YC,1), (0.49, 0.82, 0.93), 18, refs)
    # Top baffle covers the board's edge lands, but clears all LED packages
    # and forward header solder tails. Rear shelf captures bare PCB edges.
    baffle = centered(18,88,3.5,bx,YC,-3.5)
    baffle = baffle.cut(centered(11.4,54,5,bx,YC,-4))
    baffle = baffle.cut(centered(7,14,5,bx,YC+30,-4))
    cradle = centered(18,88,2.7,bx,YC,-6.2)
    cradle = cradle.cut(centered(12.5,61.5,2,bx,YC+5.3,-4.75))
    cradle = cradle.cut(centered(10.5,61.5,4,bx,YC+5.3,-7))
    for k in (-41,41):
        fastener = cyl(1.4,8,bx,YC+k,-7)
        cradle, baffle = cradle.cut(fastener), baffle.cut(fastener)
    if i==1:
        assert cradle.common(blade.Shape).Volume < .05, 'rear cradle collides with blade'
        assert baffle.common(blade.Shape).Volume < .05, 'baffle collides with blade'
    for support in (cradle,baffle):
        assert support.isValid() and len(support.Solids)==1
        assert fader.Shape.common(support).Volume < .05
        for shell in trays:
            assert shell.common(support).Volume < .05
    add(f'Baffle{i}', f'CH{i} | print black LED baffle', baffle,(0.13,0.14,0.14))
    add(f'Cradle{i}', f'CH{i} | print bare blade rear cradle', cradle,(0.18,0.19,0.19))
    for o in (fader, pcb, blade):
        for shell in trays:
            if o.Shape.BoundBox.intersect(shell.BoundBox):
                assert o.Shape.common(shell).Volume < 0.05, f'{o.Label}: chassis interference'
    for candidate in (fader, pcb):
        assert candidate.Shape.common(blade.Shape).Volume < .05, f'{candidate.Label}: LED interference'

module = move(oled, (dx-30.75, dy-19.75, -4.08852))
add('OLED', 'Waveshare SKU 25742 | OEM STEP', module, (0.19, 0.29, 0.38), 0, refs)
add('Pixels', 'OLED active-area reference', centered(55.01,27.49,0.05,dx,active_y,-.49), (0.12, 0.15, 0.18), 0, refs)
# Rear bracket: four short PCB screws go in from the back, never through
# the front glass. The separate outboard spacers tie the bracket to acrylic.
# Leave room for the OEM STEP's rear mounting bosses/screws. Verify
# actual boss length in the received module before choosing fasteners.
backer = centered(76,44,3.1,dx,dy,-10.65).cut(centered(62.6,39.9,4,dx,dy,-11))
for sx in (-1,1):
    for sy in (-1,1):
        hx, hy = dx+sx*27.75,dy+sy*16.25
        backer = backer.fuse(centered(8,5,3.1,hx+sx*1.5,hy,-10.65))
        backer = backer.cut(cyl(1.4,4,hx,hy,-11))
        hx = dx+sx*35
        backer = backer.cut(cyl(1.4,4,hx,hy,-11))
        stand = cyl(2.3,7.55,hx,hy,-7.55).cut(cyl(1.4,8,hx,hy,-7.7))
        add(f'OLEDPost{sx+1}{sy+1}', 'OLED standoff | nominal 7.55 mm',stand,(0.53,0.53,0.56),0,refs)
backer = backer.removeSplitter()
assert backer.isValid() and len(backer.Solids)==1
assert backer.common(module).Volume < .05, 'OLED bracket collides with OEM module'
assert all(s.common(backer).Volume < .05 for s in trays)
add('OLEDBacker','OLED rear mount | print, M2.5 short screws',backer,(0.18,0.19,0.19))
# Packaging reserve only: not a routed board or mounting specification.
add('Coordinator', 'Coordinator PCB + harness reserve (90 x 62 x 22 mm)',
    box(90,62,22,213,15,FLOOR+3), (0.19,0.35,0.26), 72, refs)
kx, ky = KNOB
from math import cos, sin, radians
# Nominal rotor face z=2 mm; exact board-to-face spacing is set by the ROB
# hardware and shimmed with measured standoffs, not the model's assumed z.
rotor = cyl(16,12.8,kx,ky,-10.8).fuse(cyl(5.75,2.2,kx,ky,-13))
add('KnobRotor','ROB-22132 motor | nominal body envelope',rotor,(0.58,0.60,0.63),0,refs)
xx, yy = knob_board_xy(0,2.40*25.4)
knob_pcb = box(2.40*25.4,3.35*25.4,1.6,xx,yy,-17.6)
for hx, hy in KNOB_FIXINGS:
    knob_pcb = knob_pcb.cut(cyl(1.6,3,hx,hy,-18))
add('HapticPCB','ROB-22132 | vendor PCB outline and corner axes',knob_pcb,(0.54,0.22,0.19),0,refs)
knob_space = box(2.40*25.4,3.35*25.4,7,xx,yy,-24.6)
space = add('HapticClearance','ROB-22132 underside components reserve',knob_space,(0.63,0.36,0.21),80,refs)
for hx, hy in KNOB_FIXINGS:
    add(f'KnobPost{hx:.0f}{hy:.0f}','M3 adjustable spacer stack reference',
        cyl(2.5,16,hx,hy,-16).cut(cyl(1.6,16,hx,hy,-16)),(0.63,0.64,0.65),0,refs)
knob = cyl(15,2.8,kx,ky,2).fuse(cyl(18,10,kx,ky,4.8))
# Three M1.6 × 3 mm screw seats leave a nominal 2.2 mm flange and
# ~0.8 mm thread engagement. Confirm depth; do not exceed vendor ~1.5 mm.
for a in (0,120,240):
    x,y=kx+10.5*cos(radians(a)),ky+10.5*sin(radians(a))
    knob=knob.cut(cyl(.95,14,x,y,1.9)).cut(cyl(2,12,x,y,4.2))
add('Knob','36 mm SmartKnob cap | 3 x M1.6, 21 mm PCD',knob,(0.72,0.73,0.77))
assert knob.isValid() and len(knob.Solids)==1
assert panel.common(compound(knob,rotor,knob_pcb)).Volume < .05
assert all(s.common(knob_space).Volume < .05 for s in trays)
assert module.common(knob_space).Volume < .05
for i, y in enumerate((43, 73, 103, 133), 1):
    switch = cyl(5.9,16,17,y,-12).fuse(cyl(7,2,17,y,T)).fuse(cyl(4.5,1.5,17,y,T+2))
    add(f'Preset{i}', f'Preset {i} | E-Switch PV0H240SS envelope', switch, (0.62, 0.66, 0.71), 0, refs)
    assert panel.common(switch).Volume < .05

for o in doc.Objects:
    if hasattr(o, 'Shape'):
        assert o.Shape.isValid(), o.Name
assert len(panel.Solids) == 1
assert all(panel.common(o.Shape).Volume < .05 for o in refs.Group if o.Name.startswith(('Blade', 'Optic', 'OLED')))
for shell in trays:
    assert module.common(shell).Volume < .05, 'Display intersects chassis'
for o in refs.Group:
    if o.Name.startswith('Blade'):
        assert module.common(o.Shape).Volume < .05, 'Display intersects LED blade'
coordinator = doc.Coordinator.Shape
for o in refs.Group:
    if o.Name.startswith(('Blade', 'PCB', 'Fader', 'HapticClearance')):
        assert coordinator.common(o.Shape).Volume < .05, f'Coordinator reserve intersects {o.Label}'
if App.GuiUp:
    refs.Visibility = True
    for obj in refs.Group:
        obj.Visibility = obj.Name != 'HapticClearance'
doc.recompute()
doc.saveAs(str(OUT/'FaderBuddy-Console-V2.FCStd'))

# SVG is a 1:1 review drawing, not a cut release. Geometry matches the solid.
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{D}mm" viewBox="0 0 {W} {D}">',
       '<title>FaderBuddy V2 acrylic — review only, not for fabrication</title>',
       '<g fill="none" stroke="#ea2531" stroke-width="0.12">',
       f'<rect x="0" y="0" width="{W}" height="{D}"/>']
for kind, x, y, w, d in cuts:
    if kind == 'circle':
        svg.append(f'<circle cx="{x}" cy="{D-y}" r="{w/2}"/>')
    else:
        rx = w/2 if kind == 'slot' else 0
        svg.append(f'<rect x="{x-w/2}" y="{D-y-d/2}" width="{w}" height="{d}" rx="{rx}"/>')
svg += ['</g>', '</svg>']
(OUT/'Panel-V2-REVIEW.svg').write_text('\n'.join(svg)+'\n')
# A small first-article coupon uses exactly the population geometry of the
# full knob mount, so the rotor/spacer test does not waste a full faceplate.
left, bottom, cw, cd = 220, 8, 77, 98
coupon = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}mm" height="{cd}mm" viewBox="0 0 {cw} {cd}">',
          '<title>SmartKnob mount trial, 4 mm acrylic</title>',
          '<g fill="none" stroke="#ea2531" stroke-width="0.12">',
          f'<rect x="0" y="0" width="{cw}" height="{cd}"/>']
for (x,y), diameter in [(KNOB, 33.5)] + [(point, 3.2) for point in KNOB_FIXINGS]:
    coupon.append(f'<circle cx="{x-left:.3f}" cy="{cd+bottom-y:.3f}" r="{diameter/2}"/>')
coupon += ['</g>', '</svg>']
(OUT/'SmartKnob-4mm-coupon.svg').write_text('\n'.join(coupon)+'\n')
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewAxonometric()
    Gui.activeDocument().activeView().fitAll()
print(f'Console V2 saved in {OUT} ({len(cuts)} panel openings)')
