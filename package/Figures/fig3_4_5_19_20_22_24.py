"""Figures 3–5, 19, 20, 22 and 24. Run with Python 3, reportlab, pypdfium2, Pillow and Arial or Liberation Sans."""
import io, os, math
from pathlib import Path
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdf
from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
root = OUTPUT
W=450
ink='#152F42'; navy='#184F79'; teal='#007976'; red='#AA481F'; gray='#405B6C'
wash='#F1F5F8';green='#E6F4F1'; pale='#E6F0F8';light='#BBCDD6';orange='#FCF0E9';white='#FFFFFF'
def start(height):
    global c,H,buf
    H=height
    buf=io.BytesIO()
    c=canvas.Canvas(buf,pagesize=(W,H))
def done(n):
    c.showPage(); c.save()
    raw=buf.getvalue()
    p=pdf.PdfDocument(raw)
    for mul, suf in [(8, '')]:
        p[0].render(scale=mul).to_pil().save(root/f'fig{n}{suf}.png', dpi=(72*mul,72*mul))
def text(x,y,s,sz=9,f='R',color=ink,anchor='c',maxw=449):
    wid=fm.stringWidth(s,f,sz)
    x-=wid*{'l':0,'c':.5,'r':1}[anchor]
    assert x>=0 and x+wid<=W and y<H and wid<=maxw,(s,x,wid,maxw)
    c.setFont(f,sz);c.setFillColor(HexColor(color));c.drawString(x,H-y-sz*.34,s)
def rect(x,y,w,h,col,stroke=None,weight=.7):
    c.setFillColor(HexColor(col));c.setLineWidth(weight)
    if stroke:c.setStrokeColor(HexColor(stroke))
    c.rect(x,H-y-h,w,h,stroke=int(bool(stroke)),fill=1)
def path(*pts,col=navy,wt=1.1,arr=False,dash=False):
    c.saveState()
    if dash:c.setDash([3,2])
    c.setStrokeColor(HexColor(col));c.setLineWidth(wt)
    p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
    for x,y in pts[1:]:p.lineTo(x,H-y)
    c.drawPath(p,stroke=1,fill=0)
    if arr:
        (a,b),(x,y)=pts[-2:]
        theta=math.atan2(y-b,x-a)
        p=c.beginPath();p.moveTo(x,H-y)
        for t in [theta+.46,theta-.46]:p.lineTo(x-5*math.cos(t),H-y+5*math.sin(t))
        p.close();c.setFillColor(HexColor(col));c.drawPath(p,stroke=0,fill=1)
    c.restoreState()
def label(x,y,s,w=214):
    text(x,y,s,10,'B',navy,'l',w)
def line(y,txt):
    path((2,y),(448,y),col=light,wt=.6)
    text(225,y+12,txt,8.55,'R',gray)
def dot(x,y,c1,r=3):
    c.setFillColor(HexColor(c1));c.circle(x,H-y,r,fill=1,stroke=0)
def box(x,y,w,h,t,s,col=navy,bg=pale):
    rect(x,y,w,h,bg)
    text(x+w/2,y+h/2-6,t,9.2,'B',col,maxw=w-3)
    text(x+w/2,y+h/2+6,s,8.4,'R',ink,maxw=w-3)

