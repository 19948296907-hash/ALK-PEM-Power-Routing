"""Fig. 2. Run with Python 3, reportlab, pypdfium2, Pillow and Arial or Liberation Sans."""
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
start(207)
text(3,8,'a   Reported search and selection',10,'B',navy,'l')
text(447,8,'2000–2026   |   Update reported on 12 May 2026',8.55,'R',gray,'r')
for x,w,title,lines in [(2,130,'Identification',['Four databases and','citation tracking']),(160,132,'226 records',['After deduplication','and thematic merging']),(320,128,'117 references',['Submitted bibliography,','including background'])]:
    rect(x,21,w,47,pale)
    text(x+w/2,31,title,9.65,'B',navy)
    for j,t in enumerate(lines): text(x+w/2,46+11*j,t,8.75)
for x in [134,294]:path((x,44),(x+22,44),col=navy,arr=True,dash=True)
text(225,81,'Counts by database, screening stage and reason for exclusion are unavailable.',9,'R',ink)
path((2,94),(448,94),wt=.65,col=light)
text(3,108,'b   Check of the submitted bibliography',10,'B',teal,'l')
text(447,108,'Local Zotero records   |   18 December 2026',8.55,'R',gray,'r')
text(3,128,'117 of 117 DOIs matched',9.7,'B',teal,'l')
text(3,145,'115 titles with abstracts',8.9,'R',ink,'l')
text(3,158,'2 titles without abstracts',8.9,'R',ink,'l')
text(3,179,'Each block counts once per reference.',8.4,'R',gray,'l',164)
text(3,192,'A reference can match several blocks.',8.4,'R',gray,'l',164)
path((172,122),(172,197),col=light,wt=.65)
for j,(name,num) in enumerate([('System',68),('Operation',43),('Boundary',64),('All three blocks',14)]):
    y=128+j*20
    text(180,y,name,8.9,'B' if j==3 else 'R',teal if j==3 else ink,'l')
    rect(254,y-4.3,149,9,wash)
    rect(254,y-4.3,149*num/117,9,teal if j==3 else navy)
    text(448,y,f'{num} / 117',8.7,'B',teal if j==3 else navy,'r')
done(2)
