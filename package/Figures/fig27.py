"""Fig. 27. Compare annual command-start counts within each city.

Read Fig27_data.csv from the numerical results.
The apparent 1:4.65 ratio is 6.6384:30.8454. No interpolation of source data.
"""
from io import BytesIO
from pathlib import Path
import csv
import math
import os
import sys
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
ROOT = OUTPUT
ratings = ('1:2', '1:4.65', '1:8')
data = {r["city"]:{"1:2":int(r["BA_pem_starts_1_to_2"]),
                   "1:4.65":int(r["BA_pem_starts_reference"]),
                   "1:8":int(r["BA_pem_starts_1_to_8"]),
                   "C-B":int(r["CB_alk_starts_reference"])}
        for r in read_table(RESULTS,"Fig27_data.csv")}
assert len(data)==15
ordered=sorted(data.items(), key=lambda item:item[1]["1:4.65"])
W,H=450,273
INK='#192f40'
GREY='#546778'
GRID='#cfdbdf'
ROW='#f3f7f8'
BLUE='#194e79'
GREEN='#007c78'
ORANGE='#b24d27'
WHITE='#ffffff'
SERIES={'1:2':ORANGE,'1:4.65':BLUE,'1:8':GREEN}
buf=BytesIO()
c=canvas.Canvas(buf,pagesize=(W,H))
def text(x,y,txt,size=8,color=INK,face='R',align='center'):
    width=pdfmetrics.stringWidth(txt,face,size)
    x-={'center':.5,'right':1,'left':0}[align]*width
    assert x>0 and x+width<W and y>0 and y+size<=H,(x,y,width,txt)
    c.setFont(face,size); c.setFillColor(HexColor(color)); c.drawString(x,y,txt)
def line(x1,y1,x2,y2,col=INK,width=.55):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x1,y1,x2,y2)
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,y,w,h,stroke=0,fill=1)
def mark(x,y,ratio):
    c.setStrokeColor(HexColor(WHITE));c.setLineWidth(.56)
    c.setFillColor(HexColor(SERIES[ratio]))
    if ratio=='1:2':
        c.rect(x-2.52,y-2.52,5.04,5.04,stroke=1,fill=1)
    elif ratio=='1:4.65':
        c.circle(x,y,2.84,stroke=1,fill=1)
    else:
        p=c.beginPath();p.moveTo(x,y+3.38);p.lineTo(x-3.32,y-2.65)
        p.lineTo(x+3.32,y-2.65);p.close()
        c.drawPath(p,stroke=1,fill=1)

rect(0,0,W,H,WHITE)
left,right=54,259
leftb,rightb=285,429
top,bottom=234,32
zero=(leftb+rightb)/2
rowh=(top-bottom)/len(data)
xa=lambda n:left+(n-50)/300*(right-left)
xb=lambda n:zero+n/200*(rightb-leftb)
text(4,261,'(a)  PEM starts, B − A',9.6,INK,'B','left')
text(right,261,'Total rating 37.4838 W',8.1,GREY,'R','right')
text(leftb,261,'(b)  ALK starts, C − B',9.6,INK,'B','left')
text(4,245,'ALK:PEM',7.9,INK,'R','left')
for ratio,x in zip(ratings,(63,117,185)):
    mark(x,247.5,ratio);text(x+6,245,ratio,8.1,INK,'R','left')
text(leftb,245,'Reference ALK:PEM ratio of 1:4.65',7.9,INK,'R','left')
for j in range(len(data)):
    if j%2==0:rect(1,top-(j+1)*rowh,W-2,rowh,ROW)
for lo,hi,ticks,coord in [(left,right,range(50,351,50),xa),(leftb,rightb,range(-100,101,50),xb)]:
    for t in ticks:
        x=coord(t)
        if t:line(x,bottom,x,top,GRID,.4)
        line(x,bottom,x,bottom-2.5)
        tick=(str(t) if coord==xa or t==0 else f'{t:+d}').replace('-','−')
        text(x,bottom-11.2,tick,7.65)
    line(lo,bottom,hi,bottom,INK,.55)
    text((lo+hi)/2,5.2,'Difference in starts per typical year',8.3)
for j,(city,row) in enumerate(ordered):
    y=top-(j+.5)*rowh
    text(left-5.5,y-2.75,'Xi’an' if city=='Xian' else city,8.05,INK,'R','right')
    low=min(row[r] for r in ratings)
    high=max(row[r] for r in ratings)
    line(xa(low),y,xa(high),y,'#8aa3b1',.95)
    # Displace markers vertically only when two ratings nearly coincide.
    # Keep each x coordinate exact in the shared row for that city.
    close=abs(xa(row['1:2'])-xa(row['1:4.65']))<6.0
    for ratio in ratings:
        offset={'1:2':2.55,'1:4.65':-2.55,'1:8':0}[ratio] if close else 0
        mark(xa(row[ratio]),y+offset,ratio)
    delta=row['C-B']
    end=xb(delta)
    rect(min(end,zero),y-3.49,abs(zero-end),6.98,BLUE)
    label=f'{delta:+d}'.replace('-','−')
    text(end+3 if delta>0 else end-3,y-2.72,label,7.65,INK,'B','left' if delta>0 else 'right')
line(zero,bottom,zero,top,INK,.72)
c.showPage();c.save()
pdf=pdfium.PdfDocument(buf.getvalue());page=pdf[0]
for scale, tag in [(8, '')]:
    bitmap=page.render(scale=scale)
    im=bitmap.to_pil()
    assert im.size==(W*scale,H*scale)
    im.save(ROOT/f'fig27{tag}.png',dpi=(scale*72,scale*72))
    bitmap.close()
page.close();pdf.close()
