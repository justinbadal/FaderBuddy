"""FreeCAD V3: concealed subframe, drop-in optics and the routed Rev C coordinator.

Provide INPUTS['v2'], ['coordinator_step'], ['out'] in FreeCAD's Python console.
"""
from pathlib import Path
import FreeCAD as App
import Part
import MeshPart

V=App.Vector
OUT=Path(INPUTS['out']); OUT.mkdir(parents=True,exist_ok=True)
W,D,FLOOR,T=312,176,-52,3
FLUSH=bool(INPUTS.get('flush_screws',False))
FLUSH_AXES=[(x,y) for x in (24,156,288) for y in (14,162)] if FLUSH else []
FACE_DRILL,FACE_SINK=3.4,6.1
FADERS=(42,92,142,192)
BARS=tuple(x+22 for x in FADERS)
PRESETS=(43,73,103,133)
SEAM=128
CASE=[(x,y) for x in (9,111,150,303) for y in (8,168)]
KX,KY=270,82
OX,OY=270,134
OLED_Y=136.675
# DK board assembly exported from KiCad in absolute X, -Y coordinates.
PX,PY,PZ=214,163,-44
COORD=[(PX+x,PY-y) for x,y in ((16,30),(86,10),(4,48),(86,58))]
MOTOR=[(KX+.65*25.4-y*25.4,KY+x*25.4-2.70*25.4) for x in (.1,3.25) for y in (.1,2.30)]


def box(w,h,d,x,y,z):
    return Part.makeBox(w,h,d,V(x,y,z))


def tile(w,h,d,x,y,z):
    return box(w,h,d,x-w/2,y-h/2,z)


def cyl(r,d,x,y,z):
    return Part.makeCylinder(r,d,V(x,y,z))


def shifted(s,x=0,y=0,z=0):
    s=s.copy(); s.translate(V(x,y,z)); return s


def fuse(*args):
    return args[0].multiFuse(list(args[1:])).removeSplitter()


def combine(*args):
    return Part.makeCompound(list(args))


def slot(w,h,d,x,y,z):
    offs=(h-w)/2
    return fuse(tile(w,h-w,d,x,y,z),cyl(w/2,d,x,y-offs,z),cyl(w/2,d,x,y+offs,z))


def cone(r0,r1,h,x,y,z):
    return Part.makeCone(r0,r1,h,V(x,y,z))


def add(name,label,shape,color,folder=None,visible=True):
    o=doc.addObject('Part::Feature',name); o.Label=label; o.Shape=shape
    if folder:
        folder.addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor=color
        o.ViewObject.Visibility=visible
    assert shape.isValid(),name
    return o


def group(name,label):
    o=doc.addObject('App::DocumentObjectGroup',name); o.Label=label; return o


def stl(name,shape):
    b=shape.BoundBox
    m=MeshPart.meshFromShape(Shape=shifted(shape,-b.XMin,-b.YMin,-b.ZMin),
                            LinearDeflection=.11,AngularDeflection=.19,Relative=False)
    assert m.isSolid(),name
    m.write(str(OUT/(name+'.stl')))

base_path=str(Path(INPUTS['v2']))
base=next((d for d in App.listDocuments().values()
           if d.FileName==base_path and d.getObject('OLEDBacker') and d.getObject('Cradle1')),None)
base=base or App.openDocument(base_path)
assert base.getObject('OLEDBacker') and base.getObject('Cradle1'), 'Use the final V2 assembly with rear brackets, not an early open copy.'
doc=App.newDocument('FaderBuddyConsoleV3')
doc.Label='FaderBuddy console V3 | '+('six flush face screws' if FLUSH else 'screwless top')+' and Rev C coordinator'
prints=group('Prints','Printed hardware')
refs=group('References','Purchased hardware and fit envelopes')
windows=group('Windows','Laser-cut optics')

