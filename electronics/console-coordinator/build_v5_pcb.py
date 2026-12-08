"""Extend the routed Rev C into the separate direct-LED V5 coordinator.

Original logic routes, footprint locations and netlist UUIDs are retained.
The added LED feed is a separate 5 V / return domain with four fuses.
Run with the KiCad 10 pcbnew Python. No autorouter required.
"""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import pcbnew as p
from devkit_pinout import DEVKIT_NAMES

ROOT=Path(__file__).resolve().parent
V5=Path(sys.argv[1]).resolve()
V5.mkdir(parents=True,exist_ok=True)
FP=Path('/usr/share/kicad/footprints')
subprocess.run([sys.executable,str(ROOT/'build_schematic.py'),'--v5-dir',str(V5)],check=True)
name='console-coordinator'
board=V5/(name+'.kicad_pcb')
shutil.copyfile(ROOT/(name+'.kicad_pro'),V5/(name+'.kicad_pro'))
xml=V5/'nets.xml'
subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(xml),str(V5/(name+'.kicad_sch'))],check=True)
root=ET.parse(xml)
old=(ROOT/(name+'.kicad_pcb')).read_text()
old,nremoved=re.subn(r'\n\t\(footprint [^\n]*\n(?:(?!\n\t\)).)*?\(property "Reference" "J2[1-4]"(?:(?!\n\t\)).)*\n\t\)', '', old, flags=re.S)
assert nremoved==4,nremoved
board.write_text(old)
b=p.LoadBoard(str(board))
mm=p.FromMM

def pt(x,y):return p.VECTOR2I(mm(x),mm(y))
def xy(v):return p.ToMM(v.x),p.ToMM(v.y)

def route(net, layer, width, *points):
    for a,z in zip(points,points[1:]):
        if a==z:continue
        t=p.PCB_TRACK(b);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetLayer(layer)
        t.SetWidth(mm(width));t.SetNet(net);b.Add(t)

def via(net,x,y,width=.8,drill=.38):
    v=p.PCB_VIA(b);v.SetPosition(pt(x,y));v.SetWidth(mm(width));v.SetDrill(mm(drill));v.SetNet(net)
    v.SetLayerPair(p.F_Cu,p.B_Cu); b.Add(v)

def label(txt,x,y,back=False,size=.8):
    o=p.PCB_TEXT(b);o.SetText(txt);o.SetPosition(pt(x,y));o.SetTextSize(pt(size,size));o.SetTextThickness(mm(.14))
    o.SetLayer(p.B_SilkS if back else p.F_SilkS);o.SetMirrored(back);b.Add(o)

nets={}
pins={}
for e in root.findall('./nets/net'):
    key=e.get('name')
    n=b.FindNet(key)
    if not n:
        n=p.NETINFO_ITEM(b,key);b.Add(n)
    nets[key]=n
    for pin in e.findall('node'):pins[(pin.get('ref'),pin.get('pin'))]=n

# Remove only the ground stubs for the old signal-only sockets. The presets
# and logic retain their existing ground pours; LED_RETURN stays isolated.
anchors={(x,55) for x in (8,20,32,44)}
strip={(21.4058,56.4058),(32,56.4058),(44,56.4058)}
removed=0
for t in list(b.GetTracks()):
    a,z=xy(t.GetStart()),xy(t.GetEnd())
    if t.GetNetname()=='/GND' and (a in anchors or z in anchors or a in strip or z in strip):
        b.DeleteNative(t);removed+=1
assert removed==8,removed

for d in list(b.GetDrawings()):
    if d.GetLayer()==p.Edge_Cuts:
        b.DeleteNative(d)
        continue
    if isinstance(d,p.PCB_TEXT):
        x,y=xy(d.GetPosition());s=d.GetText()
        if s=='KNOB UART' and d.GetLayer()==p.F_SilkS:
            d.SetPosition(pt(76.5,50.15))
        if re.fullmatch('LED [1-4] SIG',s) or (7.9<=x<=46.6 and 50.85<=y<=51.5 and s in ('G','D','GND','DATA')):
            b.DeleteNative(d)
edge=p.PCB_SHAPE(b);edge.SetShape(p.SHAPE_T_RECT);edge.SetStart(pt(0,0));edge.SetEnd(pt(90,74))
edge.SetLayer(p.Edge_Cuts);edge.SetWidth(mm(.05));b.Add(edge)

