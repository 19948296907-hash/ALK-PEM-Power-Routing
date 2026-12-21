"""Replot the six PEM allocation policies in Nezhadkhatami et al. (2026).

Data source: International Journal of Hydrogen Energy 203, 153113, p. 9,
Table 2, https://doi.org/10.1016/j.ijhydene.2025.153113. Table 2 calls
Vdeg-MP-reward "Vdeg-MP". Compare only the results paired within Table 2.
Do not substitute the separate sensitivity cases on p. 10. The k = 1.0
column in Table 5 differs from the values in Table 2.

Run python fig25.py next to fig25_data.csv. Requires Python 3.9 or later,
reportlab, pypdfium2, Pillow, and Arial or Liberation Sans. See plot_support.py for font options.
"""
import csv
import os
from decimal import Decimal
from pathlib import Path
from io import BytesIO
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
OUT = OUTPUT
values = {}
with (SOURCE_DIR / 'fig25_data.csv').open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        assert r['source_doi']=='10.1016/j.ijhydene.2025.153113'
        assert r['source_page']=='9' and r['source_table']=='2'
        assert r['method'] not in values
        values[r['method']]=(Decimal(r['production_gate_lcoh_eur_per_kg']),
                             Decimal(r['replacement_annuity_eur_per_year'])/1_000_000)
assert set(values)=={'Vdeg-MP','DV-weighted','Equal','ADB','Round Robin','DV-order'}
order=sorted(values,key=lambda k:values[k][0])
optima=[min(values,key=lambda k:values[k][j]) for j in (0,1)]
assert optima==['Vdeg-MP','ADB']
print('Minimum LCOH, EUR/kg',optima[0],values[optima[0]][0])
print('Minimum annuity, million EUR/year',optima[1],values[optima[1]][1])
print('Annuity reduction for ADB relative to Equal, %',
      100*(1-values['ADB'][1]/values['Equal'][1]))

W,H=445,185
INK='#192f40'
GREY='#546778'
GRID='#c9d7dd'
ROW='#f3f7f8'
BLUE='#194e79'
TEAL='#007c78'
RUST='#a94927'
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
    if dash:cv.setDash(dash,0)
    cv.line(x,y,x2,y2)
    if dash:cv.setDash()

def rect(x,y,w,h,col):
    cv.setFillColor(HexColor(col))
    cv.rect(x,y,w,h,stroke=0,fill=1)

def mark(x,y,minimum):
    cv.setStrokeColor(HexColor(WHITE))
    cv.setLineWidth(.8)
    cv.setFillColor(HexColor(TEAL if minimum else BLUE))
    if minimum:
        p=cv.beginPath()
        p.moveTo(x-4.8,y)
        p.lineTo(x,y+4.8)
        p.lineTo(x+4.8,y)
        p.lineTo(x,y-4.8)
        p.close()
        cv.drawPath(p,stroke=1,fill=1)
    else:
        cv.circle(x,y,3.4,stroke=1,fill=1)

rect(0,0,W,H,WHITE)
top,base=145,31
rh=(top-base)/len(order)
text(4,171,'Strategy',9.2,INK,'B','left')
text(72,171,'(a)  Production-gate LCOH',9.5,INK,'B','left')
text(267,171,'(b)  Replacement annuity',9.5,INK,'B','left')
mark(77,158.2,True)
text(86,155.4,'Minimum in each panel',8.25,TEAL,'B','left')
line(267,158.3,284,158.3,RUST,1.15,[3.1,1.8])
text(289,155.4,'Equal allocation',8.25,RUST,'R','left')

for i,k in enumerate(order):
    y=top-(i+.5)*rh
    if i%2==0:rect(1,y-rh/2,W-2,rh,ROW)
    text(4,y-2.9,k,8.55,INK,'R','left')
line(1,top,W-1,top,'#9db0ba',.6)
for j,(left,right,xticks,xlabel,number_x) in enumerate([
    (72,210,[3.9,4.2,4.5,4.8,5.1],'Euros per kg of hydrogen',247),
    (267,405,[4,5,6,7,8,9,10],'Million euros per year',440)
]):
    def xcoord(v):
        assert xticks[0]<=float(v)<=xticks[-1]
        return left+(float(v)-xticks[0])/(xticks[-1]-xticks[0])*(right-left)
    for tick in xticks:
        x=xcoord(tick)
        line(x,top,x,base,GRID,.45)
        line(x,base,x,base-2.5)
        text(x,base-11,tick,8)
    line(left,base,right,base)
    text((left+right)/2,4.8,xlabel,8.45)
    equal=xcoord(values['Equal'][j])
    line(equal,top,equal,base,RUST,1.0,[3.1,1.8])
    for i,k in enumerate(order):
        y=top-(i+.5)*rh
        value=values[k][j]
        ismin=k==optima[j]
        mark(xcoord(value),y,ismin)
        label=f'{value:.3f}' if j==0 else f'{value:.2f}'
        text(number_x,y-2.85,label,8.6,TEAL if ismin else INK,'B' if ismin else 'R','right')
cv.showPage()
cv.save()
with pdfium.PdfDocument(buf.getvalue()) as doc:
    page=doc[0]
    for scale, suffix in [(8, '')]:
        bitmap=page.render(scale=scale)
        img=bitmap.to_pil()
        assert img.size==(W*scale,H*scale)
        img.save(OUT/f'fig25{suffix}.png',dpi=(scale*72,scale*72))
        bitmap.close()
    page.close()
