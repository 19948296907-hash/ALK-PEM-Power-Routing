"""Draw the conditional ALK damage comparison in Fig. 21.

The source is Fig21_data.csv from the numerical calculations.

Only the ALK-positive command hours and ALK start counts vary. For equal
initial damage and allowances, constant damage rate r > 0 per hour, and
additional damage w >= 0 per start for the same mechanism, the difference
in damage B minus C is r*delta_h - w*delta_n. Equality is at w/r =
delta_h/delta_n if delta_n > 0. The plot shows modeled rankings conditional
on the ratio. It does not supply estimates of r, w or the allowable damage.
"""
import csv
import math
import os
import sys
from pathlib import Path
from io import BytesIO
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
OUT = OUTPUT
SOURCE = RESULTS / 'Fig21_data.csv'
KEYS = ['city', 'basis', 'ratio', 'BC_alk_on_h', 'CB_alk_starts']
threshold_name = 'equal_damage_h_per_start'

with SOURCE.open(encoding='utf-8-sig', newline='') as fh:
    selected = [r for r in csv.DictReader(fh)
                if r['basis']=='fixed_total' and r['ratio']=='1:4.65']
assert len(selected)==len(set(r['city'] for r in selected))==15
rows = []
for row in selected:
    city = row['city']
    dh, dn = int(row['BC_alk_on_h']), int(row['CB_alk_starts'])
    assert dh>0 and dn!=0
    ratio = dh/dn if dn>0 else None
    if threshold_name in row:
        saved = row[threshold_name]
        assert (saved=='' and ratio is None) or (saved and math.isclose(float(saved),ratio))
    rows.append((city,dh,dn,ratio))
rows.sort(key=lambda r: (r[3] is None, r[3] if r[3] is not None else -r[2], r[0]))
assert sum(row[3] is not None for row in rows)==10
assert (min(r[1] for r in rows),max(r[1] for r in rows))==(837,1609)
W,H=445,264
INK='#192f40'
GREY='#546778'
GRID='#c9d7dd'
ROW='#f3f7f8'
BLUE='#194e79'
TEAL='#007c78'
WHITE='#ffffff'
buf=BytesIO()
cv=canvas.Canvas(buf,pagesize=(W,H))
boxes=[]

def text(x,y,t,size=8.2,col=INK,face='R',align='center'):
    t=str(t)
    sw=pdfmetrics.stringWidth(t,face,size)
    x-={'center':0.5,'left':0,'right':1}[align]*sw
    assert x>0 and x+sw<W and y>0 and y+size<=H and size*6.18*72/W>=7.6,(t,x,y)
    for x0,y0,x1,y1,s in boxes:
        assert x+sw<=x0 or x>=x1 or y+size*.76<=y0 or y-size*.2>=y1,(s,t)
    boxes.append((x,y-size*.2,x+sw,y+size*.76,t))
    cv.setFont(face,size)
    cv.setFillColor(HexColor(col))
    cv.drawString(x,y,t)

def line(x,y,x2,y2,col=INK,width=.55,dash=None):
    cv.setStrokeColor(HexColor(col))
    cv.setLineWidth(width)
    if dash: cv.setDash(dash,0)
    cv.line(x,y,x2,y2)
    if dash: cv.setDash()

def rect(x,y,w,h,col):
    cv.setFillColor(HexColor(col))
    cv.rect(x,y,w,h,stroke=0,fill=1)

def diamond(x,y):
    cv.setStrokeColor(HexColor(WHITE))
    cv.setLineWidth(.7)
    cv.setFillColor(HexColor(INK))
    p=cv.beginPath()
    p.moveTo(x-4.25,y)
    p.lineTo(x,y+4.25)
    p.lineTo(x+4.25,y)
    p.lineTo(x,y-4.25)
    p.close()
    cv.drawPath(p,stroke=1,fill=1)

left,right=174,380
xticks=[10,20,50,100,200]
def xcoord(r):
    assert xticks[0]<=r<=xticks[-1]
    return left+math.log(r/xticks[0])/math.log(xticks[-1]/xticks[0])*(right-left)

top,base,gap=229,30,16
rh=(top-base-gap)/len(rows)
limit=top-10*rh
rect(0,0,W,H,WHITE)
for i,(city,dh,dn,threshold) in enumerate(rows):
    y=top-(i+.5)*rh-(gap if i>=10 else 0)
    if i%2==0: rect(1,y-rh/2,W-2,rh,ROW)
for t in xticks:
    x=xcoord(t)
    line(x,top,x,base,GRID,.47)
    line(x,base,x,base-2.5)
    text(x,base-11,t,8)
line(left,base,right,base)
text((left+right)/2,4.6,'Equivalent ALK hours per start (log scale)',8.3)
text(4,245,'City',9,INK,'B','left')
for x,t,sub in [(84,'ALK hours','ΔH = B − C'),(141,'ALK starts','ΔN = C − B'),
                (415,'Threshold','ΔH/ΔN (h)')]:
    text(x,251,t,8.7,INK,'B')
    text(x,237.2,sub,8.05,GREY)
text((left+right)/2,251,'Modeled ALK damage',8.95,INK,'B')
line(179,240,198,240,TEAL,1.95)
text(202,237.2,'C lower',8.05,TEAL,'B','left')
diamond(261,240)
text(269,237.2,'Equal',8.05,INK,'B','left')
line(322,240,341,240,BLUE,1.95,[4.3,1.8])
text(345,237.2,'B lower',8.05,BLUE,'B','left')
line(1,top,W-1,top,'#9db0ba',.6)

rect(1,limit-gap,W-2,gap,'#e0f1ef')
text(4,limit-gap/2-2.9,'No positive threshold',8.45,TEAL,'B','left')
text(left,limit-gap/2-2.9,'B adds both ALK hours and starts in these five cities.',8.2,INK,'R','left')
for i,(city,dh,dn,threshold) in enumerate(rows):
    y=top-(i+.5)*rh-(gap if i>=10 else 0)
    text(4,y-2.75,'Xi’an' if city=='Xian' else city,8.1,INK,'R','left')
    text(96,y-2.75,f'{dh:,}',8.1,INK,'R','right')
    text(149,y-2.75,f'{dn:+d}'.replace('-','−'),8.1,INK,'R','right')
    if threshold is not None:
        eq=xcoord(threshold)
        line(left,y,eq,y,TEAL,1.9)
        line(right,y,eq,y,BLUE,1.9,[4.3,1.8])
        diamond(eq,y)
        label=f'{threshold:.1f}'
        text(427,y-2.75,label,8.2,INK,'B','right')
    else:
        line(left,y,right,y,TEAL,1.9)
        label='None'
        text(415,y-2.75,label,8,TEAL,'B')
    print(city,dh,dn,label)
cv.showPage()
cv.save()
with pdfium.PdfDocument(buf.getvalue()) as doc:
    page=doc[0]
    for scale, suffix in [(8, '')]:
        bitmap=page.render(scale=scale)
        img=bitmap.to_pil()
        assert img.size==(W*scale,H*scale)
        img.save(OUT/f'fig21{suffix}.png',dpi=(scale*72,scale*72))
        bitmap.close()
    page.close()
