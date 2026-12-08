"""65 x 36 mm fixed-polarity Pier42 output guard for the 5° console.
TPS26630 application with VIN=IN_SYS (no external blocking MOSFET).
The sink connector and power loom are keyed; no reverse/backfeed guarantee.
Run with KiCad 10 pcbnew. Refill zones before checking or exporting.
"""
from pathlib import Path
import json
import sys
import uuid
import pcbnew as p

OUT=Path(sys.argv[1]); OUT.mkdir(parents=True,exist_ok=True)
NAME='v5-power-guard'; FP=Path('/usr/share/kicad/footprints')

def uid(t):return str(uuid.uuid5(uuid.NAMESPACE_URL,'faderbuddy/v5/guard/'+t))
q=json.dumps; root=uid('sheet')
board=p.BOARD()

def pt(x,y):return p.VECTOR2I(p.FromMM(100+x),p.FromMM(100+y))

def fileat(s):return OUT/(NAME+s)

TF='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'
R='Resistor_SMD:R_0805_2012Metric'
C='Capacitor_SMD:C_1206_3216Metric'
U='Package_DFN_QFN:Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm_ThermalVias'
# pin names and PCB net contract. 5 and 1/2 must remain tied for no ext MOSFET.
raw='P28_RAW';out='P28_SW';g='GND';uv='UV_SENSE';dv='RAMP';ilim='ILIM';en='SHDN'
# ref, value, footprint, mounting x/y/rot, schematic x/y, pins
components=[
 ('U1','TPS26630RGER',U,(32,15,0),(119.38,38.1),[raw,raw,None,None,raw,uv,g,g,dv,ilim,None,en,None,None,g,None,out,out,*([None]*6),g]),
 ('J1','PIER42 INPUT',TF,(10.3,24.5,0),(44.45,38.1),[raw,g]),
 ('J2','28V PROTECTED',TF,(51,24.5,0),(176.53,38.1),[out,g]),
 ('J3','MASTER NC / COM','Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical',(38,27,0),(176.53,73.66),[en,g]),
 ('R1','1.30M 1%',R,(24.4,17.9,0),(52.07,68.58),[raw,uv]),
 ('R2','64.9k 1%',R,(24.4,21.2,180),(52.07,83.82),[uv,g]),
 ('R3','4.02k 1%',R,(34,22.9,270),(176.53,88.9),[ilim,g]),
 ('C1','1uF 100V',C,(23,10.5,0),(52.07,99.06),[raw,g]),
 ('C2','22nF 50V',R.replace('Resistor','Capacitor').replace(':R_',':C_'),(30.1,22.8,270),(176.53,104.14),[dv,g]),
 ('C3','1uF 100V',C,(39,10.5,0),(176.53,119.38),[out,g]),
 ('C4','100uF 50V 12mm max','Capacitor_THT:CP_Radial_D8.0mm_P3.50mm',(51.5,10.4,0),(176.53,134.62),[out,g]),
 ('D1','SMCJ33CA','Diode_SMD:D_SMC',(15,9.6,0),(52.07,114.30),[raw,g]),
 ('D2','B260-13-F','Diode_SMD:D_SMB',(42.0,21.4,0),(176.53,149.86),[out,g]),
]

# Self-contained library; testable labels, no wires hidden in the symbols.
fx='(effects (font (size 1 1)))'
def prop(k,v,x,y,hide=False):
    ef='(effects (font (size 1 1))'+(' (hide yes)' if hide else '')+')'
    return f'(property {q(k)} {q(v)} (at {x} {y} 0) {ef})'

def lib(ref,value,num):
    name='Part_'+ref
    pins=[]
    bottom=-2.54*(num-1)-1.27
    for i in range(1,num+1):
        pinname=({'1':'IN','2':'IN','3':'B_GATE','4':'DRV','5':'IN_SYS','6':'UVLO','7':'OVP','8':'GND','9':'dVdT','10':'ILIM','11':'MODE','12':'SHDN','13':'IMON','14':'FLT','15':'PGTH','16':'PGOOD','17':'OUT','18':'OUT','25':'EP'}.get(str(i),'NC') if ref=='U1' else '~')
        pins.append(f'(pin passive line (at -7.62 {-2.54*(i-1):.2f} 0) (length 2.54) (name {q(pinname)} {fx}) (number "{i}" {fx}))')
    return f'''(symbol "Guard:{name}" (in_bom yes) (on_board yes)
{prop('Reference',ref[0],0,4)} {prop('Value',value,0,2)}
(symbol "{name}_0_1" (rectangle (start -5.08 1.27) (end 7.62 {bottom:.2f})
(stroke (width .254) (type default)) (fill (type background))))
(symbol "{name}_1_1" {' '.join(pins)}))'''

