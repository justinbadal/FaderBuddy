"""FreeCAD V4: one direct USB-C EPR receptacle in an internal lower power bay.

In FreeCAD set INPUTS to paths `v3` (reinforced native assembly), `sink_step`
(Pier42 r2 board-only STEP, absolute KiCad origin), and `out`, then exec this.
Purchased module envelopes are separate objects, not print geometry.
"""
from pathlib import Path
import FreeCAD as App
import Part
import MeshPart

V=App.Vector
OUT=Path(INPUTS['out']); OUT.mkdir(parents=True,exist_ok=True)
PANEL=INPUTS.get('panel_extension',False)
W,D=312,176
SEAM=128
FLOOR,TOP=-80.0,-52.0
INNER=FLOOR+3
JOIN=[(22,11),(22,165),(156,11),(179 if PANEL else 163,165),(304,11),(306,165)]
SOCKET_X=145
PORT_Z=INNER+10.5
SINK_Z=INNER+(19.3 if PANEL else 7.4)
SWITCH_X,SWITCH_Z=174,-34.5
SLED_Z=INNER+3.4
SLED_HEIGHT=2.7
LOW_SLED_Z=INNER+1.8
MATERIAL=(.20,.22,.25)
# Each tuple is an explicit keepout, not an invented OEM hole pattern.
MODULES=[
 ('LEDConverter','Mean Well RSD-60L-5 / 5 V LED',11,18,60,128,25),
 ('ReturnBus','Covered Blue Sea 2300 return bus envelope',74,11,32,150,26),
 ('MotorBuck','Pololu #5673 / 6 V faders',137,23,36,44,16),
 ('MotorShunt','Pololu #3778 / motor-rail shunt + air space',154,70,22,31,16),
 ('AuxBuck','Pololu #4091 / 5 V logic and knob',110,108,26,26,13),
 ('AuxFuses','Two covered inline fuse holders',108,135.5 if PANEL else 139,21,30.5 if PANEL else 33,20),
 ('FuseLED','Blue Sea 5045 LED branch fuses',180,10,93,43,34),
 ('FuseMotor','Blue Sea 5045 motor branch fuses',180,58,93,43,34),
 ('EFuse','TI TPS26630-33EVM incl. terminals + capacitor',187,106,112,66,29),
 ('Splitters','Insulated connector reserve',276,15,25,83,20),
]
CHASE=(171,130,20,28)
RECESS={'LEDConverter','ReturnBus','FuseLED','FuseMotor','EFuse','AuxFuses','Splitters'}
LED_JACK_MOUNTS=[(x,y) for x in (20.5,90.5) for y in (150,166)]


def module_top(n):
    return LOW_SLED_Z if n in ('EFuse','ReturnBus') else SLED_Z


def box(x,y,z,w,d,h):
    return Part.makeBox(w,d,h,V(x,y,z))


def tile(x,y,z,w,d,h):
    return box(x-w/2,y-d/2,z,w,d,h)


def cyl(x,y,z,r,h,axis=None):
    return Part.makeCylinder(r,h,V(x,y,z),axis or V(0,0,1))


def fuse(*s):
    return s[0].multiFuse(list(s[1:])).removeSplitter()


def overlap(a,b):
    aa,bb=a.BoundBox,b.BoundBox
    if any(min(getattr(aa,k+'Max'),getattr(bb,k+'Max')) <=
           max(getattr(aa,k+'Min'),getattr(bb,k+'Min'))+1e-5 for k in ('X','Y','Z')):
        return 0.
    return a.common(b).Volume


def slot(x,y,z,width,length,depth):
    reach=(length-width)/2
    return fuse(tile(x,y,z,width,length-width,depth),cyl(x,y-reach,z,width/2,depth),
                cyl(x,y+reach,z,width/2,depth))


def add(name,label,shape,group,color=MATERIAL):
    assert shape.isValid(), name
    o=doc.addObject('Part::Feature',name);o.Label=label;o.Shape=shape;group.addObject(o)
    if App.GuiUp:o.ViewObject.ShapeColor=color
    return o


