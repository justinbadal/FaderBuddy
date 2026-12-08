"""Console PCBA export for the routed coordinator and archived R2 blade.

Requires KiCad 10 with pcbnew Python. The MF100T package uses export_jlcpcb.py
instead because it has a normal KiCad schematic BOM. No generated files are
written into the source directories.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
import re
import shutil
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew as pcb

REPO = Path(__file__).resolve().parents[2]
COORD = REPO/'electronics/console-coordinator/console-coordinator.kicad_pcb'
BLADE = REPO/'reference/led-bar/electronics/original-r2/RGBW30_R2_Blade.kicad_pcb'
COORD_BOM = [(['C1'],'10uF 16V X7R','0805','C380347'),
             (['C2'],'100nF 50V X7R','0805','C1711'),
             ([f'R{i}' for i in range(1,5)],'330R 1%','0805','C17630'),
             (['R5'],'1k 1%','0805','C95781'), (['R6'],'4.7k 1%','0805','C60816')]
BLADE_BOM = [([f'D{i}' for i in range(1,31)],'SK6812MINIRGBW-NW-P6','PLCC-6 3.7x3.5mm','C7423107'),
             ([f'C{i}' for i in range(1,32)],'100nF 16V X7R','0402','C1525'),
             (['C32','C33'],'10uF 10V X5R','0603','C19702'),
             (['R1','R2'],'499R 1%','0402','C140145'), (['R3'],'100k 1%','0402','C25741'),
             (['U1'],'SN74AHCT1G125DBVR','SOT-23-5','C7484')]


def run(*cmd):
    subprocess.run(['kicad-cli', *map(str,cmd)],check=True)


def export(pcb_path, out, work, design, spec, expected):
    out.mkdir(parents=True,exist_ok=True)
    work.mkdir(parents=True,exist_ok=True)
    b=pcb.LoadBoard(str(pcb_path))
    pcb_file=out/'DRC.json'
    args=['--schematic-parity'] if design=='Coordinator-RevC' else []
    run('pcb','drc',*args,'--format','json','-o',pcb_file,pcb_path)
    report=json.loads(pcb_file.read_text())
    violations=[v for group in ('violations','unconnected_items','schematic_parity') for v in report.get(group,[])]
    unexpected=[v for v in violations if not (design=='RGBW30-R2-Blade' and v['type']=='lib_footprint_issues' and v['severity']=='warning')]
    if unexpected:
        raise SystemExit(f'{design}: unexpected DRC results: {Counter(v["type"] for v in unexpected)}')
    lo=work/'gerbers'
    lo.mkdir(exist_ok=True)
    layers=['F.Cu',*(['In1.Cu','In2.Cu'] if b.GetCopperLayerCount()==4 else []),
            'B.Cu','F.Mask','B.Mask','F.Silkscreen','B.Silkscreen','F.Paste','B.Paste','Edge.Cuts']
    run('pcb','export','gerbers','--no-x2','--subtract-soldermask','-l',','.join(layers),'-o',str(lo)+'/',pcb_path)
    run('pcb','export','drill','--excellon-units','mm','--excellon-separate-th','-o',str(lo)+'/',pcb_path)
    with ZipFile(out/f'{design}-Gerbers.zip','w',ZIP_DEFLATED) as z:
        for g in sorted(lo.iterdir()): z.write(g,g.name)
        assert z.testzip() is None
    pos=work/'kicad-pos.csv'
    run('pcb','export','pos','--format','csv','--units','mm','--side','both','--smd-only','--exclude-fp-th',
        '--exclude-dnp','-o',pos,pcb_path)
    with pos.open(newline='') as stream: points=list(csv.DictReader(stream))
    parts={ref:(val,pack,order) for refs,val,pack,order in spec for ref in refs}
    assert len(parts)==sum(len(refs) for refs,_,_,_ in spec)
    assert len(points)==len(parts) and {r['Ref'] for r in points}==set(parts), (design,points)
    assert Counter(r['Side'] for r in points)==expected, design
    assert all(re.fullmatch(r'C[0-9]+',x[2]) for x in parts.values())
    with (out/f'{design}-BOM.csv').open('w',newline='') as stream:
        w=csv.writer(stream); w.writerow(['Comment','Designator','Footprint','LCSC Part #'])
        w.writerows((val,','.join(refs),pack,code) for refs,val,pack,code in spec)
    footprints={f.GetReference():f for f in b.GetFootprints()}
    with (out/f'{design}-CPL.csv').open('w',newline='') as stream:
        w=csv.writer(stream); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
        for r in points:
            top=r['Side']=='top'
            f=footprints[r['Ref']]
            pt=f.GetPosition()
            assert abs(float(r['PosX'])-pcb.ToMM(pt.x))<1e-5 and abs(float(r['PosY'])+pcb.ToMM(pt.y))<1e-5
            a=f.GetOrientationDegrees()
            # Match KiKit's JLCPCB exporter: the bottom rotation is viewed
            # on the mounting side, while X/Y remain in board coordinates.
            angle=(a if top else 180-a)%360
            w.writerow([r['Ref'],r['PosX'],r['PosY'],'Top' if top else 'Bottom',f'{angle:.4f}'])
    run('pcb','export','pdf','--layers','F.Fab,F.Silkscreen,Edge.Cuts','-o',out/'Top-assembly-reference.pdf',pcb_path)
    if design=='Coordinator-RevC':
        run('pcb','export','pdf','--layers','B.Silkscreen,Edge.Cuts','--mirror',
            '-o',out/'Coordinator-Solder-Side.pdf',pcb_path)
    if expected.get('bottom'):
        run('pcb','export','pdf','--layers','B.Fab,B.Silkscreen,Edge.Cuts','-o',out/'Bottom-assembly-reference.pdf',pcb_path)
        polarized={f'D{i}' for i in range(1,31)} | {'U1'}
        with (out/'Polarity-pin1-reference-not-for-upload.csv').open('w',newline='') as stream:
            w=csv.writer(stream); w.writerow(['Ref','Side','Pin','Net','Pin X (mm)','Pin Y (mm)'])
            for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
                if f.GetReference() not in polarized: continue
                pads=[p for p in f.Pads() if p.GetNumber()=='1']
                assert len(pads)==1
                p=pads[0]; v=p.GetPosition()
                w.writerow([f.GetReference(),'Bottom' if f.IsFlipped() else 'Top',1,p.GetNetname(),pcb.ToMM(v.x),-pcb.ToMM(v.y)])
    print(f'{design}: {len(parts)} placements; {dict(expected)}; {len(violations)} allowed warnings')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--coordinator-only',action='store_true')
    args=parser.parse_args()
    export(COORD,args.output/'01-Coordinator-RevC',args.scratch/'coordinator',
           'Coordinator-RevC',COORD_BOM,{'top':8})
    if args.coordinator_only:
        raise SystemExit(0)
    stage=args.scratch/'r2-source-copy'; stage.mkdir(parents=True,exist_ok=True)
    copy=stage/BLADE.name
    shutil.copyfile(BLADE,copy)
    # The archive preserves the embedded footprints and filled copper, but
    # not its KiCad project rules. Apply a local manufacturability screen
    # matching this fabrication job, not the defaults of an empty project.
    pro=json.loads((REPO/'electronics/fader_buddy_100mm.kicad_pro').read_text())
    pro['meta']['filename']=copy.with_suffix('.kicad_pro').name
    settings=pro['board']['design_settings']
    settings['drc_exclusions']=[]
    settings['rules'].update(min_clearance=.15,min_track_width=.15,min_via_diameter=.45,
                             min_through_hole_diameter=.20,min_copper_edge_clearance=.20,min_annular_width=.125)
    for cls in pro['net_settings']['classes']: cls['clearance']=.15
    copy.with_suffix('.kicad_pro').write_text(json.dumps(pro,indent=2)+'\n')
    export(copy,args.output/'03-RGBW30-R2-Blade',args.scratch/'blade',
           'RGBW30-R2-Blade',BLADE_BOM,{'top':30,'bottom':37})
