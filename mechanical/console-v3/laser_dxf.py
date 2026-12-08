"""Convert this project's cut-only SVG (mm, y-down) to DXF (mm, y-up)."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def convert(path):
    root=ET.parse(path).getroot()
    h=float(root.attrib['height'].removesuffix('mm'))
    data=[]

    def emit(*pairs):
        for code,value in pairs:
            data.extend((str(code),str(value)))

    def line(x,y,xx,yy):
        emit((0,'LINE'),(8,'CUT'),(10,x),(20,y),(30,0),(11,xx),(21,yy),(31,0))

    def arc(x,y,r,start,end):
        emit((0,'ARC'),(8,'CUT'),(10,x),(20,y),(30,0),(40,r),(50,start),(51,end))

    emit((0,'SECTION'),(2,'HEADER'),(9,'$ACADVER'),(1,'AC1015'),(9,'$INSUNITS'),(70,4),(0,'ENDSEC'),
         (0,'SECTION'),(2,'ENTITIES'))
    for e in root.iter():
        tag=e.tag.split('}')[-1]
        if tag=='circle':
            x,y,r=(float(e.attrib[k]) for k in ('cx','cy','r'))
            emit((0,'CIRCLE'),(8,'CUT'),(10,x),(20,h-y),(30,0),(40,r))
        if tag=='rect':
            x,top,w,d=(float(e.attrib[k]) for k in ('x','y','width','height'))
            y=h-top-d
            r=float(e.get('rx','0'))
            if r:
                assert abs(2*r-w)<1e-6 and d>w, 'V3 slots are capsules'
                line(x,y+r,x,y+d-r)
                line(x+w,y+r,x+w,y+d-r)
                arc(x+r,y+r,r,180,360)
                arc(x+r,y+d-r,r,0,180)
            else:
                emit((0,'LWPOLYLINE'),(8,'CUT'),(90,4),(70,1),
                     (10,x),(20,y),(10,x+w),(20,y),(10,x+w),(20,y+d),(10,x),(20,y+d))
    emit((0,'ENDSEC'),(0,'EOF'))
    path.with_suffix('.dxf').write_text('\n'.join(data)+'\n')


for argument in sys.argv[1:]:
    convert(Path(argument))