# The ONLY cuts in the cosmetic panel are user-control and optical apertures.
cuts=[('slot',x,88,3.4,112) for x in FADERS]+[('rect',x,88,12.6,53) for x in BARS]
cuts += [('circle',17,y,14.4,14.4) for y in PRESETS]
cuts += [('circle',KX,KY,33.5,33.5),('rect',OX,OLED_Y,57.1,29.6)]
cuts += [('circle',x,y,FACE_DRILL,FACE_DRILL) for x,y in FLUSH_AXES]
face=box(W,D,T,0,0,0)
for kind,x,y,w,h in cuts:
    blank={'slot':lambda:slot(w,h,T+2,x,y,-1), 'circle':lambda:cyl(w/2,T+2,x,y,-1),
           'rect':lambda:tile(w,h,T+2,x,y,-1)}[kind]()
    face=face.cut(blank)
sink_depth=(FACE_SINK-FACE_DRILL)/2  # 90 degree included angle
for x,y in FLUSH_AXES:
    face=face.cut(cone(FACE_DRILL/2,FACE_SINK/2,sink_depth,x,y,T-sink_depth))
assert len(cuts)==14+len(FLUSH_AXES) and len(face.Solids)==1
add('Acrylic','3 mm acrylic face | '+('six 90° countersinks' if FLUSH else 'no fastener holes'),face,(.16,.19,.23))

# Frame splits on the tray seam, and never intersects the visible acrylic.
frame=box(W-6.3,D-6.3,2,3.15,3.15,-2)
for x in FADERS:
    # Short hidden tabs remain at the two M3 fader mounting axes.
    for lo,hi in ((12,23),(33,143),(153,164)):
        frame=frame.cut(box(19.7,hi-lo,3,x-9.85,lo,-2.5))
    for y in (28,148):
        frame=frame.cut(cyl(1.7,3.5,x,y,-3))
        frame=frame.cut(cone(1.7,3.1,1.4,x,y,-1.4))
for x in BARS:
    frame=frame.cut(tile(18.5,89,3,x,88,-2.5))
for y in PRESETS:
    frame=frame.cut(cyl(6.05,3,17,y,-2.5))
frame=frame.cut(cyl(17.2,3,KX,KY,-2.5))
frame=frame.cut(tile(62.5,40.4,3,OX,OY,-2.5))

# Standard insert family: M3, 4 mm long, 5 mm OD. Pilot goes in from below
# in the frame, from above in the tray posts. The 4.60 mm pilot is a spec
# for this print, not a substitute for the insert vendor's recommendations.
def frame_boss(shape,x,y,depth):
    shape=shape.fuse(cyl(4,depth,x,y,-depth))
    return shape.cut(cyl(2.30,4.45,x,y,-depth))

for x,y in CASE:
    frame=frame_boss(frame,x,y,6.2)
for x in BARS:
    for off in (-41,41):
        y=88+off
        frame=frame.fuse(tile(8,7,2,x,y+(2.5 if off>0 else -2.5),-2))
        frame=frame_boss(frame,x,y,5.1)
for x in (OX-35,OX+35):
    for y in (OY-16.25,OY+16.25):
        frame=frame_boss(frame,x,y,5.2)
# Only the cosmetic screw variant has separate topside pockets. These
# start at the top of the frame, not at the underside case screw axes.
frame_screws=group('FaceFasteners','Recessed hardware (envelopes)') if FLUSH else None
for x,y in FLUSH_AXES:
    frame=frame.fuse(cyl(4,5.25,x,y,-5.25)).cut(cyl(2.30,4.45,x,y,-4.45))
    head=cone(1.5,3.0,1.5,x,y,T-1.5)
    screw=fuse(head,cyl(1.5,4.5,x,y,T-6))
    assert face.common(screw).Volume<.05
    add(f'FaceScrew{round(x)}{round(y)}','M3×6 / 90° nominal envelope',screw,(.60,.62,.65),frame_screws)
frame=frame.removeSplitter()