symbols=[]; body=[]
for ref,value,fid,_,(x,y),ns in components:
    symbols.append(lib(ref,value,len(ns)))
    n='Part_'+ref
    fields=prop('Reference',ref,x,y-5.08)+prop('Value',value,x,y-2.54)+prop('Footprint',fid,x,y,True)
    body.append(f'''(symbol (lib_id "Guard:{n}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no)
(uuid {uid(ref)}) {fields}
{''.join(f'(pin "{i}" (uuid {uid(ref+str(i))}))' for i in range(1,len(ns)+1))}
(instances (project "{NAME}" (path "/{root}" (reference "{ref}") (unit 1)))))''')
    for i,net in enumerate(ns,1):
        xx=round(x-7.62,2);yy=round(y+2.54*(i-1),2);left=round(xx-7.62,2)
        if net is None:body.append(f'(no_connect (at {xx} {yy}) (uuid {uid(ref+str(i)+"nc")}))');continue
        body.append(f'(wire (pts (xy {left} {yy}) (xy {xx} {yy})) (stroke (width 0) (type default)) (uuid {uid(ref+str(i)+"w")}))')
        body.append(f'(label {q(net)} (at {left} {yy} 0) (effects (font (size 1 1)) (justify right bottom)) (uuid {uid(ref+str(i)+"l")}))')
fileat('.kicad_sch').write_text(f'''(kicad_sch (version 20250114) (generator "eeschema") (uuid {root}) (paper "A4")
(title_block (title "Pier42 28 V output protection")) (lib_symbols {' '.join(symbols)})
{' '.join(body)} (sheet_instances (path "/" (page "1"))))\n''')
(OUT/'Guard.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")\n'+'\n'.join(s.replace('(symbol "Guard:','(symbol "',1) for s in symbols)+'\n)\n')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Guard") (type "KiCad") (uri "${KIPRJMOD}/Guard.kicad_sym") (options "") (descr "V5 guard")))\n')

base_project=Path(__file__).resolve().parent/'console-coordinator.kicad_pro'
project=json.loads(base_project.read_text())
project['meta']['filename']=NAME+'.kicad_pro'
s=project['board']['design_settings'];s['drc_exclusions']=[]
s['rules'].update(min_clearance=.20,min_track_width=.22,min_through_hole_diameter=.2,
                  min_via_diameter=.55,min_annular_width=.12,min_via_annular_width=.14)
for c in project['net_settings']['classes']:c['clearance']=.20
fileat('.kicad_pro').write_text(json.dumps(project,indent=2)+'\n')

# Board from exported netlist to preserve schematic's exact no-connect names.
import subprocess
import xml.etree.ElementTree as ET
xml=OUT/'nets.xml'
subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(xml),str(fileat('.kicad_sch'))],check=True)
nets={};nodes={}
for k in ET.parse(xml).findall('./nets/net'):
    s=k.attrib['name']; net=p.NETINFO_ITEM(board,s);board.Add(net);nets[s.lstrip('/')]=net
    for node in k.findall('node'):nodes[(node.get('ref'),node.get('pin'))]=net
xml.unlink()
for ref,value,fid,(x,y,ang),_,ns in components:
    libname,fp=fid.split(':');f=p.FootprintLoad(str(FP/(libname+'.pretty')),fp);assert f,fid
    f.SetFPID(p.LIB_ID(libname,fp));f.SetReference(ref);f.SetValue(value);f.SetPosition(pt(x,y));f.SetOrientationDegrees(ang)
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    path=p.KIID_PATH();path.push_back(p.KIID(uid(ref)));f.SetPath(path);f.SetSheetname(NAME);f.SetSheetfile(NAME+'.kicad_sch')
    board.Add(f)
    for a in f.Pads():
        if a.GetNumber():a.SetNet(nodes[(ref,a.GetNumber())])
edge=p.PCB_SHAPE(board);edge.SetShape(p.SHAPE_T_RECT);edge.SetStart(pt(0,0));edge.SetEnd(pt(65,36));edge.SetLayer(p.Edge_Cuts);edge.SetWidth(p.FromMM(.05));board.Add(edge)
for i,(x,y) in enumerate(((3.4,3.4),(61.6,3.4),(3.4,32.6),(61.6,32.6)),1):
    f=p.FootprintLoad(str(FP/'MountingHole.pretty'),'MountingHole_3.2mm_M3')
    f.SetFPID(p.LIB_ID('MountingHole','MountingHole_3.2mm_M3'))
    f.SetReference(f'H{i}');f.SetPosition(pt(x,y));f.Reference().SetVisible(False);f.Value().SetVisible(False);f.SetAttributes(f.GetAttributes()|p.FP_BOARD_ONLY);board.Add(f)