def stl(name,s):
    assert len(s.Solids)==1,name
    s=s.copy(); b=s.BoundBox;s.translate(V(-b.XMin,-b.YMin,-b.ZMin))
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.13,AngularDeflection=.20,Relative=False)
    assert m.isSolid(),name
    m.write(str(OUT/(name+'.stl')))


def group(name,label):
    o=doc.addObject('App::DocumentObjectGroup',name);o.Label=label;return o


def pilot(x,y,top):
    return cyl(x,y,top-4.5,2.30,4.55)

base_path=str(Path(INPUTS['v3']))
base=next((d for d in App.listDocuments().values() if d.FileName==base_path and d.getObject('SeamBridge2')),None)
base=base or App.openDocument(base_path)
assert base.getObject('SeamBridge2'),'use the reinforced/flush V3 native assembly'
doc=App.newDocument('FaderBuddyConsoleV4')
doc.Label='FaderBuddy V4 | one USB-C / internal power plinth'
upper=group('Upper','V3 upper console (retained face and hardware)')
lower=group('Lower','V4 power plinth prints')
electric=group('Power','Purchased power modules and service envelopes')

# Closing the legacy notches and skipping compound group proxies prevents
# duplicate wall geometry from appearing as ghost cutouts in the viewer.
chase=slot(CHASE[0],CHASE[1],-53,CHASE[2],CHASE[3],6)
front_axis=V(0,-1,0)
master=fuse(cyl(SWITCH_X,D+1.65,SWITCH_Z,9.4,1.65,front_axis),
            cyl(SWITCH_X,D,SWITCH_Z,8,33,front_axis),
            cyl(SWITCH_X,D-3,SWITCH_Z,10.8,5,front_axis),
            box(SWITCH_X-8.35,D-48,SWITCH_Z-8.9,16.7,18,17.8))
for o in base.Objects:
    if not hasattr(o,'Shape') or hasattr(o,'Group'):
        continue
    s=o.Shape.copy()
    if o.Name in ('CoordinatorPCB','DevKit','VHPlug'):
        s.translate(V(0,0,5))
    if o.Name in ('TrayLeft','TrayRight'):
        left=o.Name.endswith('Left')
        if not left:
            s=fuse(s,box(237.9,0,-25.1,16.2,3,25.1),box(253.9,D-3,-16.1,25.2,3,16.1)).cut(chase)
            s=s.cut(cyl(SWITCH_X,D+1,SWITCH_Z,8.15,5,front_axis))
        # Pockets let the tallest modules share previously unused height in
        # the upper air volume; retain the floor web everywhere else.
        for name,_,x,y,w,d,h in MODULES:
            if name in RECESS:
                zmax=module_top(name)+SLED_HEIGHT+h+.45
                s=s.cut(box(x-.3,y-.3,TOP-.5,w+.6,d+.6,zmax-TOP+.5))
        if not left:
            # Bridge the original knob and coordinator posts over the new
            # module pockets. Roots land in the undisturbed floor webs.
            s=fuse(s,box(224.5,6,-34.9,7.2,14,3.5),
                   box(224.5,6,-49.2,7.2,3,15.3),
                   box(224.5,93,-34.9,53,6,3.5),
                   box(274.2,93,-49.2,3.3,6,15.3))
            for xx,yy in ((218,115),(230,133)):
                s=fuse(s,box(183,yy-2.1,-43,xx-180,4.2,2.05),
                       box(183,yy-2.1,-49.2,3.3,4.2,8.65))
            for xx,yy in ((218,115),(230,133),(300,105),(300,153)):
                z=-43 if xx<250 else -44.2
                s=s.fuse(cyl(xx,yy,z,4,-39-z)).cut(cyl(xx,yy,-43.02,2.3,4.07))
            s=s.cut(box(295,105.7,-44.3,4.3,66,1.25))
        if left:
            s=s.fuse(box(86.9,150,-46.1,7.2,16,2.85))
            for x,y in LED_JACK_MOUNTS:
                z=-46.1 if (x,y)==(90.5,150) else -49.2
                s=s.fuse(cyl(x,y,z,3.7,-43.2-z)).cut(cyl(x,y,-47.23,2.3,4.08))
        if PANEL:
            s=s.cut(box(SOCKET_X-7.05,80.9,TOP-.5,14.1,38,6.9))
            s=s.cut(box(SOCKET_X-7.85,118,TOP-.5,15.7,53.7,9))
        for x,y in JOIN:
            if (x<SEAM)!=left: continue
            # The insert enters the upper tray's underside, not the face.
            s=s.fuse(cyl(x,y,TOP,4.4,6)).cut(cyl(x,y,TOP-.1,2.30,4.55))
        s=s.removeSplitter()
        assert overlap(s,master)<.05,(o.Name,'master switch')
        for name in ('CoordinatorPCB','KnobRotor','HapticPCB'):
            check=base.getObject(name).Shape.copy()
            if name=='CoordinatorPCB': check.translate(V(0,0,5))
            assert overlap(s,check)<.05,(o.Name,name)
        stl('Upper'+o.Name,s)
    c=(.25,.29,.34)
    if App.GuiUp and hasattr(o.ViewObject,'ShapeColor'): c=tuple(o.ViewObject.ShapeColor[:3])
    add(o.Name,o.Label,s,upper,c)

