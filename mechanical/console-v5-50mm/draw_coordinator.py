"""Illustrate the V5 coordinator placement, not a Gerber or routed PCB."""
from html import escape
from pathlib import Path
import sys

s=[]
def rect(x,y,w,h,c,stroke='none',r=.45):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{stroke}" stroke-width=".25" rx="{r}"/>')
def dot(x,y,r=.8,c='#e2b76b'):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def text(x,y,t,sz=2.1,color='#f4f3ea',a='middle'):
    s.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-family="sans-serif" text-anchor="{a}" fill="{color}">{escape(t)}</text>')

rect(0,0,108,104,'#20252c',r=0)
text(54,6,'FM_MD - LED_Fader v1.0 / tsn_inc',3.5)
text(54,10,'PLACEMENT REVIEW  /  NOT FOR FABRICATION',1.9,'#ffca78')
s.append('<g transform="translate(9,14)">')
rect(0,0,90,74,'#205040','#69ad90')
for x,y in ((16,30),(86,10),(4,48),(86,58)):
    dot(x,y,1.6,'#20252c')
for y in (19.57,42.43):
    rect(2.5,y-1.35,55.4,2.7,'#25312c')
    for i in range(22):dot(3.5+2.54*i,y,.62)
for i in range(4):
    x=8+20*i
    rect(x-1.7,4,11.1,4.7,'#2d3835','#a4b7ac')
    for j in range(4):dot(x+2.5*j,6.5,.72)
    text(x+3.75,3.2,f'FADER {i+1}',1.75)
for x,y,n,name in ((65,14.5,7,'OLED'),(57,55,5,'PRESETS'),(74,55,3,'KNOB UART')):
    rect(x-1.7,y-2.4,3.4+2.5*(n-1),4.8,'#2d3835','#a4b7ac')
    for j in range(n):dot(x+2.5*j,y,.72)
    text(x+1.25*(n-1),y-3.35,name,1.65)
text(43,33,'ESP32-S3',2.3,'#c4ddd0')
for i,x in enumerate((6.8,21,35,49),1):
    rect(x-2.2,60.6,7,9.1,'#171e20','#73d1ae')
    for p in range(6):
        xx=x+2.54*(p%2); yy=62.7+2.54*(p//2)
        if p==0:rect(xx-.85,yy-.85,1.7,1.7,'#e2b76b',r=.15)
        else:dot(xx,yy)
        dot(xx,yy,.34,'#222523')
    text(x+1.27,72.4,f'LED {i}',1.9)
    rect(x-.3,53.5,3.25,1.4,'#d3934e')
    text(x+1.35,57.2,f'F{i}',1.35)
rect(76,61,12,11,'#273430','#d0bea6')
for x in (79.9,84.1):
    for y in (64.2,68.4):dot(x,y,1.02)
text(82,59.6,'LED +5V IN',1.55)
s.append('</g>')
text(54,94,'Four matching 2×3 headers on this PCB. No LED daughterboard.',2.22)
text(54,98.2,'Blade cable: 1/2 +5V · 3/4 GND · 5 DIN · 6 NC on coordinator',1.92,'#c4ddd0')
Path(sys.argv[1]).write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 104" width="1080" height="1040">'+''.join(s)+'</svg>\n')
