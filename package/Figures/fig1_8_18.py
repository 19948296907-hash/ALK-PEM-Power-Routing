"""Original schematics for the ALK–PEM review. All coordinates in print points."""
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
        p[0].render(scale=mul).to_pil().save(root/f'fig{n}{suf}.png')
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
def node(x,y,w,h,title,sub=(),col=navy,bg=pale,sz=9.3,subsz=8.45):
    rect(x,y,w,h,bg)
    yy=y+h/2-5.65*len(sub)
    text(x+w/2,yy,title,sz,'B',col,maxw=w-3)
    for j,t in enumerate(sub):
        text(x+w/2,yy+12+j*10.6,t,subsz,maxw=w-3)

start(227)
text(4,8,'Review question',10,'B',navy,'l')
text(4,24,'Which constraints limit a proposed division of renewable power between ALK and PEM?',10.25,'B',ink,'l')
path((3,35),(447,35),col=navy,wt=1.15)
for x,t in [(4,'Criterion'),(60,'Evidence required'),(258,'Interpretation for a candidate schedule')]:
    text(x,45,t,8.9,'B',gray,'l')
for i,(term,inp,output) in enumerate([
 ('Ro','Fluctuation period and recovery time','Check ramp and tracking error separately.'),
 ('Sa','Production limits and largest excursions','Find the smaller of the two power margins.'),
 ('Ex','Prior damage, event weights and allowance','Estimate the fraction of the budget used.'),
 ('Cp','Simultaneous demand and available capacity','Find the peak ratio for each shared service.')]):
    y=64+21*i
    rect(3,y-10,444,20.2,wash if not i%2 else white)
    text(8,y,term,10,'B',navy,'l')
    text(60,y,inp,8.55,'R',ink,'l',195)
    text(258,y,output,8.55,'R',ink,'l',188)
path((3,138),(447,138),col=light,wt=.85)
for x in (112,338):path((x,140),(x,152),col=gray,arr=True)
node(3,153,218,49,'Architecture and control  (Sections 4–6)',
     ['Identify shared limits, screen schedules','and update the state after each decision.'],navy,pale)
node(229,153,218,49,'Hourly comparison  (Section 7)',
     ['Compare power commands and starts across','15 cities using three allocation rules.'],teal,green)
text(225,217,'Tests in Section 8     Gas purity, damage per event and the effect of coincident loads',8.9,'B',ink)
done(1)

start(200)
for j,(heading,subtitle) in enumerate([('(a) Separate branches','Local power interfaces'),('(b) Shared DC bus','Electrical coupling'),('(c) Shared cooling','Auxiliary coupling')]):
    left=151*j+1
    m=left+73
    text(m,9,heading,9.9,'B',ink,maxw=144)
    text(m,23,subtitle,8.7,'R',gray)
    if j: path((left-3,2),(left-3,175),col=light,wt=.65)
    if j==1: node(m-38,36,76,19,'Power input',col=navy,bg=pale,sz=8.7)
    else: node(m-64,36,128,19,'Available power',col=navy,bg=pale,sz=8.7)
    if j==1:
        path((m,55),(m,65),col=navy)
        path((m-56,65),(m+56,65),col=navy,wt=2.4)
    for s in [-1,1]:
        a=m+s*34
        path((a,65 if j==1 else 55),(a,77),col=navy,arr=True)
        node(a-30,78,60,17,'Converter',col=navy,bg=pale,sz=8.1)
        path((a,95),(a,106),col=navy,arr=True)
        node(a-30,107,60,19,'ALK' if s<0 else 'PEM',col=white,bg=navy,sz=9.35)
        path((a,126),(a,139),col=teal,arr=True)
        if j!=2:node(a-30,140,60,18,'Cooling',col=teal,bg=green,sz=8.35)
    if j==2:node(m-64,140,128,18,'Common cooling loop',col=teal,bg=green,sz=8.55)
    text(m,171,['Check each branch','Check the bus balance','Check peak joint demand'][j],8.7,'B',ink)
path((3,182),(447,182),col=light,wt=.7)
text(225,192,'Hydrogen storage, compression and delivery limits can apply to all three arrangements.',8.7,'R',gray)
done(8)

start(221)
node(5,4,202,40,'State estimation',['Power, mode, gas analysis, inventories','and equipment availability'],navy,pale)
node(244,4,201,40,'Forecasts and plant model',['Renewable supply, hydrogen demand,','transition rules and equipment limits'],navy,pale)
for x in [106,344]:path((x,44),(x,57),arr=True)
rect(29,58,392,84,wash,light)
text(225,70,'Supervisory model predictive control',10,'B',navy)
path((40,80),(410,80),col=light,wt=.6)
for i,(a,btxt) in enumerate([
 ('Predict','Power, mode and inventory trajectories over the horizon'),
 ('Screen','Ramp and tracking limits, Sa, Ex and Cp, with missing inputs flagged'),
 ('Optimize','Cost or curtailment subject to balances, modes and plant limits')]):
    text(42,92+18*i,a,8.9,'B',navy,'l')
    text(107,92+18*i,btxt,8.6,'R',ink,'l',306)
path((163,142),(163,169),arr=True)
text(172,155,'First admissible action',8.35,'R',navy,'l')
node(29,170,268,37,'Local controllers and plant',['Apply commands and record the realized events.'],teal,green)
node(328,170,117,37,'Independent trips',['Override commands'],red,orange,8.8,8.1)
path((328,188),(298,188),col=red,arr=True,wt=1.45)
path((29,188),(10,188),(10,51),(38,51),(38,44),col=teal,arr=True,wt=1.3)
text(225,216,'Feedback updates the observed state and past damage before the next prediction.',8.55,'R',gray)
done(18)