tray=fuse(box(0,0,FLOOR,W,D,3),box(0,0,INNER,W,D,TOP-INNER).cut(box(3,3,INNER,W-6,D-6,TOP-INNER+1)))
# Recessed lower case screws pass through wall-backed towers into upper inserts.
for x,y in JOIN:
    zspan=TOP-.03-INNER
    tower=cyl(x,y,INNER,4.7,zspan)
    rib=box(x-1.8,0 if y<88 else y,INNER,3.6,11,zspan)
    tray=fuse(tray,tower,rib).cut(cyl(x,y,FLOOR-.5,1.8,TOP-FLOOR+1))
    tray=tray.cut(Part.makeCone(3.1,1.8,1.3,V(x,y,FLOOR)))

# One USB-C inlet directly into the P42 module; no extension cable or other
# external receptacle. The lower case aperture is deliberately plug-shell sized.
if PANEL:
    # The retail plug's two-ear flange sits OUTSIDE the rear wall. Its
    # cable tail passes through the wall; the screws go in from inside.
    # Sketch gives no dimension between the holes: use clearance slots
    # for the ~16.2 mm imaged pitch, then transfer-fit the actual hardware.
    tray=tray.fuse(box(SOCKET_X-13.1,D-5.3,PORT_Z-6.2,26.2,3,12.4))
    tray=tray.cut(box(SOCKET_X-6.95,D-6,PORT_Z-5.15,13.9,7,10.3))
    for direction in (-1,1):
        x0,x1=sorted((SOCKET_X+7.7*direction,SOCKET_X+8.7*direction))
        axis=V(0,1,0)
        through=fuse(cyl(x0,D-6,PORT_Z,1.5,7,axis),cyl(x1,D-6,PORT_Z,1.5,7,axis),
                     box(x0,D-6,PORT_Z-1.5,x1-x0,7,3))
        tray=tray.cut(through)
else:
    tray=tray.cut(box(SOCKET_X-7.6,D-4,PORT_Z-4.4,15.2,5,8.8))
jack_pcb=box(16.5,147,-43.2,78,22,1.6)
# Female plugs / loom bend envelope, leaving a clear pass below the faders.
jack_mated=box(22,148,-41.6,66,20,12.5)
for obj in upper.Group:
    assert overlap(jack_pcb,obj.Shape)<.05,('LED jack PCB',obj.Name)
    assert overlap(jack_mated,obj.Shape)<.05,('LED jack loom',obj.Name)
add('LEDJackPCB','Four 2×3 LED jacks / PCB datum',jack_pcb,electric,(.15,.37,.25))
add('LEDJackLoom','Mated LED jack headers and cable bend reserve',jack_mated,electric,(.31,.37,.34))
add('MasterSwitch','Rear APIELE 16 mm latching power button + harness reserve',master,electric,(.74,.75,.77))
ring_boost=box(110,55,INNER+4,14,12,10)
add('LampBoost','Pololu 4945 5-to-12 V ring supply | insulated mount',ring_boost,electric,(.31,.38,.34))
# All outside controls and exhaust are on the same rear edge; air enters below.
fan_x,fan_z=43,INNER+12.5
for i in range(5):
    tray=tray.cut(box(fan_x-9,D-4,fan_z-9.8+4.3*i,18,5,2.4))