# Floor and shell. External access to case bolts is only from the underside.
wall=box(W,D,-FLOOR-3,0,0,FLOOR+3).cut(box(W-6,D-6,-FLOOR,3,3,FLOOR+3))
for x,y,width,h in ((238,-1,16,25),(254,D-4,25,16)):
    wall=wall.cut(box(width,5,h,x,y,-h))
tray=box(W,D,3,0,0,FLOOR).fuse(wall)
if FLUSH:
    # Two shallow, continuous interior rails stiffen the floor beside the seam.
    # Neither sits under the coordinator or motor electronics.
    tray=fuse(tray,box(3,144,3.0,SEAM-4.15,16,FLOOR+3),
                   box(3,144,3.0,SEAM+1.15,16,FLOOR+3))
for x,y in CASE:
    post=cyl(4.5,-6.22-(FLOOR+3),x,y,FLOOR+3)
    rib=box(4 if FLUSH else 3,8,-6.22-(FLOOR+3),x-(2 if FLUSH else 1.5),0 if y<88 else y,FLOOR+3)
    parts=[tray,post,rib]
    if FLUSH:
        # Tapered foot gusset transfers the tower load into the tray floor.
        direction=1 if x<W/2 else -1
        a=V(x,y-1.75,FLOOR+3)
        b=V(x+direction*12,y-1.75,FLOOR+3)
        c=V(x,y-1.75,FLOOR+15)
        parts.append(Part.Face(Part.makePolygon([a,b,c,a])).extrude(V(0,3.5,0)))
    tray=fuse(*parts).cut(cyl(1.8,50,x,y,FLOOR-1))
    if FLUSH:
        # Molded 90° seat, flush M3 flat head; largest diameter on the floor exterior.
        tray=tray.cut(cone(3.1,1.8,1.3,x,y,FLOOR))
for points,top in ((COORD,PZ),(MOTOR,-23.6)):
    for x,y in points:
        tray=tray.fuse(cyl(4,top-(FLOOR+3),x,y,FLOOR+3)).cut(cyl(2.30,4.45,x,y,top-4.45))

bridges=[]
if FLUSH:
    for i,y in enumerate((20,156),1):
        # A removable bridge links both halves from inside, so neither the
        # acrylic nor the subframe alone carries the seam loads.
        tray=tray.fuse(tile(21,7,2.5,SEAM,y,FLOOR+3))
        bridge=tile(32,12,3,SEAM,y,-43)
        for x in (SEAM-7.5,SEAM+7.5):
            tray=tray.fuse(cyl(4,6,x,y,FLOOR+3)).cut(cyl(2.30,4.45,x,y,-47.45))
            bridge=bridge.cut(cyl(1.7,4,x,y,-43.5))
        assert bridge.common(tray).Volume<.05
        add(f'SeamBridge{i}',f'Seam bridge {i} | internal M3 attachments',bridge,(.27,.30,.33),prints)
        bridges.append(bridge)
        if i==1: stl('SeamBridge',bridge)

for side,x,w in (('Left',0,SEAM-.15),('Right',SEAM+.15,W-SEAM-.15)):
    shell=tray.common(box(w,D,-FLOOR,x,0,FLOOR)).removeSplitter()
    deck=frame.common(box(w,D,7,x,0,-7)).removeSplitter()
    for name,shape in (('Tray'+side,shell),('Frame'+side,deck)):
        assert len(shape.Solids)==1,(name,len(shape.Solids))
        add(name,name+' | concealed attachments',shape,(.22,.25,.28),prints)
        stl(name,shape)
    assert shell.common(deck).Volume<.05,side
assert face.common(frame).Volume < .05,'internal frame projects into acrylic'

