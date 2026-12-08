"""5 degree wedge enclosure and coordinator-layout review. Not a fabrication export.

FreeCAD macro: INPUTS = {'v3': reinforced CAD, 'sink_step': r2 board-only STEP,
                         'out': review output directory}; exec this file.
"""
from pathlib import Path
from math import radians,tan
import FreeCAD as App
import Part
import MeshPart

V=App.Vector
OUT=Path(INPUTS['out']); OUT.mkdir(parents=True,exist_ok=True)
W,D=312,176
BOTTOM,INNER=-47,-44
ANGLE=5
SLOPE=tan(radians(ANGLE))
CASE=[(x,y) for x in (9,111,150,303) for y in (8,168)]
PORT_X,PORT_Z=164,-40
SW_X,SW_Z=193,-40
A=V(0,1,0)
GRAY=(.23,.26,.31)
MANUFACTURE=bool(INPUTS.get('coordinator_step'))


def box(x,y,z,w,d,h): return Part.makeBox(w,d,h,V(x,y,z))
def cyl(x,y,z,r,h,axis=None): return Part.makeCylinder(r,h,V(x,y,z),axis or V(0,0,1))
def bottom_at(y):return BOTTOM-SLOPE*y

def prism(x,w,profile):
    points=[V(x,y,z) for y,z in profile]
    return Part.Face(Part.makePolygon(points+[points[0]])).extrude(V(w,0,0))

def fuse(*shapes): return shapes[0].multiFuse(list(shapes[1:])).removeSplitter()


def overlap(a,b):
    aa,bb=a.BoundBox,b.BoundBox
    if any(min(getattr(aa,k+'Max'),getattr(bb,k+'Max')) <=
           max(getattr(aa,k+'Min'),getattr(bb,k+'Min'))+1e-5 for k in ('X','Y','Z')):
        return 0.
    return a.common(b).Volume


def group(n,label):
    o=doc.addObject('App::DocumentObjectGroup',n);o.Label=label;return o


def add(n,label,s,g,color=GRAY):
    assert s.isValid(),n
    o=doc.addObject('Part::Feature',n);o.Label=label;o.Shape=s;g.addObject(o)
    if App.GuiUp:o.ViewObject.ShapeColor=color
    return o


def stl(n,shape,rotation=None):
    s=shape.copy()
    if rotation:s.rotate(V(0,0,0),rotation[0],rotation[1])
    bb=s.BoundBox;s.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.15,AngularDeflection=.24,Relative=False)
    assert m.isSolid(),n
    folder=OUT/'Print-Prototype';folder.mkdir(exist_ok=True)
    m.write(str(folder/(n+'.stl')))


def bounds(n,label,x,y,z,w,d,h,color=(.24,.40,.33)):
    return add(n,label,box(x,y,z,w,d,h),hardware,color)

base_path=str(Path(INPUTS['v3']))
base=next((o for o in App.listDocuments().values() if o.FileName==base_path),None) or App.openDocument(base_path)
doc=App.newDocument('FaderBuddyV5Fit')
doc.Label='FaderBuddy V5 | 5° wedge • 50–65 mm • direct LED ports | fit review'
shell=group('Shell','Full-height walls and removable underside')
face=group('Face','Unchanged face, lenses and controls')
hardware=group('Hardware','Internal hardware and fit envelopes')
rear=group('Rear','Visible rear controls')
keep=group('Harness','Internal terminal and cable-bend reserves')

for o in base.Objects:
    if not hasattr(o,'Shape') or hasattr(o,'Group') or o.Shape.isNull():continue
    if o.Name in ('TrayLeft','TrayRight','SeamBridge1','SeamBridge2','CoordinatorPCB','DevKit','VHPlug'):continue
    vis=o.Name.startswith(('FaceScrew','Optic','Knob','Cap','Preset')) or o.Name in ('Acrylic','OLEDWindow')
    c=tuple(o.ViewObject.ShapeColor[:3]) if App.GuiUp and hasattr(o.ViewObject,'ShapeColor') else GRAY
    add(o.Name,o.Label,o.Shape,face if vis else hardware,c)