# Fig. 3. Industrial step test [28, p. 9] and 4 kW study [33].
start(157)
label(2,9,'(a) Gas response after a load step [28]')
label(232,9,'(b) Lower load limit by control [33]')
text(2,27,'50 Nm³/h ALK system at 1.6 MPa',8.9,'B',ink,'l')
text(232,27,'4 kW ALK system',8.9,'B',ink,'l')
text(2,46,'Current step',9,'R',gray,'l')
text(210,46,'3,500 to 1,400 A',9.3,'B',navy,'r')
path((2,58),(210,58),wt=.55,col=light)
text(2,72,'Initial delay in HTO',9,'R',gray,'l')
text(210,72,'about 3 min',9.3,'B',navy,'r')
path((2,84),(210,84),wt=.55,col=light)
text(2,98,'HTO before and after',9,'R',gray,'l')
text(210,98,'0.90% to 1.85%',9.3,'B',navy,'r')
text(2,117,'The reported rise took 39 min.',8.75,'R',teal,'l')
path((221,3),(221,124),col=light,wt=.65)
for j,(s,n) in enumerate([('Fixed pressure',20),('Pressure control',11.78),('Pressure and flow',8.95)]):
    y=47+26*j
    text(232,y,s,8.5,'R',ink,'l',78)
    rect(310,y-5,96,10,wash)
    rect(310,y-5,96*n/20,10,navy if j==0 else teal)
    text(448,y,f'{n:g}%',9,'B',ink,'r')
text(378,117,'Reported minimum load',8.5,'R',gray)
line(132,'The two systems differ in scale and control. Their limits cannot be transferred without testing.')
done(3)
# Fig. 4. A normalized capacity example. Contributions sum only in this illustration.
start(146)
label(2,9,'(a) Electrical balance')
label(232,9,'(b) Common cooling circuit')
for p,name,a,b,unit in [(2,'Common supply',.48,.42,'electrical capacity'),(232,'Shared cooling',.58,.54,'cooling capacity')]:
    for k,(cat,v) in enumerate([('ALK',a),('PEM',b),('Both',a+b)]):
        y=33+k*22
        text(p,y,cat,8.8,'B',gray,'l')
        x=p+34;u=126
        rect(x,y-5,u*1.15,10,wash)
        if k!=1:rect(x,y-5,u*a,10,navy)
        if k!=0:rect(x+u*a*(k==2),y-5,u*b,10,teal)
        text(p+214,y,f'{v:.2f}',9,'B',red if v>1 else ink,'r')
    path((p+160,23),(p+160,88),wt=1.25,col=red,dash=True)
    text(p+160,97,'Limit = 1',8.5,'B',red)
    text(p+90,112,'Fraction of '+unit,8.5,'R',gray)
line(123,'Illustrative simultaneous loads. Each panel uses its own available capacity as the denominator.')
done(4)
# Fig. 5. Distinguish the measured nickel mass loss from the extrapolated thickness.
start(139)
label(2,10,'(a) ALK shutdown experiment [51]')
label(224,10,'(b) Extrapolation to ten years [51]')
rect(2,26,198,76,pale)
text(101,44,'120 shutdowns of 1 h at 80 °C',9.4,'B',navy)
text(101,66,'≈ 0.3% mass loss',13,'B',navy)
text(101,87,'Nickel 201 anodes',8.9,'R',ink)
text(224,31,'Estimated thickness lost with daily shutdowns',8.7,'R',ink,'l')
for y,v,s in [(55,8.3,'Lower'),(82,82,'Upper')]:
    text(224,y,s,8.7,'R',gray,'l')
    rect(260,y-6,140,12,wash);rect(260,y-6,140*v/82,12,teal)
    text(448,y,f'{v:g} µm',9,'B',ink,'r')
text(353,100,'Shutdown duration affects the estimate.',8.4,'R',gray)
line(114,'Mass loss was measured. The thickness range depends on the assumed operating history.')
done(5)
# Fig. 19. Protocol-specific endpoints.
start(155)
label(2,9,'(a) Resistance after 365 cycles [21]')
label(235,9,'(b) Accelerated PV cycling [48]')
for left,scale,items,h in [(2,9000,[('On / standby',8300.9),('Continuous',2310.),('On / off',1902.6)],26),(235,12,[('Open circuit',11),('0.3 A/cm²',3)],39)]:
    for j,(cat,v) in enumerate(items):
        y=(36 if left==2 else 42)+j*h
        text(left,y,cat,8.6,'R',ink,'l')
        rect(left+58,y-5,114,10,wash)
        rect(left+58,y-5,v/scale*114,10,navy if left==2 else teal)
        text(left+213,y,f'{v:,.1f}' if left==2 else '≈ '+str(v),8.9,'B',ink,'r')