for i in range(6):
    tray=tray.cut(box(282,40+6*i,FLOOR-.2,16,3,3.5))
# The printed shell grille doubles as finger guard. Fan slots into four
# low-profile corner stops and is held by an internal elastomer strap.
for xx in (fan_x-14.2,fan_x+12.55):
    tray=tray.fuse(box(xx,D-9.8,fan_z-12.5,1.65,7,25))
fan=box(fan_x-12.5,D-13,fan_z-12.5,25,10,25)
add('Fan','Sunon 25×25×10 mm rear exhaust',fan,electric,(.38,.44,.48))

# P42 PCB local origin is its open Gerber outline x95..148, y88.5..111.5
# with receptacle on the x=95 end; board used directly at the rear wall.
sink=Part.read(str(INPUTS['sink_step']))
if PANEL:
    # Socket faces inward at y=118.4, raised above the shunt/loom corridor.
    sink.rotate(V(0,0,0),V(0,0,1),90)
    sink.translate(V(SOCKET_X-100,118.4-95,SINK_Z))
    mount_y=143.4
    axis=V(0,1,0)
    flange=fuse(box(SOCKET_X-6.7,D,PORT_Z-5.1,13.4,5,10.2),
                box(SOCKET_X-8.1,D,PORT_Z-4.4,16.2,5,8.8),
                cyl(SOCKET_X-8.1,D,PORT_Z,4.4,5,axis),
                cyl(SOCKET_X+8.1,D,PORT_Z,4.4,5,axis))
    slot_r,slot_dx=1.5,3.15
    opening=fuse(cyl(SOCKET_X-slot_dx,D+.5,PORT_Z,slot_r,5,axis),
                 cyl(SOCKET_X+slot_dx,D+.5,PORT_Z,slot_r,5,axis),
                 box(SOCKET_X-slot_dx,D+.5,PORT_Z-slot_r,slot_dx*2,5,slot_r*2))
    flange=flange.cut(opening)
    for d in (-8.1,8.1):
        flange=flange.cut(cyl(SOCKET_X+d,D-.1,PORT_Z,1.35,5.3,axis))
    shell=box(SOCKET_X-6.7,D-30,PORT_Z-4.9,13.4,30,9.8)
    male=box(SOCKET_X-6.7,81.4,SINK_Z-1,13.4,37,10.2)
    add('PanelFlange','External YINGAYOU B0HGCVV6RQ — shaped flange and USB-C socket',flange,electric,(.20,.22,.26))
    add('PanelOvermold','Panel extension 35 mm overmold envelope',shell,electric,(.19,.20,.22))
    add('PanelMale','Internal USB-C male plug and overmold envelope',male,electric,(.19,.20,.22))
    assembled=box(SOCKET_X-7.5,118.4,SINK_Z+1.51,15,53,10.49)
    add('SinkComponents','Pier42 component height reserve',assembled,electric,(.32,.47,.38))
    port_body=Part.makeCompound([flange,shell,male,assembled])
else:
    sink.rotate(V(0,0,0),V(0,0,1),-90)
    sink.translate(V(SOCKET_X+100,175.4+95,SINK_Z))
    mount_y=150.4
    port_body=box(SOCKET_X-4.7,167.7,SINK_Z+1.51,9.4,8.3,3.25)
    add('PortEnvelope','USB-C shell reserve; push cable directly into P42',port_body,electric,(.59,.61,.65))
assert abs(sink.BoundBox.YMax-(171.4 if PANEL else 175.4))<.1
add('P42Board','Pier42 EPR 140 W r2 board datum',sink,electric,(.16,.37,.28))
for x in (SOCKET_X-11.5,SOCKET_X+11.5):
    # Raised pedestals on extension version leave an uninterrupted cable path below.
    tray=tray.fuse(cyl(x,mount_y,INNER,4,SINK_Z-INNER)).cut(pilot(x,mount_y,SINK_Z))