# Board has four direct 2x3 outputs; its added edge goes toward the front,
# away from the rear power switch. Only a placement envelope, not routed artwork.
coord_z=-38.5
if MANUFACTURE:
    routed=Part.read(str(INPUTS['coordinator_step']))
    routed.translate(V(214,163,coord_z))
    bb=routed.BoundBox
    assert abs(bb.XMin-214)<.05 and abs(bb.YMin-89)<.05 and abs(bb.ZMin-coord_z)<.05,bb
    coord=add('CoordinatorOutline','Routed V5 coordinator PCB (KiCad STEP)',routed,hardware,(.16,.37,.29))
else:
    coord=bounds('CoordinatorOutline','Coordinator / FM_MD - LED_Fader v1.0 / tsn_inc — placement',214,89,coord_z,90,74,1.6)
shift=V(0,0,coord_z+44)
devkit=base.DevKit.Shape.copy();devkit.translate(shift)
add('DevKit','ESP32-S3 DevKit retained',devkit,hardware,(.22,.31,.28))
led_ports=[]
for i,x0 in enumerate((6.8,21,35,49),1):
    x=214+x0
    o=bounds('LEDJack'+str(i),f'J{20+i} LED {i} / 2×3 2.54 mm straight-through',x-1.3,94,coord_z+1.6,5.1,7.7,3.0,(.15,.16,.18))
    led_ports.append(o)
    add('LEDPlug'+str(i),f'LED{i} low-profile mating plug + cable turn',box(x-1.7,83.6,coord_z+4.6,6,18.4,13.5),keep,(.48,.39,.25))
for n,desc,x,y,w,d,h in (
    ('LED5VInput','Dedicated LED 5 V feed • mated Mini-Fit Jr',287,89.5,16,12,23),
    ('LogicPlugs','Fader IO connector access',217,150.8,74,11.5,14),
    ('OLEDPlug','OLED plug envelope',276,145.7,20.5,4.8,14),
    ('AuxSignalPlugs','Preset and knob UART plugs',269,103.9,27,8.2,14),
    ('LEDProtection','Four onboard LED fuses and copper feed reserve',220,102,48,5,3)):
    bounds(n,desc,x,y,coord_z+1.6,w,d,h)

# Smaller converters and provision for a low-profile guard/distribution board.
# The fitted-size boxes include standoffs and short low-entry lead exits.
for q in (
 ('LEDBuck','Pololu #5671 5 V LED buck',13,123,-42.3,48,36,13),
 ('MotorBuck','Pololu #5673 6 V motor buck',63,123,-42.3,46,36,13),
 ('AuxBuck','Pololu #4091 5 V auxiliary buck',274,42,-42.2,29,29,13),
 ('Guard','65 × 36 mm 28 V input guard, mounted-component envelope',206,39,-42.2,65,36,20.5),
 ('MotorShunt','Pololu #3778 shunt and standoffs',53,54,-42.1,23,34,12),
 ('MotorReservoir','Motor reservoir capacitor | horizontal mount reserve',106,47,-42,23,22,12),
 ('LampBoost','Pololu #4945 12 V ring supply',227,148,-49.5,14,13,10),
 ('Fan','25 × 25 × 10 mm rear exhaust',30.5,163,-47,25,10,25)):
    bounds(*q)

if INPUTS.get('guard_step'):
    guard_pcb=Part.read(str(INPUTS['guard_step']))
    guard_pcb.translate(V(106,175,-42.2))
    bb=guard_pcb.BoundBox
    assert abs(bb.XMin-206)<.05 and abs(bb.YMin-39)<.05 and abs(bb.ZMin+42.2)<.05,bb
    add('GuardPCB','Routed V5 power guard (KiCad STEP)',guard_pcb,hardware,(.19,.42,.34))

