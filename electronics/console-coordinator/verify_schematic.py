"""Check ERC and pin connectivity, using KiCad 10's exported netlist."""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
expected = json.loads((root/'pin-map.json').read_text())
with TemporaryDirectory() as temp:
    xml = Path(temp)/'nets.xml'
    erc = Path(temp)/'erc.json'
    schematic = root/'console-coordinator.kicad_sch'
    subprocess.run(['kicad-cli', 'sch', 'erc', '--exit-code-violations',
                    '--format', 'json', '-o', str(erc), str(schematic)], check=True)
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml',
                    '-o', str(xml), str(schematic)], check=True)
    actual = defaultdict(dict)
    for net in ET.parse(xml).findall('./nets/net'):
        name = net.get('name')
        if name.startswith('unconnected-'):
            continue
        for node in net.findall('node'):
            actual[node.get('ref')][node.get('pin')] = name.lstrip('/')
    if actual != expected:
        mismatches = [ref for ref in sorted(actual.keys() | expected.keys())
                      if actual.get(ref) != expected.get(ref)]
        raise SystemExit(f'Netlist differs from pin contract at {mismatches}')
    print(f'ERC clean; {sum(map(len, actual.values()))} connected pins match the contract.')
