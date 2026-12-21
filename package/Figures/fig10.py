"""Plot Fig. 10 from Fig10_data.csv using ReportLab, pypdfium2 and Pillow."""
from io import BytesIO
from pathlib import Path
import csv
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
ROOT = OUTPUT
with (RESULTS/'Fig10_data.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert [int(r['epw_hour_ending']) for r in rows]==list(range(8,20))
assert all(r['city']=='Guangzhou' and int(r['month'])==1 and int(r['day'])==6 for r in rows)
assert [int(r['epw_hour_ending']) for r in rows if int(r['B_pem_start'])]==[9,18]
assert all(abs(float(r['B_alk_W'])+float(r['B_pem_W'])-float(r['available_pv_W']))<1e-9 for r in rows)
W,H=443,259
INK='#192f40'
GREY='#546778'
GRID='#cfdbdf'
BLUE='#194e79'
GREEN='#007c78'
LIGHT='#79c4bd'
ORANGE='#ad4720'
WHITE='#ffffff'
buf=BytesIO()
c=canvas.Canvas(buf,pagesize=(W,H))

def text(x,y,txt,size=8.2,color=INK,face='R',align='center',angle=0):
    width=pdfmetrics.stringWidth(txt,face,size)
    dx=-{'center':.5,'right':1,'left':0}[align]*width
    assert size>=7.55
    if not angle:
        assert x+dx>0 and x+dx+width<W and y>0 and y+size<=H,(x,y,width,txt)
    c.saveState()
    c.setFont(face,size);c.setFillColor(HexColor(color))
    c.translate(x,y)
    c.rotate(angle)
    c.drawString(dx,0,txt)
    c.restoreState()
def line(x1,y1,x2,y2,col=INK,width=.55):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x1,y1,x2,y2)
def rect(x,y,w,h,color,border=None):
    c.setFillColor(HexColor(color))
    if border:
        c.setStrokeColor(HexColor(border));c.setLineWidth(.9)
    c.rect(x,y,w,h,stroke=int(border is not None),fill=1)
def spot(x,y,col):
    c.setFillColor(HexColor(col));c.circle(x,y,1.25,stroke=0,fill=1)
rect(0,0,W,H,WHITE)
left,right=40,438
base,top=104,229
step=(right-left)/12.
cx=lambda j:left+(j+.5)*step
py=lambda v:base+(top-base)/12*v
text(4,246,'(a)  PV allocation under B',9.6,INK,'B','left')
rect(141,245,10,6.7,BLUE)
text(155,246,'ALK',8.3,INK,'R','left')
rect(185,245,10,6.7,LIGHT)
text(199,246,'PEM',8.3,INK,'R','left')
text(438,246,'Guangzhou, 6 January',8.45,GREY,'R','right')
text(12,(top+base)/2,'Power (W)',8.4,INK,'R','center',90)
for v in range(0,13,3):
    line(left,py(v),right,py(v),GRID,.4)
    line(left-2.4,py(v),left,py(v),GREY,.55)
    text(left-5,py(v)-2.7,str(v),7.8,INK,'R','right')
line(left,base,left,top)
line(left,base,right,base)
for j,r in enumerate(rows):
    v=float(r['available_pv_W'])
    a=float(r['B_alk_W'])
    x=cx(j)
    if a>0:
        rect(x-11,base,22,py(a)-base,BLUE)
        text(x,base+(py(a)-base)/2-2.8,f'{a:.2f}',7.9,WHITE,'B')
    if v>a:
        rect(x-11,py(a),22,py(v)-py(a),LIGHT)
    rect(x-11.8,py(v)+1.8,23.6,8.4,WHITE)
    text(x,py(v)+3.3,f'{v:.2f}' if v else '0',8,INK,'B')
    line(x,base-2.2,x,base,INK,.5)
for j,yt,hdr,desc,col in [(9,211,'All PV to ALK','PEM at zero',BLUE),
                         (10,179,'Extra start','ALK off',ORANGE)]:
    x=cx(j)
    y=py(float(rows[j]['available_pv_W']))+13.7
    line(x,yt+2,x,y,col,.75)
    spot(x,y,col)
    line(x,yt+2,x+7,yt+2,col,.75)
    text(x+8,yt,hdr,8.15,col,'B','left')
    text(x+8,yt-10.7,desc,7.9,GREY,'R','left')
text(4,88,'(b)  PEM command by rule (W)',9.6,INK,'B','left')
for k,rule in enumerate('ABC'):
    y=73-15.4*k
    text(left-8,y-3,rule,8.9,INK,'B','right')
    for j,r in enumerate(rows):
        v=float(r[f'{rule}_pem_W'])
        x=cx(j)
        bg='#e4f3f1' if v>0 else '#f0f2f4'
        color=INK if v>0 else GREY
        f='R'
        if rule=='B' and j==9:
            bg=BLUE;color=WHITE;f='B'
        if rule=='B' and j==10:
            bg=ORANGE;color=WHITE;f='B'
        rect(x-step/2+.45,y-7.2,step-.9,14.4,bg)
        text(x,y-2.9,f'{v:.2f}' if v else '0',8.3,color,f)
for j,r in enumerate(rows):
    text(cx(j),22.5,r['epw_hour_ending'].zfill(2),8.3,INK,'B')
text((left+right)/2,6,'Hour ending (local standard time)',8.45)
c.showPage();c.save()
pdf=pdfium.PdfDocument(buf.getvalue());page=pdf[0]
for scale, tag in [(8, '')]:
    bitmap=page.render(scale=scale)
    im=bitmap.to_pil()
    assert im.size==(W*scale,H*scale)
    im.save(ROOT/f'fig10{tag}.png',dpi=(scale*72,scale*72))
    bitmap.close()
page.close();pdf.close()