def pad(ref,num=1):
    z=board.FindFootprintByReference(ref).FindPadByNumber(str(num)).GetPosition()
    return round(p.ToMM(z.x)-100,5),round(p.ToMM(z.y)-100,5)

def tr(n,w,*pts,layer=p.F_Cu):
    for a,b in zip(pts,pts[1:]):
        if a==b:continue
        t=p.PCB_TRACK(board);t.SetStart(pt(*a));t.SetEnd(pt(*b));t.SetWidth(p.FromMM(w));t.SetLayer(layer);t.SetNet(nets[n]);board.Add(t)

def via(n,x,y):
    v=p.PCB_VIA(board);v.SetPosition(pt(x,y));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetWidth(p.FromMM(.7));v.SetDrill(p.FromMM(.3));v.SetNet(nets[n]);board.Add(v)

tr(raw,2.4,pad('J1'),(8,21),(13,16),(22,16),(25,14),(28,14))
for i in (1,2):
    x,y=pad('U1',i);tr(raw,.28,(x,y),(28,y))
tr(raw,1.4,(28,13.75),(28,15.75));tr(raw,.32,pad('U1',5),(28,15.75))
tr(raw,.7,pad('C1'),(18.5,16));tr(raw,.85,pad('R1'),(22.7,16));tr(raw,1.4,pad('D1'),(11.5,10.8),(11.5,17.5))
tr(uv,.23,pad('U1',6),(29,16.25),(27.6,17.9),pad('R1',2))
tr(uv,.28,pad('R1',2),(26.65,18.65),(26.65,20.6),pad('R2',1))
for i in (17,18):
    x,y=pad('U1',i);tr(out,.28,(x,y),(36,y))
tr(out,1.0,(36,13.75),(36,14.25),(37.25,13.65));tr(out,2.4,(37.25,13.65),(47.5,13.65),(51,17.15),pad('J2'))
tr(out,.8,pad('C3'),(37.525,13.65));tr(out,1.25,pad('D2'),(39,19.6),(37.25,17.85),(37.25,13.65))
tr(out,1.3,pad('C4'),(49.6,12.8),(49.6,15.75))
tr(dv,.23,pad('U1',9),(31.75,20),(30.1,21.55),pad('C2'))
tr(ilim,.23,pad('U1',10),(32.25,20.3),(34,21.5),pad('R3'))
tr(en,.23,pad('U1',12),(33.25,19.2),(37.1,23.0),(37.1,26.1),pad('J3'))
for i in (7,8):
    x,y=pad('U1',i);tr(g,.23,(x,y),(x,18.55))
tr(g,.26,(30.75,18.55),(31.25,18.55));via(g,30.75,18.55)
x,y=pad('U1',15);tr(g,.24,(x,y),(34.85,y),(35.45,15.85));via(g,35.45,15.85)
for n,k in (('R1',0),('R2',2),('R3',2),('C1',2),('C2',2),('C3',2),('D1',2),('D2',2)):
    if not k:continue
    x,y=pad(n,k);via(g,x+.32,y+.18)
for layer in (p.F_Cu,p.B_Cu):
    z=p.ZONE(board);z.SetLayer(layer);z.SetNet(nets[g]);z.SetLocalClearance(p.FromMM(.2))
    z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetMinThickness(p.FromMM(.18));z.SetThermalReliefGap(p.FromMM(.25));z.SetThermalReliefSpokeWidth(p.FromMM(.28))
    poly=z.Outline();poly.NewOutline()
    for a,b in ((.45,.45),(64.55,.45),(64.55,35.55),(.45,35.55)):poly.Append(int(pt(a,b).x),int(pt(a,b).y))
    board.Add(z)
for label,x,y in [('PIER42',12.84,34),('28V OUT',53.5,34),('+',10.3,31.25),('G',15.38,31.25),('+',51,31.25),('G',56.08,31.25),('EN',38,32),('G',40.5,32),('V5 INPUT GUARD',32,5)]:
    t=p.PCB_TEXT(board);t.SetText(label);t.SetLayer(p.F_SilkS);t.SetPosition(pt(x,y));t.SetTextSize(p.VECTOR2I(p.FromMM(.85),p.FromMM(.85)));t.SetTextThickness(p.FromMM(.14));board.Add(t)
p.SaveBoard(str(fileat('.kicad_pcb')),board)
