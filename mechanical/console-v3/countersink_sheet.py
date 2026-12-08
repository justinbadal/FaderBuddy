"""Make a top-face countersink reference sheet; never modify the laser files."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

source = Path(sys.argv[1])
root = ET.parse(source).getroot()
w, h = (float(root.attrib[k].removesuffix('mm')) for k in ('width','height'))
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+20:g}mm" height="{h+91:g}mm" viewBox="0 0 {w+20:g} {h+91:g}">',
    '<rect width="100%" height="100%" fill="white"/>',
    '<g font-family="sans-serif" fill="#172432">',
    '<text x="10" y="11" font-size="6" font-weight="bold">Console V3 Flush — countersink map</text>',
    '<text x="10" y="18" font-size="3.7">COSMETIC TOP FACE · 90° tool · six holes marked CS1–CS6 · dimensions in mm</text>',
    '<text x="10" y="24" font-size="3.4" fill="#aa261d">REFERENCE ONLY — use Face-3mm-REVIEW.dxf for through-cuts, not this drawing.</text>',
    '<g transform="translate(10 28)">']
centers=[]
for el in root.iter():
    tag=el.tag.rsplit('}',1)[-1]
    if tag not in ('rect','circle'):
        continue
    if tag=='circle' and abs(float(el.attrib['r'])-1.7)<1e-6:
        centers.append((float(el.attrib['cx']),float(el.attrib['cy'])))
    attr=' '.join(f'{k}="{v}"' for k,v in el.attrib.items())
    parts.append(f'<{tag} {attr} fill="none" stroke="#495361" stroke-width="0.3"/>')
centers.sort(key=lambda p:(p[1],p[0]))
assert [(x, h-y) for x,y in centers] == [(x,y) for y in (162,14) for x in (24,156,288)]
for i,(x,y) in enumerate(centers,1):
    parts += [f'<circle cx="{x:g}" cy="{y:g}" r="3.05" fill="none" stroke="#c33024" stroke-width="0.60" stroke-dasharray="1.3 .75"/>',
              f'<path d="M {x+5:g},{y:g} H {x+10:g}" fill="none" stroke="#c33024" stroke-width=".45"/>',
              f'<text x="{x+12:g}" y="{y+1.3:g}" font-size="3.8" font-weight="bold" fill="#aa261d">CS{i}</text>']
parts.extend(['</g>',
    '<g transform="translate(10 211)">',
    '<text x="0" y="0" font-size="4.3" font-weight="bold">CS1–CS6: same cut, one side only</text>',
    '<text x="0" y="7" font-size="3.6">Existing hole Ø3.40 through. Countersink on the visible top face only.</text>',
    '<text x="0" y="13" font-size="3.6">Nominal mouth Ø6.10 × 1.35 deep, 90° included angle.</text>',
    '<text x="0" y="19" font-size="3.6">Stop as soon as the actual M3 flat-head screw seats flush.</text>',
    '<text x="0" y="25" font-size="3.6">Centers from lower-left: X = 24, 156, 288; Y = 14 and 162.</text>',
    '<text x="0" y="31" font-size="3.6">Leave the underside and the other five round openings alone.</text>',
    '<path d="M 0,44 H50 M0,42 V46 M50,42 V46" fill="none" stroke="#172432" stroke-width=".45"/>',
    '<text x="54" y="45" font-size="3.3">50 mm scale check · print at 100% for a 1:1 top view</text>',
    '<g transform="translate(222 0)">',
    '<text x="0" y="0" font-size="4.3" font-weight="bold">Section at each CS hole (8×)</text>',
    '<text x="0" y="8" font-size="3.5">TOP / visible side</text>',
    '<path d="M0,12 H20 L30.8,22.8 V36 H0 Z M68.8,12 H88 V36 H58 V22.8 Z" fill="#d4dbe4" stroke="#495361" stroke-width=".35"/>',
    '<path d="M20,12 L30.8,22.8 M68.8,12 L58,22.8" fill="none" stroke="#c33024" stroke-width=".7"/>',
    '<text x="0" y="43" font-size="3.5">BOTTOM / leave as cut</text>',
    '<text x="64" y="43" font-size="3.4">3 mm stock</text>',
    '</g></g></g></svg>'])
source.with_name('Countersinks-TOP-REFERENCE.svg').write_text('\n'.join(parts)+'\n')
