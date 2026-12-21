"""Generate the control-rule comparisons from the corrected 15-city results."""
from pathlib import Path
from io import BytesIO
from statistics import median
import csv, os, sys
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
HERE = OUTPUT
SRC=RESULTS
def read(name):
    with (SRC/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def reference(r):
    return (r['basis'],r['ratio'])==('fixed_total','1:4.65')
ref={}
for r in filter(reference,read('capacity.csv')):
    city,rule=r['city'],r['rule']
    assert abs(float(r['total_W'])-37.4838)<1e-9
    assert abs(float(r['alk_W'])-6.6384)<1e-9
    assert abs(100*int(r['alk_upper_h'])/int(r['alk_on_h'])-float(r['alk_upper_pct']))<1e-9
    assert rule not in ref.setdefault(city,{})
    ref[city][rule]=r
assert len(ref)==15 and all(set(v)==set('ABC') for v in ref.values())
table=[]
for r in filter(reference,read('paired.csv')):
    city=r['city']
    b,c=ref[city]['B'],ref[city]['C']
    kwh=float(b['alk_kWh'])-float(c['alk_kWh'])
    assert abs(kwh-float(r['BC_alk_kWh']))<1e-9
    assert abs(kwh+float(r['BC_pem_kWh']))<1e-9
    table.append((city,float(b['alk_upper_pct']),float(c['alk_upper_pct']),kwh))
assert len(table)==len(set(r[0] for r in table))==15
table.sort(key=lambda r:r[-1],reverse=True)
for city,b,c,kwh in table:print(city,round(b,2),round(c,2),round(kwh,3))
for i in range(1,4):
    a=[r[i] for r in table]
    print('Min, median, max',i,min(a),median(a),max(a))
groups={}
for r in read('controls.csv'):
    q=groups.setdefault(r['variant'],{}).setdefault(r['city'],{})
    assert r['rule'] not in q
    q[r['rule']]=int(r['pem_starts'])
    assert r['rule']!='A' or q['A']==int(ref[r['city']]['A']['pem_starts'])
    if r['variant']=='window 1 h':assert r['window_h']=='1'
assert len(groups)==11
refs={'floor 40%','window 6 h','thresholds 0.55/0.30'}
controls=[]
supp=read('Table_S4.csv')
assert len(supp)==11
for (v,rows),row in zip(groups.items(),supp):
    assert set(rows)==set(ref) and all(set(rc)==set('AB') for rc in rows.values())
    if v in refs:
        assert all(rc['B']==int(ref[city]['B']['pem_starts']) for city,rc in rows.items())
    vals=[rc['B']-rc['A'] for rc in rows.values()]
    stats=min(vals),median(vals),max(vals)
    assert row['Additional PEM starts, B minus A']==f'{stats[0]}–{stats[2]}'
    assert v.split(' ',1)[1]==row['Value'].split(' (')[0]
    print(v,*stats)
    controls.append((v.split(' ',1)[1],stats,v in refs))
assert controls[4][1][::2]==(237,486)
W=445
INK='#192f40'; GREY='#546778'; GRID='#cfdbdf'; ROW='#f3f7f8'
BLUE='#194e79'; GREEN='#007c78'; RUST='#aa4624'; WHITE='#ffffff'
def start(h):
    global buf,cv,H,boxes
    H=h;boxes=[]
    buf=BytesIO()
    cv=canvas.Canvas(buf,pagesize=(W,H))
    rect(0,0,W,H,WHITE)
def text(x,y,t,size=8,col=INK,face='R',align='center'):
    t=str(t)
    sw=pdfmetrics.stringWidth(t,face,size)
    x-={'center':0.5,'left':0,'right':1}[align]*sw
    assert x>0 and x+sw<W and y>0 and y+size<=H and size*6.18*72/W>=7.5,(t,size,x,y,sw)
    for j,k,l,m,e in boxes:
        assert x+sw<=j or x>=l or y+size*.75<=k or y-size*.2>=m,(e,t)
    boxes.append((x,y-size*.2,x+sw,y+size*.75,t))
    cv.setFont(face,size);cv.setFillColor(HexColor(col));cv.drawString(x,y,t)
def line(x,y,x2,y2,col=INK,w=.55):
    cv.setStrokeColor(HexColor(col));cv.setLineWidth(w);cv.line(x,y,x2,y2)
def rect(x,y,w,h,col):
    cv.setFillColor(HexColor(col));cv.rect(x,y,w,h,stroke=0,fill=1)
def mark(x,y,col,shape='o'):
    cv.setFillColor(HexColor(col));cv.setStrokeColor(HexColor(WHITE));cv.setLineWidth(.55)
    if shape=='o':cv.circle(x,y,3,stroke=1,fill=1)
    elif shape=='s':cv.rect(x-2.8,y-2.8,5.6,5.6,stroke=1,fill=1)
    elif shape=='d':
        p=cv.beginPath();p.moveTo(x-3.9,y);p.lineTo(x,y+3.9);p.lineTo(x+3.9,y);p.lineTo(x,y-3.9);p.close()
        cv.drawPath(p,stroke=1,fill=1)
def axis(x,ticks,top,base,label):
    for a in ticks:
        line(x(a),top,x(a),base,GRID,.42)
        line(x(a),base,x(a),base-2.6)
        text(x(a),base-11.2,a,7.9)
    line(x(ticks[0]),base,x(ticks[-1]),base,INK,.55)
    text((x(ticks[0])+x(ticks[-1]))/2,5.1,label,8.25)
def save(name):
    cv.showPage();cv.save()
    pdf=pdfium.PdfDocument(buf.getvalue());page=pdf[0]
    for scale, suffix in [(8, '')]:
        bmp=page.render(scale=scale);im=bmp.to_pil()
        assert im.size==(W*scale,H*scale)
        im.save(HERE/f'{name}{suffix}.png',dpi=(scale*72,scale*72))
        bmp.close()
    page.close();pdf.close()
    print(name,W*8,H*8,'height at 6.18 in.',round(6.18*H/W,4))

start(264)
top,base=226,31
rh=(top-base)/15
x1=lambda a:56+189*a/80
x2=lambda a:275+151*a/14
text(3,252,'(a)  ALK commands at rated power',9.55,INK,'B','left')
text(275,252,'(b)  ALK electricity, B − C',9.55,INK,'B','left')
mark(59,238.4,GREEN,'s');text(65,235.6,'C. Minimum load',8.2,INK,'R','left')
mark(163,238.4,BLUE);text(169,235.6,'B. Hysteresis',8.2,INK,'R','left')
text(275,235.6,'Reference ALK:PEM ratio of 1:4.65',8.1,GREY,'R','left')
for i in range(15):
    if i%2==0:rect(1,top-(i+1)*rh,W-2,rh,ROW)
axis(x1,range(0,81,20),top,base,'Share of positive ALK command hours (%)')
axis(x2,range(0,15,2),top,base,'Difference per typical year (kWh)')
for i,(city,b,c,kwh) in enumerate(table):
    y=top-(i+.5)*rh
    text(50,y-2.75,'Xi’an' if city=='Xian' else city,8.1,INK,'R','right')
    line(x1(c),y,x1(b),y,'#8aa3b1',1.05)
    mark(x1(c),y,GREEN,'s');mark(x1(b),y,BLUE)
    rect(x2(0),y-3.45,x2(kwh)-x2(0),6.9,BLUE)
    rect(x2(kwh)+1.6,y-5,pdfmetrics.stringWidth(f'{kwh:.3f}','B',7.9)+2.8,10,ROW if i%2==0 else WHITE)
    text(x2(kwh)+3,y-2.75,f'{kwh:.3f}',7.9,INK,'B','left')
line(x2(0),top,x2(0),base)
save('fig16')

start(235)
top,base=212,36
rh=(top-base)/11
x=lambda a:143+180*a/500
nums=[350,386,425]
for p,t,al in [(4,'Control','left'),(102,'Setting','center'),(233,'PEM starts, B − A','center'),*[(j,t,'center') for j,t in zip(nums,['Min','Median','Max'])]]:
    text(p,221,t,9,INK,'B',al)
for i,(_,_,refrow) in enumerate(controls):
    if refrow:rect(75,top-(i+1)*rh,W-76,rh,'#fdf0e9')
    elif i%2==0:rect(75,top-(i+1)*rh,W-76,rh,ROW)
for i,j,l1,l2 in [(0,4,'ALK floor','(scaled thresholds)'),(4,8,'Averaging','window'),(8,11,'Start/retention','thresholds')]:
    mid=top-.5*(i+j)*rh
    text(4,mid+2,l1,8.25,INK,'B','left')
    text(4,mid-8.5,l2,7.85 if i==0 else 8.25,GREY if i==0 else INK,'R' if i==0 else 'B','left')
    line(1,top-i*rh,W-1,top-i*rh,'#9eb1bb',.65)
line(1,base,W-1,base,'#9eb1bb',.65)
axis(x,range(0,501,100),top,base,'Additional starts per typical year')
for i,(s,stats,isref) in enumerate(controls):
    y=top-(i+.5)*rh
    col=RUST if isref else BLUE
    text(102,y-2.8,s,8.25,RUST if isref else INK,'B' if isref else 'R')
    for j,(pos,value) in enumerate(zip(nums,stats)):
        text(pos,y-2.8,value,8.35,col if j==1 or isref else INK,'B' if isref or j==1 else 'R')
    lo,mid,hi=map(x,stats)
    line(lo,y,hi,y,col,1)
    for end in [lo,hi]:line(end,y-2.6,end,y+2.6,col,.95)
    mark(mid,y,col,'d' if isref else 'o')
mark(8,21,BLUE);text(15,18.3,'Median',8.05,INK,'R','left')
mark(8,8,RUST,'d');text(15,5.3,'Reference median',8.05,INK,'R','left')
save('fig17')
