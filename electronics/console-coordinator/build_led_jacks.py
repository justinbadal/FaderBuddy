"""Build the separate 78 x 22 mm, four-channel LED jack PCB for Rev C.

No SMT, active circuitry, connected DOUT, or joined power branches. A 2x3
straight-through cable per blade. Run with KiCad's pcbnew Python bindings.
"""
from pathlib import Path
import sys
import pcbnew as p

ROOT = Path('/usr/share/kicad/footprints')
ORIGIN = (100, 100)
b = p.BOARD()


def mm(v):
    return p.FromMM(v)


def pt(x, y):
    return p.VECTOR2I(mm(x + ORIGIN[0]), mm(y + ORIGIN[1]))


def footprint(lib, name, ref, x, y):
    f = p.FootprintLoad(str(ROOT / (lib + '.pretty')), name)
    assert f is not None, name
    f.SetFPID(p.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetPosition(pt(x, y))
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    b.Add(f)
    return f


def route(net, layer, width, *points):
    for a, z in zip(points, points[1:]):
        t = p.PCB_TRACK(b)
        t.SetStart(pt(*a)); t.SetEnd(pt(*z)); t.SetLayer(layer)
        t.SetWidth(mm(width)); t.SetNet(net); b.Add(t)


def label(s, x, y, layer=p.F_SilkS, size=.85, align=None):
    obj = p.PCB_TEXT(b)
    obj.SetText(s); obj.SetPosition(pt(x, y)); obj.SetLayer(layer)
    obj.SetTextSize(p.VECTOR2I(mm(size), mm(size))); obj.SetTextThickness(mm(.13))
    if align is not None:
        obj.SetHorizJustify(align)
    if layer == p.B_SilkS:
        obj.SetMirrored(True)
    b.Add(obj)


edge = p.PCB_SHAPE(b)
edge.SetShape(p.SHAPE_T_RECT); edge.SetStart(pt(0, 0)); edge.SetEnd(pt(78, 22))
edge.SetLayer(p.Edge_Cuts); edge.SetWidth(mm(.05)); b.Add(edge)
for i, (x, y) in enumerate(((4, 3), (4, 19), (74, 3), (74, 19)), 1):
    footprint('MountingHole', 'MountingHole_3.2mm_M3', f'H{i}', x, y)

for i in range(1, 5):
    x, y, q = 14.4 + 16.15 * (i - 1), 4.9, 16.8
    out = footprint('Connector_PinHeader_2.54mm', 'PinHeader_2x03_P2.54mm_Vertical',
                    f'J{i}', x, y)
    feed = footprint('Connector_JST', 'JST_VH_B3P-VH_1x03_P3.96mm_Vertical',
                     f'J{i + 10}', x - 3.96, q)
    power, gnd, data = (p.NETINFO_ITEM(b, f'LED{i}_{n}') for n in ('5V_FUSED', 'RETURN', 'DIN'))
    for n in (power, gnd, data): b.Add(n)
    for a in out.Pads():
        net = {'1': power, '2': power, '3': gnd, '4': gnd, '5': data}.get(a.GetNumber())
        if net: a.SetNet(net)
    for a in feed.Pads():
        a.SetNet({'1': power, '2': gnd, '3': data}[a.GetNumber()])
    # Pin 1+2 and 3+4 duplicated for current sharing at each connector.
    route(power, p.F_Cu, 1.25, (x - 3.96, q), (x - 3.96, y), (x, y), (x + 2.54, y))
    route(gnd, p.B_Cu, 1.25, (x, q), (x, 14.35), (x + 6.4, 14.35),
          (x + 6.4, y + 2.54), (x + 2.54, y + 2.54), (x, y + 2.54))
    route(data, p.F_Cu, .38, (x + 3.96, q), (x + 3.96, 12.65),
          (x, 12.65), (x, y + 5.08))
    label(f'LED {i}', x + 1.25, 2.75, size=1)
    label('1', x - 2.25, y, size=.8)
    for pin, marker in enumerate(('+5', 'G', 'D')):
        label(marker, x - 3.96 + 3.96 * pin, 19.55, p.B_SilkS)
    for j, (left, right) in enumerate((('+5', '+5'), ('G', 'G'), ('D', 'NC'))):
        label(left, x - 2.1, y + 2.54 * j, p.B_SilkS)
        label(right, x + 4.7, y + 2.54 * j, p.B_SilkS)
label('FADERBUDDY / LED JACKS / 2 OZ', 39, 2.75, p.B_SilkS)
assert sum(1 for f in b.GetFootprints() for a in f.Pads() if a.GetNetCode() > 0) == 32
p.SaveBoard(sys.argv[1], b)