text(116,111,'Total cell resistance (mΩ)',8.8,'R',gray)
text(345,111,'Voltage drift at 1 A/cm² (mV/h)',8.8,'R',gray)
path((225,5),(225,115),wt=.65,col=light)
line(128,'Ohmic and kinetic losses can both raise voltage. Distinguish them with separate tests [102,103].')
done(19)
# Fig. 20. Proposed matched assessment.
start(138)
label(2,10,'Matched PEM measurements',428)
for i,(a,b) in enumerate([('Reference test','Match current and state'),('Defined interruption','Log duration and flow'),('Repeat reference test','Use the same conditions')]):
    x=2+156*i;box(x,25,133,36,a,b)
    if i<2:path((x+135,43),(x+153,43),col=navy,arr=True)
path((382,61),(382,71),(116,71),(116,80),col=teal,arr=True)
path((332,71),(332,80),col=teal,arr=True)
box(2,82,216,38,'Voltage recovers','Check independent indicators of damage',teal,green)
box(232,82,216,38,'Drift persists after recovery','Compare with matched background wear',teal,green)
text(225,132,'Estimate irreversible loss separately for each mechanism.',8.55,'R',gray)
done(20)
# Fig. 22. Fixed demand, time-varying capacity. 4 separate illustrative instants.
start(171)
text(225,9,"Check cooling, water supply and compression separately. One shared service is shown below.",8.6,"B",ink)
c.translate(0,-18)
label(2,10,'(a) Derating away from the peak')
label(232,10,'(b) Derating at the peak')
for index,cap in enumerate([[1,.8,1,1],[1,1,.8,1]]):
    x=2+index*230
    for j,s in enumerate(['Instant','Demand','Capacity','Ratio']):
        y=31+18*j
        text(x,y,s,8.7,'B' if j==0 else 'R',gray,'l')
        for k,dem in enumerate([.3,.4,.9,.5]):
            col=x+69+41*k
            ratio=dem/cap[k]
            v=[str(k+1),f'{dem:.1f}',f'{cap[k]:.1f}',f'{ratio:.3f}'.rstrip('0').rstrip('.')][j]
            rect(col-19,y-8,38,16,(orange if ratio>1 else green) if j==3 else pale if j==0 else wash)
            text(col,y,v,8.65,'B' if j==3 else 'R',red if j==3 and ratio>1 else ink)
    text(x+104,112,'Cp = 0.90' if index==0 else 'Cp = 1.125',10.25,'B',teal if index==0 else red)
line(129,'Illustrative demand and capacity in units of nominal capacity. The same 20% derating moves in time.')
done(22)
# Fig. 24. PEM fleet, Table 2 of [115], calculations from unrounded annual totals.
start(155)
label(2,10,'PEM fleet in a dispatch model [115]',420)
text(448,10,'556 stacks   |   250 MW',8.9,'B',gray,'r')
for i,(st,h2,cost) in enumerate([('Vdeg-MP',24357905,6076043),('Equal',24355519,6980774),('ADB',23621650,5046533)]):
    y=53+i*26
    text(2,y,st,9,'B',ink,'l')
    for x,v,span,color in [(82,h2/1e6,25,navy),(278,cost/1e6,7.5,teal)]:
        rect(x,y-5.5,130,11,wash);rect(x,y-5.5,130*v/span,11,color)
        text(x+168,y,f'{v:.3f}',8.75,'B',ink,'r')
text(82,31,'Hydrogen (million kg/year)',8.9,'B',navy,'l')
text(278,31,'Replacement (million €/year)',8.9,'B',teal,'l')
line(128,'ADB lowers the replacement annuity but also reduces output relative to Vdeg-MP.')
done(24)

