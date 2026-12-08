"""Combine V4 CAD with only the still-applicable V3 fabrication artifacts."""
import argparse
import csv
from io import StringIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

p = argparse.ArgumentParser(description=__doc__)
for name in ('previous_order_tree', 'v4_output', 'reports', 'output_zip'):
    p.add_argument(name, type=Path)
a = p.parse_args()
src = Path(__file__).resolve().parent
old = a.previous_order_tree
hand = old / '05-Print-and-hand-assemble'

with a.output_zip.open('wb') as f, ZipFile(f, 'w', compression=ZIP_DEFLATED) as z:
    z.write(src / 'README.md', 'START-HERE.md')
    for item in sorted((a.v4_output / 'Coordinator').iterdir()):
        if item.is_file() and item.name != 'DRC.json':
            z.write(item, '01-Coordinator-RevC/' + item.name)
    for path in ('02-MF100T-PROTO-A', '04-Acrylic'):
        for item in sorted((old / path).rglob('*')):
            if item.is_file() and item.name != 'DRC.json':
                z.write(item, item.relative_to(old))
    for name in ('FaderBuddy-Console-V4-One-USB-C.FCStd', 'Console-V4-Exterior.png',
                 'Console-V4-Power-Bay.png', 'Console-V4-Rear.png'):
        z.write(a.v4_output / name, '05-Mechanical/' + name)
    for item in sorted(a.v4_output.glob('*.stl')):
        z.write(item, '05-Mechanical/Print/' + item.name)
    for name in ('Baffle', 'Cradle', 'FrameLeft', 'FrameRight', 'Knob', 'KnobCover',
                 'LEDLensSeat1', 'OLEDBacker', 'OLEDLensSeat', 'SeamBridge'):
        z.write(hand / (name + '.stl'), '05-Mechanical/Print/' + name + '.stl')
    z.write(hand / 'Coordinator-all-hardware-and-passives.csv',
            '06-Assembly/Coordinator-all-hardware-and-passives.csv')
    with (hand / 'Hand-BOM.csv').open(newline='') as f:
        rows = list(csv.reader(f))
    keep = []
    for row in rows:
        if row[1] == 'External DC supply':
            break
        if row[1] == 'SmartKnob module':
            row[-1] = 'See V4 wiring: switched 5 V VUSB and switched UART'
        if row[1] == 'Structural inserts':
            row[0] = '100'
            row[-1] = 'Includes added V4 case and module mount inserts'
        if row[1] == 'Case screws':
            row[-1] = 'Eight upper-case screws only; plinth screws in V4 power BOM'
        if row[1] == 'Blade cables':
            row[0] = '4 existing'
            row[2] = 'Straight-through 2x3 2.54 mm six-wire (pin 1 to pin 1)'
            row[-1] = 'LED jack board to blade; no harness splice at blade; check current and pin orientation'
        keep.append(row)
    keep.extend([
        ['1', 'LED jack PCB', '78 x 22 mm two-layer 1.6 mm FR-4 2 oz copper', 'Fabricate separately from 03-LED-Jacks Gerbers; hand-solder'],
        ['4', 'LED jack male headers', '2x3 2.54 mm male square-pin e.g. C5116479', 'Match actual existing cable mating connector'],
        ['4', 'LED jack feed headers', 'JST VH B3P-VH with VHR-3N housings and crimps', 'Separate fused 5 V/return and data per channel'],
    ])
    out = StringIO(newline='')
    csv.writer(out).writerows(keep)
    z.writestr('06-Assembly/Hand-BOM.csv', out.getvalue())
    for name in ('Power-BOM.csv','wiring.csv'):
        z.write(src / name, '06-Assembly/' + name)
    for name in ('LED-Jacks-Gerbers.zip','console-led-jacks.kicad_pcb','led-jacks-drc.txt'):
        z.write(a.v4_output / 'LED-Jacks' / name, '03-LED-Jacks/' + name)
    jacks = src.parents[1] / 'electronics' / 'console-coordinator'
    for name in ('LED-JACKS.md','build_led_jacks.py'):
        z.write(jacks / name, '03-LED-Jacks/' + name)
    panel = a.v4_output / 'Panel-Inlet'
    for name in ('FaderBuddy-Console-V4-Panel-USB-C.FCStd', 'Panel-Inlet-Power-Bay.png',
                 'Panel-Inlet-Front.png','Panel-Inlet-Rear.png',
                 'UpperTrayLeft.stl', 'UpperTrayRight.stl', 'LowerTrayLeft.stl',
                 'LowerTrayRight.stl'):
        z.write(panel / name, '09-Panel-Inlet-Prototype/' + name)
    for name in ('build_power_bay.py','package_prototype.py'):
        z.write(src / name, '07-CAD-source/' + name)
    for name in ('v4-coordinator-drc.txt','v4-coordinator-erc.txt','v4-mf100t-drc.txt','v4-mf100t-erc.txt'):
        z.write(a.reports / name, '08-Checks/' + name)

with ZipFile(a.output_zip) as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == len(set(archive.namelist()))
    assert all('distributor' not in name.lower() for name in archive.namelist())
print(a.output_zip.resolve())