# R2 bare board is a source-derived solid. The 12 mm high component stack
# does not sit over a fader tail, only the shallow USB end crosses that area.
sink=Part.read(str(INPUTS['sink_step']))
sink.rotate(V(0,0,0),V(0,0,1),90)
sink.translate(V(125-100,112-95,-42.1))
add('P42Board','Internal Pier42 r2 PCB',sink,hardware,(.18,.39,.30))
bounds('P42Tall','Pier42 selectors / terminal envelope',117.5,126,-40.59,15,39,10.49)
bounds('P42Near','Pier42 receptacle envelope',120.2,112,-40.59,9.6,14,4.5)
add('InternalPlug','YINGAYOU plug body in Pier42',box(118.3,75,-41.1,13.4,37,7.4),keep,(.20,.21,.22))

# Rear visible Amazon flange uses the 25 × 10.2 × 5 outline in the supplied
# drawing. The little ears are not just a rectangular USB-C opening.
fl=fuse(box(PORT_X-6.7,D,PORT_Z-5.1,13.4,5,10.2),box(PORT_X-8.1,D,PORT_Z-4.4,16.2,5,8.8),
        cyl(PORT_X-8.1,D,PORT_Z,4.4,5,A),cyl(PORT_X+8.1,D,PORT_Z,4.4,5,A))
opening=fuse(box(PORT_X-3.15,D+.6,PORT_Z-1.45,6.3,5,2.9),
             cyl(PORT_X-3.15,D+.6,PORT_Z,1.45,5,A),cyl(PORT_X+3.15,D+.6,PORT_Z,1.45,5,A))
fl=fl.cut(opening)
for o in (-8.1,8.1):fl=fl.cut(cyl(PORT_X+o,D-.1,PORT_Z,1.4,5.3,A))
add('PanelFlange','YINGAYOU B0HGCVV6RQ • outer flange',fl,rear,(.15,.18,.20))
add('MasterButton','APIELE 16 mm latching rear master button',cyl(SW_X,D,SW_Z,9.4,1.65,A),rear,(.73,.74,.76))
add('MasterBody','APIELE switch nut, terminals and plug',
    fuse(cyl(SW_X,D-3,SW_Z,10.8,5,-A),cyl(SW_X,D,SW_Z,8,33,-A),
         box(SW_X-8.35,D-48,SW_Z-8.9,16.7,18,17.8)),hardware,(.58,.60,.61))
add('PanelTail','Panel USB-C molded inner cable tail',box(PORT_X-6.7,D-30,PORT_Z-4.9,13.4,30,9.8),keep,(.18,.19,.20))

# Face-local coordinates: the floor slopes down at the rear. Rotate the
# assembled review model 5° about X at the end so the desk plane is flat.
outer=prism(0,W,[(0,INNER),(D,INNER-SLOPE*D),(D,0),(0,0)])
wall=outer.cut(box(3,3,-68,W-6,D-6,69))
wall=wall.cut(box(PORT_X-6.95,D-5,PORT_Z-5.15,13.9,6,10.3))
for x in (PORT_X-8.1,PORT_X+8.1):wall=wall.cut(cyl(x,D-5,PORT_Z,1.5,6,A))
wall=wall.cut(cyl(SW_X,D-5,SW_Z,8.15,6,A))
for i in range(5):wall=wall.cut(box(34,D-4,-44+4.3*i,18,5,2.4))

bottom=prism(0,W,[(0,BOTTOM),(D,bottom_at(D)),(D,bottom_at(D)+3),(0,BOTTOM+3)])
for i in range(6):bottom=bottom.cut(box(276,7+5*i,-68,20,2.6,29))
panels={n:wall.common(box(x,y,-68,w,d,69)) for n,x,y,w,d in
        [('Front',0,0,W,3),('Rear',0,D-3,W,3),('Left',0,3,3,D-6),('Right',W-3,3,3,D-6)]}