for i,(x,bx) in enumerate(zip(FADERS,BARS),1):
    for prefix,dz,c in (('Fader',-2,(.6,.63,.65)),('PCB',-2,(.18,.35,.23)),
                        ('Cap',-1,(.80,.80,.76)),('Blade',-2,(.26,.35,.34))):
        s=shifted(base.getObject(f'{prefix}{i}').Shape,z=dz)
        add(f'{prefix}{i}',base.getObject(f'{prefix}{i}').Label,s,c,refs)
        if prefix in ('Fader','PCB','Blade'):
            assert frame.common(s).Volume < .05,f'{prefix}{i} hits subframe'
    for prefix in ('Baffle','Cradle'):
        s=shifted(base.getObject(f'{prefix}{i}').Shape,z=-2)
        for y in (47,129):
            s=s.cut(cyl(1.7,8,bx,y,-9))
            s=s.cut(cyl(4.1,3.25,bx,y,-5.2))
        assert s.common(frame).Volume < .05,f'{prefix}{i} hits insert boss'
        add(f'{prefix}{i}',f'{prefix} CH{i} | concealed M3 attachment',s,(.21,.25,.27),prints)
        if i==1: stl(prefix,s)
    add(f'Optic{i}',f'LED {i} frosted drop-in lens',tile(12.2,52.6,2,bx,88,1),(.57,.81,.90),windows)
for i,y in enumerate(PRESETS,1):
    s=shifted(base.getObject(f'Preset{i}').Shape,z=-2)
    assert s.common(face).Volume < .05 and s.common(frame).Volume < .05
    add(f'Preset{i}',f'E-Switch PV0H240SS {i} | frame mounted',s,(.73,.73,.72),refs)

for n in ('OLED','Pixels','KnobRotor','HapticPCB'):
    s=base.getObject(n).Shape
    add(n,base.getObject(n).Label,s,(.32,.34,.36),refs)
    assert s.common(frame).Volume<.05,n
for x,y in MOTOR:
    # Top of post is 10.6 mm below the motor body; spacers end at the PCB
    # underside, so adjacent PCB screw axes cannot clip the rotor.
    s=cyl(2.8,6,x,y,-23.6).cut(cyl(1.7,7,x,y,-24))
    assert s.common(doc.KnobRotor.Shape).Volume<.001
    add(f'MotorSleeve{round(x)}{round(y)}','ROB bottom support spacer | M3 / 6 mm',s,(.52,.56,.59),refs)

bracket=base.OLEDBacker.Shape.copy()
for x in (OX-35,OX+35):
    for y in (OY-16.25,OY+16.25):
        bracket=bracket.cut(cyl(1.7,4,x,y,-11))
        s=cyl(2.8,2.35,x,y,-7.55).cut(cyl(1.7,3,x,y,-7.8))
        add(f'OLEDSleeve{round(x)}{round(y)}','OLED ring spacer | nominal 2.35 mm',s,(.52,.56,.59),refs)
add('OLEDBacker','Rear OLED bracket | concealed M3 carrier mount',bracket,(.21,.25,.27),prints)
stl('OLEDBacker',bracket)
add('OLEDWindow','Light-frost 2 mm OLED lens, laser-cut separate',tile(56.7,29.2,2,OX,OLED_Y,1),(.57,.65,.70),windows)

# Step-in bezels are separate adhesive-backed retainers (not visible bolts).
for name,x,y,w,h in [('LEDLensSeat'+str(i),bx,88,12.6,53) for i,bx in enumerate(BARS,1)]+[
                         ('OLEDLensSeat',OX,OLED_Y,57.1,29.6)]:
    rim=fuse(tile(w+1.4,h+1.4,.75,x,y,-.75),tile(w-.25,h-.25,1,x,y,0))
    rim=rim.cut(tile(w-1.55,h-1.45,3,x,y,-1))
    assert rim.common(face).Volume<.05
    add(name,name+' adhesive-bonded black lip',rim,(.15,.16,.17),prints)
    if name in ('LEDLensSeat1','OLEDLensSeat'): stl(name,rim)

# Structural rotor flange engages the M1.6 holes. Separate cover conceals them.
knob=base.Knob.Shape.cut(cyl(17.2,1.2,KX,KY,13.65))
cover=cyl(17.05,1.1,KX,KY,13.65)
assert knob.common(face).Volume < .05
add('Knob','36 mm motor knob, recessed screw seats',knob,(.7,.71,.73),prints)
add('KnobCover','Snap-free cosmetic top | thin removable tape',cover,(.74,.75,.76),prints)
stl('Knob',knob); stl('KnobCover',cover)