# LED/RSD and eFuse use removable carrier sleds; no imaginary OEM mounting-hole
# dimensions. Drill the separate universal sleds against the module in hand.
sled_plans=[('LED',8,15,64,132),('Protection',184,104.5,118,68),('FuseLED',177,7,101,48),
            ('FuseMotor',177,55.3,101,48.8),('Motor',136,21,38,48),('Shunt',151.5,69.4,25.5,33),
            ('Aux',109,105,29,32),('ReturnBus',72.4,8,36,157)]
sled_shapes=[]
for name,x,y,w,d in sled_plans:
    sled_z=LOW_SLED_Z if name in ('Protection','ReturnBus') else SLED_Z
    sled=box(x,y,sled_z,w,d,SLED_HEIGHT)
    for xx in (x+4,x+w-4):
        for yy in (y+4,y+d-4):
            tray=tray.fuse(cyl(xx,yy,INNER,3.7,sled_z-INNER))
            depth=4.05 if name in ('Protection','ReturnBus') else 4.5
            tray=tray.cut(cyl(xx,yy,sled_z-depth,2.30,depth+.05))
            sled=sled.cut(cyl(xx,yy,sled_z-.1,1.7,3))
    for other in sled_shapes:
        assert sled.common(other).Volume<.01,name
    sled_shapes.append(sled)
    add('Sled'+name,name+' removable insulating drill-to-fit sled',sled,lower)
    stl('Sled-'+name,sled)

for name,label,x,y,w,d,h in MODULES:
    env=box(x,y,module_top(name)+SLED_HEIGHT,w,d,h)
    for other in upper.Group:
        assert overlap(env,other.Shape)<.05,(name,other.Name)
    if name not in RECESS:
        assert env.BoundBox.ZMax<TOP-1,name
    add(name,label+' | envelope',env,electric,(.31,.38,.34))
for i,(n,*_) in enumerate(MODULES):
    o=doc.getObject(n)
    for k,*_ in MODULES[i+1:]:
        assert overlap(o.Shape,doc.getObject(k).Shape)<.01,(n,k)
    assert overlap(o.Shape,sink)<.01,(n,'EPR')
    assert overlap(o.Shape,fan)<.01,(n,'fan')
    assert overlap(o.Shape,master)<.01,(n,'master switch')
    assert overlap(o.Shape,ring_boost)<.01,(n,'ring boost')
    if PANEL: assert all(overlap(o.Shape,part)<.01 for part in (flange,shell,male,assembled)),(n,'USB-C extension')
for obj in upper.Group:
    assert overlap(master,obj.Shape)<.05,('switch',obj.Name)
    if PANEL: assert all(overlap(part,obj.Shape)<.08 for part in (flange,shell,male,assembled)),('extension',obj.Name)

for side,x,w in (('Left',0,SEAM-.15),('Right',SEAM+.15,W-SEAM-.15)):
    s=tray.common(box(x,0,FLOOR,w,D,TOP-FLOOR)).removeSplitter()
    assert s.common(port_body).Volume<.04,(side,'USB-C port')
    assert s.common(sink).Volume<.04,(side,'EPR board')
    assert s.common(master).Volume<.04,(side,'master switch')
    assert s.common(ring_boost).Volume<.04,(side,'ring boost')
    for n,*_ in MODULES:
        assert s.common(doc.getObject(n).Shape).Volume<.05,(side,n)
    stl('LowerTray'+side,s)
    add('LowerTray'+side,'Internal power bay / '+side,s,lower)

if App.GuiUp:
    import FreeCADGui as Gui
    App.setActiveDocument(doc.Name)
    for g in (upper,lower,electric):
        g.Visibility=True
        for o in g.Group:
            o.Visibility=(o.Name!='HapticClearance')
    view=Gui.activeDocument().activeView();view.viewAxonometric();view.fitAll()
doc.recompute()
doc.saveAs(str(OUT/('FaderBuddy-Console-V4-Panel-USB-C.FCStd' if PANEL else 'FaderBuddy-Console-V4-One-USB-C.FCStd')))
print('V4 CAD: one rear USB-C inlet, internal power bay, unchanged 312 x 176 face.')