# Short-panel tabs slide into the long walls; the fitted face traps them.
for short in ('Left','Right'):
    isleft=short=='Left'
    for long in ('Front','Rear'):
        back=long=='Rear'
        tab=box(1.5 if isleft else W-8.1,D-20 if back else 15,-27,6.6,5,16)
        receiver=box(3 if isleft else W-10,D-22 if back else 2.85,-30,7,19.15,20)
        recess=box(2.75 if isleft else W-8.45,D-20.25 if back else 14.75,-28.0,5.7,5.5,19)
        panels[short]=panels[short].fuse(tab).removeSplitter()
        panels[long]=fuse(panels[long],receiver).cut(recess)
# Rear fan sits against the slots, seated on a shelf; twin rail slots
# accept a reusable tie around the fan body, away from the blades.
for x in (28.5,55.8):
    clip=box(x,162.8,-47.2,1.8,10.35,25.5)
    clip=clip.cut(box(x-.1,165,-36,2,3.9,3.2))
    panels['Rear']=fuse(panels['Rear'],clip)
panels['Rear']=fuse(panels['Rear'],box(28.5,162.8,-48.6,29.1,10.35,1.6))
# Eight hidden screws clamp the face frames, long-wall posts and bottom.
for x,y in CASE:
    back=y>88;long='Rear' if back else 'Front'
    z=bottom_at(y)
    tube=cyl(x,y,z+3.4,4.4,-6.2-z-3.4)
    rib=box(x-1.7,y if back else 2.85,z+3.5,3.4,5.2,-6.2-z-3.5)
    panel=fuse(panels[long],tube,rib)
    panels[long]=panel.cut(cyl(x,y,z-.5,1.8,-5-z)).removeSplitter()
    bottom=bottom.cut(cyl(x,y,z-.7,1.8,5.3)).cut(Part.makeCone(3.1,1.8,1.3,V(x,y,z-.03)))
for n,panel in panels.items():
    assert len(panel.Solids)==1,n
    add('Case'+n,n+' • single full-height keyed panel',panel,shell)
mounts=group('Mounts','Insulating module sleds and support posts')
sleds={}
for n in ('LEDBuck','MotorBuck','Guard','AuxBuck','MotorShunt','MotorReservoir','LampBoost'):
    bb=doc.getObject(n).Shape.BoundBox
    plate=box(bb.XMin,bb.YMin,bb.ZMin-2.2,bb.XLength,bb.YLength,2.2)
    for x in (bb.XMin+3.4,bb.XMax-3.4):
        for y in (bb.YMin+3.4,bb.YMax-3.4):
            floor=bottom_at(y)+3.4
            if floor<bb.ZMin-2.2:
                plate=plate.fuse(cyl(x,y,floor,3.2,bb.ZMin-2.2-floor+.1)).removeSplitter()
                h=min(4.4,bb.ZMin-floor-.5)
                if h>1.2:
                    radius=2.3 if h>=4.1 else 1.25
                    plate=plate.cut(cyl(x,y,floor-.05,radius,h+.05))
                    floor_z=bottom_at(y)
                    bottom=bottom.cut(cyl(x,y,floor_z-.6,1.7,5))
                    bottom=bottom.cut(Part.makeCone(3.1,1.7,1.4,V(x,y,floor_z-.1)))
    sleds[n]=plate
    add('Sled'+n,n+' insulating transfer-drill sled',plate,mounts)
for i,(x,y) in enumerate(((230,133),(300,153),(218,115),(300,107.6)),1):
    z=bottom_at(y)+2.5
    post=cyl(x,y,z,3.8,coord_z-z).cut(cyl(x,y,coord_z-4.45,2.3,4.5))
    bottom=bottom.fuse(post).removeSplitter()
for i,x in enumerate((113.5,136.5),1):
    y=137;z=bottom_at(y)+2.5
    post=cyl(x,y,z,3.7,-42.1-z).cut(cyl(x,y,-46.55,2.3,4.5))
    bottom=bottom.fuse(post).removeSplitter()
add('BottomCover','Removable flat underside with PCB mounting posts',bottom,shell)

