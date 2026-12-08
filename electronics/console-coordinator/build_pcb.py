"""Generate the coordinator placement and Specctra routing input from KiCad XML.

Use KiCad 10 system Python (pcbnew). The routed .kicad_pcb is authoritative;
rerunning this script writes a separate placement board, never overwrites it.
"""
import argparse
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
import pcbnew as p

ROOT = Path(__file__).resolve().parent
PLACEMENT = {
    'J1': (3.5, 42.43, 90, 'S3 J1'), 'J2': (3.5, 19.57, 90, 'S3 J3'),
    'J3': (65, 14.5, 0, 'OLED'), 'J5': (57, 55, 0, 'PRESETS'),
    'J6': (74, 55, 0, 'SMARTKNOB'),
    'J11': (8, 6.5, 0, 'FADER 1'), 'J12': (28, 6.5, 0, 'FADER 2'),
    'J13': (48, 6.5, 0, 'FADER 3'), 'J14': (68, 6.5, 0, 'FADER 4'),
    'J21': (8, 55, 0, 'LED 1'), 'J22': (20, 55, 0, 'LED 2'),
    'J23': (32, 55, 0, 'LED 3'), 'J24': (44, 55, 0, 'LED 4'),
    'J30': (78.5, 46.5, 0, '5V LOGIC'), 'J31': (66.5, 47.2, 0, 'USB ISOLATE'),
    'R1': (16.5, 47.5, 90, 'R1'), 'R2': (20, 47.5, 90, 'R2'),
    'R3': (23.5, 47.5, 90, 'R3'), 'R4': (27, 47.5, 90, 'R4'),
    'R5': (74, 39.5, 0, 'R5'), 'R6': (84, 39.5, 0, 'R6'),
    'C1': (61, 47.5, 0, 'C1'), 'C2': (10, 46, 0, 'C2'),
}
MOUNTINGS = [(16,30),(86,10),(4,48),(86,58)]
WIDTH, DEPTH = 90, 62
# Mirrored rear silk is a read-from-the-solder-side annotation. On the
# two DevKit socket rows, NC means deliberately not wired on this carrier.
PAD_MARKS={
    'J1': '3V3 NC NC SDA SCL L1 L2 L3 L4 A B C NC NC D CS MOSI CLK DC RST 5V GND',
    'J2': 'GND NC NC NC NC NC RX TX NC NC NC NC NC NC NC NC NC NC NC NC GND GND',
    'J3': '3V3 GND MOSI CLK CS DC RST', 'J5': 'A B C D GND', 'J6': 'GND TX RX',
    'J30': '+5V GND', 'J31': '5VIN OUT',
    **{f'J{i}':'GND 3V3 SDA SCL' for i in range(11,15)},
    **{f'J{i}':'GND DATA' for i in range(21,25)},
}


def pt(x, y):
    return p.VECTOR2I(p.FromMM(x),p.FromMM(y))


def footprint(libroot, id):
    lib, item = id.split(':')
    fp = p.FootprintLoad(str(libroot/(lib+'.pretty')),item)
    if fp is None:
        raise ValueError(id)
    fp.SetFPID(p.LIB_ID(lib,item))
    return fp