positions={f'J{20+i}':(x,62.7) for i,x in enumerate((6.8,21,35,49),1)}
positions.update({f'F{i}':(x+6.25,58.55) for i,x in enumerate((6.8,21,35),1)})
positions['F4']=(57.0,63.1)
b.FindFootprintByReference('H4').SetPosition(pt(86,55.4))
positions['J32']=(79,63.0)
for e in root.findall('./components/comp'):
    ref=e.get('ref')
    if ref not in positions:continue
    ident=e.findtext('footprint');lib,part=ident.split(':');x,y=positions[ref]
    f=p.FootprintLoad(str(FP/(lib+'.pretty')),part);assert f
    f.SetFPID(p.LIB_ID(lib,part));f.SetReference(ref);f.SetValue(e.findtext('value'))
    f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetPosition(pt(x,y))
    if ref=='F4': f.SetOrientationDegrees(90)
    path=p.KIID_PATH();path.push_back(p.KIID(e.findtext('tstamps')));f.SetPath(path)
    f.SetSheetname(name);f.SetSheetfile(name+'.kicad_sch');b.Add(f)
    for pad in f.Pads():
        if pad.GetNumber():pad.SetNet(pins[(ref,pad.GetNumber())])

power,ground=nets['/LED_5V_IN'],nets['/LED_RETURN']
# Paired 4.2 mm inlet pins and continuous 3 mm bus traces. Specify 2 oz
# outer copper, and verify closed-box temperature under the full LED budget.
route(power,p.B_Cu,3,(9,59.45),(79,59.45),(83.2,59.45),(83.2,63))
route(power,p.B_Cu,2.2,(79,59.45),(79,63))
route(ground,p.F_Cu,3,(11.9,71.5),(79,71.5),(83.2,71.5),(83.2,68.5))
route(ground,p.F_Cu,2.2,(79,71.5),(79,68.5))
for i,x in enumerate((6.8,21,35,49),1):
    f=b.FindFootprintByReference(f'F{i}')
    a,z=[xy(f.FindPadByNumber(str(k)).GetPosition()) for k in (1,2)]
    for offset in (-.49,.49):
        if i!=4:
            v=a[0]+offset
            via(power,v,61.1)
            route(power,p.B_Cu,.9,(v,61.1),(v,59.45))
            route(power,p.F_Cu,.75,(v,61.1),(v,a[1]))
        else:
            y=a[1]+offset
            via(power,59.68,y)
            route(power,p.B_Cu,.9,(59.68,y),(59.68,59.45))
            route(power,p.F_Cu,.75,(59.68,y),(a[0],y))
    branch=nets[f'/LED{i}_5V']
    if i!=4:
        route(branch,p.F_Cu,1.18,z,(z[0],62.7),(x+2.54,62.7),(x,62.7))
    else:
        route(branch,p.F_Cu,1.18,z,(54.2,z[1]),(x+2.54,62.7),(x,62.7))
    din=nets[f'/DIN_{i}'];prev=10.5+12*(i-1);corr=x-2.55
    route(din,p.F_Cu,.30,(prev,55),(prev,55.35),(corr,57.8),(corr,67.78),(x,67.78))
    route(ground,p.B_Cu,1.25,(x,65.24),(x+2.54,65.24),(x+5.1,65.24),(x+5.1,71.5))
    for off in (0,1):
        xx=x+5.1+off
        via(ground,xx,71.5)
        if off:route(ground,p.B_Cu,1.15,(x+5.1,71.5),(xx,71.5))
    label(f'LED {i}',x+1.3,72.25)
    label(f'F{i}',z[0]+2.55,58.55) if i!=4 else label('F4',61.5,62.8)
    for yy,l,r in ((62.7,'+5V','+5V'),(65.24,'GND','GND'),(67.78,'DIN','NC')):
        for back in (False,True):
            label(l,x-3.15,yy,back);label(r,x+5.15,yy,back)
label('LED +5V IN',67,65.4)
for xx in (79,83.2):
    label('+5V',xx,59.7)
    label('GND',xx,72.5)
    label('GND',xx,72.5,True)
label('+5V',75.75,63,True); label('+5V',86.45,63,True)
# Female sockets on the component side. View the plugged-in DevKit from
# above, USB at +X; keep pad names outside the inserted module body.
for ref, marks in DEVKIT_NAMES.items():
    f=b.FindFootprintByReference(ref)
    y0=42.43 if ref=='J1' else 19.57
    y_label=y0+(2.25 if ref=='J1' else -2.75)
    assert len(marks)==22==len(list(f.Pads()))
    for i,mark in enumerate(marks,1):
        x,y=xy(f.FindPadByNumber(str(i)).GetPosition())
        assert abs(x-(3.5+(i-1)*2.54))<.01 and abs(y-y0)<.01,(ref,i,x,y)
        label(mark,x,y_label)
label('USB >',60.5,45.18)
p.SaveBoard(str(board),b)
xml.unlink()