# Measure reservations against actual reference parts and each other. Record
# residual collisions honestly; there is no print release for this model.
proposed=('CoordinatorOutline','DevKit','LED5VInput','LogicPlugs','OLEDPlug','AuxSignalPlugs',
          'LEDProtection','LEDBuck','MotorBuck','AuxBuck','Guard','MotorShunt','MotorReservoir',
          'LampBoost','Fan','P42Board','P42Tall','P42Near','MasterBody',
          *[o.Name for o in led_ports],*[o.Name for o in keep.Group])
new=[doc.getObject(n) for n in proposed]
old=[o for o in hardware.Group+face.Group if o.Name not in proposed]
allowed={frozenset((f'LEDJack{i}',f'LEDPlug{i}')) for i in range(1,5)}
allowed.update((frozenset(('CoordinatorOutline','DevKit')),frozenset(('P42Near','P42Tall')),frozenset(('Guard','GuardPCB'))))
issues=[]
for i,o in enumerate(new):
    for other in new[i+1:]+old+shell.Group:
        if frozenset((o.Name,other.Name)) in allowed:continue
        v=overlap(o.Shape,other.Shape)
        if v>.1:issues.append((o.Name,other.Name,round(v,2)))
rotation=App.Rotation(V(1,0,0),ANGLE)
origin=App.Placement(V(0,0,-rotation.multVec(V(0,0,BOTTOM)).z),rotation)
if MANUFACTURE:
    for n,panel in panels.items():
        orient={'Front':(V(1,0,0),90),'Rear':(V(1,0,0),-90),
                'Left':(V(0,1,0),-90),'Right':(V(0,1,0),90)}[n]
        stl('V5-'+n,panel,orient)
    stl('V5-Bottom',bottom,(V(1,0,0),ANGLE))
    for n,shape in sleds.items():
        if len(shape.Solids)==1:stl('V5-Sled-'+n,shape)
for g in (shell,face,hardware,rear,keep,mounts):
    for o in g.Group:o.Placement=origin.multiply(o.Placement)
front=rotation.multVec(V(0,0,3)).z-rotation.multVec(V(0,0,BOTTOM)).z
back=rotation.multVec(V(0,D,3)).z-rotation.multVec(V(0,D,bottom_at(D))).z
assert 49<front<51 and 64<back<66
report='# V5 fit-review checks\n\n'+f'Tilt: **{ANGLE}°**. Case height: **{front:.1f} mm front / {back:.1f} mm rear**. Face: **312 × 176 mm**.\n\n'
report+=('Checked and unresolved envelope contacts (mm³):\n\n'+''.join(f'- {a} / {b}: {v}\n' for a,b,v in issues)
         if issues else 'No overlaps between checked component, connector and shell envelopes.\n')
report+='\nNot checked: full loom routing, heat rise, glass/print tolerances, exact component and terminal fit, USB extension EPR behavior.\n'
(OUT/'FIT-CHECKS.md').write_text(report)

if App.GuiUp:
    import FreeCADGui as Gui
    App.setActiveDocument(doc.Name)
    v=Gui.activeDocument().activeView()
    def camera(line):
        d=V(*line);right=V(0,0,1).cross(d)
        if right.Length<.001:right=V(1,0,0)
        v.setCameraOrientation(App.Rotation(right,d.cross(right),d,'ZXY').Q)
        v.fitAll();Gui.updateGui()
    def save(name,line):
        camera(line);v.saveImage(str(OUT/name),1600,1000,'Current')
    for o in hardware.Group+keep.Group+mounts.Group:o.Visibility=False
    save('V5-Rear.png',(-.52,1,.57))
    save('V5-Side.png',(1,0,0))
    for o in hardware.Group+keep.Group+mounts.Group:o.Visibility=True
    for o in face.Group+shell.Group:o.Visibility=False
    save('V5-Internal.png',(-.05,-.08,-1))
    for o in face.Group+shell.Group:o.Visibility=True
    for o in hardware.Group+keep.Group+mounts.Group:o.Visibility=False
    camera((-.52,1,.57))
doc.recompute();doc.saveAs(str(OUT/'FaderBuddy-V5-5deg-Wedge-Fit-Review.FCStd'))
print(report)
