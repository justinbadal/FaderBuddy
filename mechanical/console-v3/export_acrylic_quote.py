"""Generate JLCCNC through-cut PMMA STEP parts from the V3 flush laser face.

Run in FreeCAD Python with LASER_FACE and QUOTE_OUT paths defined. Milling
variant rounds optical cutouts and supplies matching raised lens seats.
No countersinks in the STEP; countersink at the bench per the PDF.
"""
import xml.etree.ElementTree as ET
from pathlib import Path
import FreeCAD as App
import Part
import MeshPart

out = Path(QUOTE_OUT)
out.mkdir(parents=True, exist_ok=True)
face_svg = ET.parse(LASER_FACE).getroot()
width, height = (float(face_svg.get(k).removesuffix('mm')) for k in ('width','height'))
V = App.Vector


def rect(x,y,w,h,z,thickness):
    return Part.makeBox(w,h,thickness,V(x,y,z))


def cyl(x,y,r,z,thickness):
    return Part.makeCylinder(r,thickness,V(x,y,z))


def rounded(x,y,w,h,r,z,thickness):
    assert r>0 and 2*r<=w and 2*r<h
    pieces=[rect(x,y+r,w,h-2*r,z,thickness)]
    if w>2*r:
        pieces.append(rect(x+r,y,w-2*r,h,z,thickness))
    for xx in set((x+r,x+w-r)):
        for yy in (y+r,y+h-r):
            pieces.append(cyl(xx,yy,r,z,thickness))
    return pieces[0].multiFuse(pieces[1:]).removeSplitter()


def step(shape,name):
    assert shape.isValid() and len(shape.Solids)==1, name
    shape.exportStep(str(out/(name+'.step')))


face = rect(0,0,width,height,0,3)
window_counts = []
through = 0
for e in face_svg.iter():
    tag=e.tag.rsplit('}',1)[-1]
    if tag=='circle':
        x,y,r=(float(e.get(k)) for k in ('cx','cy','r'))
        cut=cyl(x,height-y,r,-1,5)
    elif tag=='rect':
        x,top,w,h=(float(e.get(k)) for k in ('x','y','width','height'))
        if (x,top,w,h)==(0,0,width,height):
            continue
        y=height-top-h
        r=float(e.get('rx','0'))
        if not r:
            r=1.0
            window_counts.append((w,h))
        cut=rounded(x,y,w,h,r,-1,5)
    else:
        continue
    face=face.cut(cut)
    through+=1
assert through==20 and sorted(window_counts)==[(12.6,53)]*4+[(57.1,29.6)]
step(face,'CNC-01-Black-face-3mm-through-only')
for kind,w,h,n in [('LED',12.6,53,4),('OLED',57.1,29.6,1)]:
    # Covers sit 0.2 mm from each CNC wall; larger outside radius clears
    # the inside fillets. The shoulder of the matching rear seat is below
    # the acrylic, while its small tongue fits the new rounded profile.
    lens=rounded(0,0,w-.4,h-.4,1.2,0,2)
    step(lens,f'CNC-{kind}-frosted-2mm-QTY{n}')
    seat=rect(-.7,-.7,w+1.4,h+1.4,0,.75).fuse(rounded(.125,.125,w-.25,h-.25,1.2,.75,1))
    seat=seat.cut(rounded(.775,.725,w-1.55,h-1.45,.7,-.5,3))
    assert seat.isValid() and len(seat.Solids)==1
    b=seat.BoundBox
    seat.translate(V(-b.XMin,-b.YMin,0))
    mesh=MeshPart.meshFromShape(Shape=seat,LinearDeflection=.06,AngularDeflection=.14,Relative=False)
    assert mesh.isSolid()
    mesh.write(str(out/f'{kind}-Rounded-Lens-Seat-QTY{n}.stl'))
print(f'CNC face: {through} through cuts, no countersinks; distinct LED and OLED STEP cover parts.')