def text(board, value, x, y, size=0.85, back=False, angle=0):
    t = p.PCB_TEXT(board)
    t.SetText(value)
    t.SetTextSize(pt(size,size))
    t.SetTextThickness(p.FromMM(0.14))
    t.SetPosition(pt(x,y))
    t.SetLayer(p.B_SilkS if back else p.F_SilkS)
    t.SetMirrored(back)
    if angle:
        t.SetTextAngle(p.EDA_ANGLE(angle,p.DEGREES_T))
    board.Add(t)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out',type=Path)
    ap.add_argument('--footprints',type=Path,default=Path('/usr/share/kicad/footprints'))
    args = ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    xml = args.out/'board.xml'
    subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(xml),str(ROOT/'console-coordinator.kicad_sch')],check=True)
    doc = ET.parse(xml)
    board = p.BOARD()
    settings = board.GetDesignSettings()
    settings.m_MinClearance=p.FromMM(.23)
    settings.m_TrackMinWidth=p.FromMM(.25)
    settings.m_CopperEdgeClearance=p.FromMM(.45)
    settings.m_ViasMinSize=p.FromMM(.60)
    settings.m_ViasMinAnnularWidth=p.FromMM(.14)
    edge = p.PCB_SHAPE(board)
    edge.SetShape(p.SHAPE_T_RECT)
    edge.SetStart(pt(0,0)); edge.SetEnd(pt(WIDTH,DEPTH))
    edge.SetWidth(p.FromMM(.05)); edge.SetLayer(p.Edge_Cuts)
    board.Add(edge)
    nets={}
    for item in doc.findall('./nets/net'):
        n=p.NETINFO_ITEM(board,item.attrib['name'])
        board.Add(n)
        for node in item.findall('node'):
            nets[(node.attrib['ref'],node.attrib['pin'])]=n
    refs=set()
    for item in doc.findall('./components/comp'):
        ref=item.attrib['ref']
        refs.add(ref)
        x,y,rot,label=PLACEMENT[ref]
        f=footprint(args.footprints,item.findtext('footprint'))
        f.SetReference(ref)
        f.SetValue(item.findtext('value'))
        f.Value().SetVisible(False)
        f.Reference().SetVisible(False)
        f.SetOrientationDegrees(rot)
        f.SetPosition(pt(x,y))
        path=p.KIID_PATH()
        path.push_back(p.KIID(item.findtext('tstamps')))
        f.SetPath(path)
        f.SetSheetname('console-coordinator')
        f.SetSheetfile('console-coordinator.kicad_sch')
        board.Add(f)
        for pad in f.Pads():
            pad.SetNet(nets[(ref,pad.GetNumber())])
        if ref in ('J1','J2'):
            pads={pad.GetNumber():pad.GetPosition() for pad in f.Pads()}
            assert pads['22']==pt(x+53.34,y), (ref,pads['22'])
        if ref in PAD_MARKS:
            marks=PAD_MARKS[ref].split()
            assert len(marks)==len(f.Pads()),ref
            # Label columns are 90° to the connector row. Keep the long
            # DevKit rows legible without sacrificing the 2.54 mm pitch.
            toward_negative_y = {'J1','J6','J21','J22','J23','J24','J30'}
            direction=-1 if ref in toward_negative_y else 1
            for pad in f.Pads():
                pos=pad.GetPosition()
                label=marks[int(pad.GetNumber())-1]
                if ref=='J31':
                    text(board,label,p.ToMM(pos.x)+3.65,p.ToMM(pos.y),.81,back=True)
                else:
                    text(board,label,p.ToMM(pos.x),p.ToMM(pos.y)+direction*3.55,.81,back=True,angle=90)
    assert refs == set(PLACEMENT)
    for i,(x,y) in enumerate(MOUNTINGS,1):
        f=footprint(args.footprints,'MountingHole:MountingHole_3.2mm_M3')
        f.SetReference(f'H{i}')
        f.Reference().SetVisible(False); f.Value().SetVisible(False)
        f.SetAttributes(f.GetAttributes() | p.FP_BOARD_ONLY)
        f.SetPosition(pt(x,y)); board.Add(f)
    for i in range(4):
        text(board,f'FADER {i+1} IO',11.75+i*20,2.1)
        text(board,f'LED {i+1} SIG',9.25+i*12,59.2)
        text(board,f'FADER {i+1} IO',11.75+i*20,2.1,back=True)
        text(board,f'LED {i+1} SIG',9.25+i*12,59.2,back=True)
        text(board,'G',8+i*12,50.9)
        text(board,'D',10.5+i*12,50.9)
    text(board,'OLED',72.5,18.8)
    text(board,'PRESETS',62,59.2)
    text(board,'KNOB UART',76.5,59.2)
    text(board,'5V LOGIC ONLY',79,41.4)
    text(board,'USB: OPEN J31',47,48.0)
    text(board,'FM_MD - LED_Fader v1.0 / tsn_inc',40,30,1.25)
    text(board,'OLED',60.8,14.5,.81,back=True)
    text(board,'PRESETS',60.75,50.2,.81,back=True)
    text(board,'KNOB UART',76.5,59.2,.81,back=True)
    text(board,'5V LOGIC ONLY',79.7,38.3,.85,back=True)
    board.BuildConnectivity()
    assert p.SaveBoard(str(args.out/'placement.kicad_pcb'),board)
    dsn = args.out/'coordinator.dsn'
    assert p.ExportSpecctraDSN(board,str(dsn))
    # KiCad's standalone BOARD export uses default class values here.
    rules = dsn.read_text().replace('(width 200)', '(width 300)').replace('(clearance 200)', '(clearance 254)')
    dsn.write_text(rules)


if __name__ == '__main__':
    main()