coordinator=shifted(Part.read(str(INPUTS['coordinator_step'])),PX,PY,PZ)
add('CoordinatorPCB','Rev C routed 90 x 62 mm coordinator STEP',coordinator,(.19,.38,.26),refs)
module=box(69,25.4,12,216,PY-43.7,PZ+9)
add('DevKit','ESP32-S3 DevKitC-1 + socket envelope',module,(.24,.26,.29),refs)
# KiCad's installed model library lacks the VH header; include a conservative
# header + mated plug reserve rather than silently omitting J30 clearance.
input_plug=tile(11,11,20,PX+80.48,PY-46.5,PZ+1.6)
add('VHPlug','J30 keyed VH header + plug reserve',input_plug,(.8,.8,.76),refs)
assert combine(coordinator,module,input_plug).common(frame).Volume < .05
assert combine(coordinator,module,input_plug).common(bracket).Volume < .05
assert combine(coordinator,module,input_plug).common(doc.HapticPCB.Shape).Volume < .05
for bridge in bridges:
    assert bridge.common(combine(coordinator,module,input_plug)).Volume<.05
    for i in range(1,5):
        for name in ('Fader','PCB','Blade'):
            assert bridge.common(doc.getObject(f'{name}{i}').Shape).Volume<.05
for node in (doc.TrayLeft, doc.TrayRight):
    assert coordinator.common(node.Shape).Volume < .05, f'Coordinator STEP intersects {node.Name}'
    assert doc.KnobRotor.Shape.common(node.Shape).Volume < .05, f'Motor intersects {node.Name}'

doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    App.setActiveDocument(doc.Name)
    for g in (prints,refs,windows)+((frame_screws,) if frame_screws else ()):
        g.Visibility=True
        for o in g.Group: o.Visibility=True
    view=Gui.activeDocument().activeView(); view.viewAxonometric(); view.fitAll()
doc.saveAs(str(OUT/'FaderBuddy-Console-V3.FCStd'))


def svg(path,w,h,shapes):
    data=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">',
          '<g fill="none" stroke="#bc1421" stroke-width="0.12">']
    for kind,x,y,a,b in shapes:
        if kind=='circle': data.append(f'<circle cx="{x}" cy="{h-y}" r="{a/2}"/>')
        else: data.append(f'<rect x="{x-a/2}" y="{h-y-b/2}" width="{a}" height="{b}" rx="{a/2 if kind=="slot" else 0}"/>')
    path.write_text('\n'.join(data+['</g>','</svg>'])+'\n')


svg(OUT/'Face-3mm-REVIEW.svg',W,D,[('rect',W/2,D/2,W,D)]+cuts)
svg(OUT/'Frosted-inserts-2mm-REVIEW.svg',130,65,[('rect',8+i*16,32,12.2,52.6) for i in range(4)]+[
    ('rect',98,32,56.7,29.2)])
if FLUSH:
    (OUT/'Face-countersink-notes.txt').write_text(
        'Face top: six 90 degree countersinks in 3 mm cast acrylic.\n'
        'Laser DXF includes ONLY through profiles (3.40 mm clearance holes).\n'
        'After cutting, machine each 3.40 mm hole from the top for the chosen '
        'M3 x 6 screw; nominal 6.10 mm mouth, 1.35 mm deep. Match actual head '
        'diameter and leave about 1.65 mm flat thickness. Do not laser-engrave '
        'or counterbore to imitate a countersink. Tighten gently by hand.\n'
        '\nUnderside: the eight case recesses are built into the two tray STLs. '
        'They use 90-degree M3 flat-head case screws; do not drill more acrylic holes. '\
        'The two seam bridges mount inside on four additional M3 x 4 x 5 mm inserts.\n')
print(f'V3: 14 functional apertures and {len(FLUSH_AXES)} face screw holes. Outputs: {OUT}')
