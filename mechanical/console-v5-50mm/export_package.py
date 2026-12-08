"""Pack V5 first article. Run after build_fit.py exports prototype STLs."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import json
import shutil
import subprocess
import sys

SRC=Path(__file__).resolve().parent
ROOT=SRC.parents[1]
OUT, OLD, DEST=map(Path,sys.argv[1:4])
COORD=OUT/'Coordinator';GUARD=OUT/'Power-Guard'
shutil.copyfile(SRC/'ASSEMBLY.md',OUT/'START-HERE.md')
shutil.copyfile(SRC/'POWER-AND-WIRING.md',OUT/'POWER-AND-WIRING.md')
shutil.copyfile(SRC/'COORDINATOR-PAD-MAP.md',OUT/'COORDINATOR-PAD-MAP.md')
ROOTPCB=ROOT/'electronics/console-coordinator'
sys.path.insert(0,str(ROOTPCB))
from devkit_pinout import DEVKIT_HEADERS, DEVKIT_NAMES, native_name

def connect_cpl(directory,pcb,filename):
    dest=directory/filename
    subprocess.run(['kicad-cli','pcb','export','pos','--format','csv','--side','both','--smd-only','--units','mm','-o',str(dest),str(pcb)],check=True)
    return list(csv.DictReader(dest.open(newline='')))

co=connect_cpl(COORD,COORD/'console-coordinator.kicad_pcb','V5-Coordinator-All-CPL-KiCad.csv')
g=connect_cpl(GUARD,GUARD/'v5-power-guard.kicad_pcb','V5-Guard-CPL-KiCad.csv')
assert {r['Ref'] for r in co}=={'C1','C2',*[f'R{i}' for i in range(1,7)],*[f'F{i}' for i in range(1,5)]}
assert {r['Ref'] for r in g}=={'U1','R1','R2','R3','C1','C2','C3','D1','D2'}
assert all(r['Side']=='top' for r in co+g)

# Keep the original logic components and add the exact specified Littelfuse
# part (JLCPCB C13982). The JLC upload pair now covers all 12 top-side parts.
old_order=OLD/'01-Coordinator-RevC'
with (old_order/'Coordinator-RevC-BOM.csv').open(newline='') as f:
    rows=list(csv.reader(f))
rows.append(['0451003.MRL 3A Littelfuse NANO2','F1,F2,F3,F4','2410','C13982'])
assert {r for row in rows[1:] for r in row[1].split(',')}=={r['Ref'] for r in co}
with (COORD/'V5-JLC-BOM.csv').open('w',newline='') as f:
    csv.writer(f).writerows(rows)
with (old_order/'Coordinator-RevC-CPL.csv').open(newline='') as f:
    original={r['Designator']:r for r in csv.DictReader(f)}
with (COORD/'V5-JLC-CPL.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for r in co:
        name=r['Ref']
        if name in original:
            prior=original[name]
            assert float(prior['Mid X'])==float(r['PosX']) and float(prior['Mid Y'])==float(r['PosY'])
            assert float(prior['Rotation'])==float(r['Rot']) and prior['Layer']=='Top'
        w.writerow([name,r['PosX'],r['PosY'],'Top',f'{float(r["Rot"]):.4f}'])

pin_counts={'J1':22,'J2':22,'J3':7,'J5':5,'J6':3,'J30':2,'J31':2,'J32':4,
            **{f'J{i}':4 for i in range(11,15)},**{f'J{i}':6 for i in range(21,25)}}
labels={'VIO_3V3':'3.3 V logic supply','GND':'Logic ground','LED_RETURN':'LED power return',
        'LED_5V_IN':'Incoming regulated LED 5 V','HOST_5V':'DevKit regulated 5 V feed',
        'LOGIC_5V_IN':'Incoming regulated logic 5 V','FADER_SDA':'Fader I2C data',
        'FADER_SCL':'Fader I2C clock','KNOB_RX14':'Coordinator TX to knob GPIO14',
        'HAPTIC_TX':'DevKit TX ahead of series resistor','HAPTIC_RX':'Coordinator RX from knob GPIO13',
        'OLED_MOSI':'OLED SPI data','OLED_SCLK':'OLED SPI clock','OLED_CS':'OLED chip select',
        'OLED_DC':'OLED data/command','OLED_RST':'OLED reset',
        **{f'LED{i}_5V':f'Fused 5 V to blade {i}' for i in range(1,5)},
        **{f'DIN_{i}':f'Data into blade {i}' for i in range(1,5)},
        **{f'PIX{i}':f'ESP32 LED {i} data ahead of series resistor' for i in range(1,5)},
        **{f'PRESET{i}':f'Preset switch {"ABCD"[i-1]} input' for i in range(1,5)}}
contract=json.loads((COORD/'pin-map.json').read_text())
with (COORD/'Coordinator-Pads.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Reference','Pad','Net','Purpose','DevKit header','DevKit pin name'])
    for ref,pins in sorted(contract.items(),key=lambda p:(p[0][0],int(p[0][1:]))):
        for i in range(1,pin_counts.get(ref,len(pins))+1):
            n=pins.get(str(i),'NC')
            desc=labels.get(n,'Not connected on the coordinator' if n=='NC' else n)
            if n=='NC' and ref in ('J21','J22','J23','J24'):
                desc='NC on coordinator; DOUT at blade'
            device=native_name(DEVKIT_NAMES[ref][i-1]) if ref in DEVKIT_NAMES else ''
            w.writerow([ref,i,n,desc,DEVKIT_HEADERS.get(ref,''),device])

def bom(path,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['Ref','Quantity','Manufacturer','MPN or description','Install']);w.writerows(rows)

bom(COORD/'Coordinator-MPN-BOM.csv',[
 ('R1–R4',4,'Same as supplied 8-SMT BOM','330 Ω 1% 0805; LCSC C17630','SMT'),
 ('R5',1,'Same as supplied 8-SMT BOM','1 kΩ 0805; LCSC C95781','SMT'),
 ('R6',1,'Same as supplied 8-SMT BOM','4.7 kΩ 0805; LCSC C60816','SMT'),
 ('C1',1,'Same as supplied 8-SMT BOM','10 µF 16 V X7R 0805; LCSC C380347','SMT'),
 ('C2',1,'Same as supplied 8-SMT BOM','100 nF 50 V X7R 0805; LCSC C1711','SMT'),
 ('F1–F4',4,'Littelfuse','0451003.MRL; JLCPCB C13982','JLC SMT'),
 ('J21–J24',4,'ZHOURI or matching square-pin header','2×3 male straight 2.54 mm e.g. C5116479','Hand; match existing 6-pin blades and cable'),
 ('J32',1,'Molex','39-28-1043; 39-01-2040 mate with four gauge-appropriate Mini-Fit Jr contacts','Hand; use both paired contacts on each polarity'),
 ('J1/J2',2,'Generic','2.54 mm 1×22 vertical sockets','Hand'),
 ('J3',1,'JST','B7B-XH-A','Hand'),('J5',1,'JST','B5B-XH-A','Hand'),('J6',1,'JST','B3B-XH-A','Hand'),
 ('J11–J14',4,'JST','B4B-XH-A','Hand'),('J30',1,'JST','B2P-VH','Hand'),('J31',1,'Generic','1×2 2.54 mm header and removable shunt','Hand'),
])
bom(GUARD/'Guard-MPN-BOM.csv',[
 ('U1',1,'Texas Instruments','TPS26630RGER','SMT QFN; verify exposed pad solder and pin 1'),
 ('R1',1,'Vishay','CRCW08051M30FKEA','SMT 1.30 MΩ 1%'),
 ('R2',1,'Vishay','CRCW080564K9FKEA','SMT 64.9 kΩ 1%'),
 ('R3',1,'Vishay','CRCW08054K02FKEA','SMT 4.02 kΩ 1%'),
 ('C1 C3',2,'TDK','C3216X7R2A105K160AA','SMT 1 µF 100 V X7R'),
 ('C2',1,'TDK','C2012X7R1H223K085AA','SMT 22 nF 50 V X7R'),
 ('C4',1,'Panasonic','EEU-FR1H101','Hand; electrolytic positive pad 1'),
 ('D1',1,'Diodes Inc.','SMCJ33CA-13-F','SMT bidirectional SMC TVS'),
 ('D2',1,'Diodes Inc.','B260-13-F','SMT SMB Schottky; stripe at pad 1'),
 ('J1 J2',2,'Phoenix Contact','1715721','Hand; 2P 5.08 mm power terminals'),
 ('J3',1,'JST','B2B-XH-A','Hand; master switch sense'),
])
with ZipFile(DEST,'w',ZIP_DEFLATED) as z:
    for name in ('START-HERE.md','POWER-AND-WIRING.md','COORDINATOR-PAD-MAP.md','FIT-CHECKS.md','V5-Side.png','V5-Rear.png','V5-Internal.png','FaderBuddy-V5-5deg-Wedge-Fit-Review.FCStd'):
        z.write(OUT/name,name)
    for subtree in ('Coordinator','Power-Guard','Print-Prototype'):
        for f in sorted((OUT/subtree).iterdir()):
            if f.is_file() and not f.name.startswith('V5-Eight-SMT-'):
                z.write(f,f.relative_to(OUT))
    for subtree in ('02-MF100T-PROTO-A','04-Acrylic'):
        for f in sorted((OLD/subtree).rglob('*')):
            if f.is_file():z.write(f,f.relative_to(OLD))
    for n in ('Baffle','Cradle','FrameLeft','FrameRight','Knob','KnobCover','LEDLensSeat1','OLEDBacker','OLEDLensSeat'):
        z.write(OLD/'05-Print-and-hand-assemble'/(n+'.stl'),'Retained-Face-Parts/'+n+'.stl')
    for f in (SRC/'build_fit.py',SRC/'export_package.py',ROOTPCB/'build_v5_pcb.py',ROOTPCB/'build_v5_guard.py',ROOTPCB/'build_schematic.py',ROOTPCB/'devkit_pinout.py'):
        z.write(f,'Source/'+f.name)
with ZipFile(DEST) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(set(z.namelist()))
print(DEST.resolve())
