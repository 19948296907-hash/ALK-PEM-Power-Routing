"""Original Section 5 diagrams, in print points. Run with Python 3.10 or newer.

Requires reportlab, pypdfium2, Pillow and Arial regular/bold font files.
The shared font loader also supports Liberation Sans.
The numerical examples below are constructed illustrations. No experimental
data, published figures, digitized curves or external artwork are used.
"""
from pathlib import Path
from math import atan2, cos, sin
from io import BytesIO
import os

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as metrics
import pypdfium2 as pdf

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
OUT = OUTPUT

WIDTH = 6.18 * 72
ink, navy, teal, rust, gray = '#152F42', '#184F79', '#007976', '#AA481F', '#405B6C'
fog, mint, pale, light, peach, white = '#F1F5F8', '#E6F4F1', '#E6F0F8', '#BBCDD6', '#FCF0E9', '#FFFFFF'


class Plot:
    def __init__(self, height):
        self.h = height
        self.mem = BytesIO()
        self.c = canvas.Canvas(self.mem, pagesize=(WIDTH, height), invariant=1)
        self.c.setTitle('Power allocation and operating modes')
        self.c.setAuthor('Authors')

    def save(self, number):
        self.c.showPage()
        self.c.save()
        payload = self.mem.getvalue()
        doc = pdf.PdfDocument(payload)
        page = doc[0]
        for scale, suffix in [(8, '')]:
            bmp = page.render(scale=scale)
            image = bmp.to_pil()
            dpi = round(72 * scale)
            image.save(OUT / f'fig{number}{suffix}.png', dpi=(dpi, dpi))
            bmp.close()
        page.close()
        doc.close()

    def label(self, x, y, s, size=8.6, font='R', color=ink, align='c', space=WIDTH):
        s = str(s)
        w = metrics.stringWidth(s, font, size)
        x -= w * {'c': .5, 'r': 1, 'l': 0}[align]
        assert x >= 0 and x+w <= WIDTH and w <= space and size/2 < y < self.h-size/2, (s, w, space, x, y)
        self.c.setFont(font, size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(x, self.h - y - .345*size, s)

    def box(self, x, y, w, h, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, self.h - y - h, w, h, fill=1, stroke=0)

    def poly(self, pts, color):
        p = self.c.beginPath()
        p.moveTo(pts[0][0], self.h-pts[0][1])
        for x, y in pts[1:]:
            p.lineTo(x, self.h-y)
        p.close()
        self.c.setFillColor(HexColor(color))
        self.c.drawPath(p, fill=1, stroke=0)

    def line(self, pts, color=gray, w=.75, dash=False, arrow=False):
        self.c.saveState()
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(w)
        if dash:
            self.c.setDash([2.3, 1.9])
        p = self.c.beginPath()
        p.moveTo(pts[0][0], self.h-pts[0][1])
        for x, y in pts[1:]:
            p.lineTo(x, self.h-y)
        self.c.drawPath(p, fill=0, stroke=1)
        self.c.restoreState()
        if arrow:
            (a,b), (x,y) = pts[-2:]
            t = atan2(y-b, x-a)
            self.poly([(x,y)]+[(x-4.8*cos(t+k),y-4.8*sin(t+k)) for k in (.47,-.47)],color)

    def dot(self, x, y, r=2.3, color=navy):
        self.c.setFillColor(HexColor(color))
        self.c.circle(x, self.h-y, r, fill=1, stroke=0)

    def key(self, x, y, name, color):
        self.box(x, y-3, 8, 6, color)
        self.label(x+11, y, name, 8.35, 'R', ink, 'l')

    def block(self, x, y, w, h, title, body, color=navy, bg=pale):
        self.box(x,y,w,h,bg)
        yy = y+h/2-5.5*len(body)
        self.label(x+w/2,yy,title,9.1,'B',color,space=w-3)
        for j,desc in enumerate(body):
            self.label(x+w/2, yy+(j+1)*11,desc,8.3,'R',ink,space=w-3)


def starts():
    d = Plot(119)
    for x, s in [(40,'Initial mode'), (162,'Start sequence'), (291,'Readiness'), (400,'Next mode')]:
        d.label(x,8,s,9.0,'B',gray)
    d.line([(3,17),(442,17)],light)
    for y, initial, cond, title, body in [
        (24,'Idle','Cooled stack','Cold start','Heat and pressurize'),
        (64,'Standby','Heat retained','Hot start','Check retained conditions')]:
        d.block(3,y,74,32,initial,[cond],ink,fog)
        d.line([(77,y+16),(94,y+16)],navy,1,arrow=True)
        d.block(95,y,134,32,title,[body])
        d.line([(229,y+16),(245,y+16)],navy,1,arrow=True)
    d.block(246,24,90,72,'Ready to run?', ['Check permissives','and recovery','requirements.'],ink,fog)
    d.line([(336,60),(357,60)],teal,1.2,arrow=True)
    d.label(347,51,'Yes',8,'B',teal)
    d.block(358,40,84,40,'Production',['Check both','power margins.'],teal,mint)
    d.line([(291,96),(291,109),(279,109)],rust,1,arrow=True)
    d.label(274,109,'If conditions fail, withhold the production command.',8.55,'B',rust,'r')
    d.save(9)


def buffering():
    # Positive step dP. PEM takes the first half of a linear increase,
    # ALK the second half. The supercapacitor accepts the residual.
    d = Plot(155)
    d.label(3,8,'(a) Share of the power step (%)',9.6,'B',ink,'l')
    d.label(232,8,'(b) Energy stored as a fraction of ΔP × T',9.55,'B',ink,'l')
    d.label(117,25,'PEM ramps first. ALK follows at t = T/2.',8.45,'R',gray)
    d.label(339,25,'Illustrative lossless response',8.45,'R',gray)
    bottom, height, width = 120, 82, 187
    for left, ticks in [(24, [0,50,100]), (251, [0,0.25,0.50])]:
        for j, t in enumerate(ticks):
            y = bottom - height*j/2
            d.line([(left,y),(left+width,y)],light,.6)
            d.label(left-5,y,t if left==24 or t==0 else f'{t:.2f}',8.15,'R',gray,'r')
        for j,t in enumerate([0,'0.5',1]):
            x = left+width*j/2
            d.line([(x,bottom),(x,bottom+3)],gray,.65)
            d.label(x,bottom+10,t,8.3,'R',gray)
        d.label(left+width/2,146,'Elapsed time / ramp duration, t/T',8.5)
    a,b,c = 24, 24+width/2,24+width
    d.poly([(a,38),(a,120),(c,38)],rust)
    d.poly([(a,120),(b,79),(c,79),(c,120)],teal)
    d.poly([(b,79),(c,38),(c,79)],navy)
    d.line([(a,120),(c,38)],white,1)
    d.line([(b,79),(c,79)],white,1)
    d.label(166,99,'PEM',8.8,'B',white)
    d.label(188,65,'ALK',8.8,'B',white)
    d.label(74,55,'Supercapacitor',8.4,'B',white)
    f=lambda u: u-.5*u*u
    xy=lambda u: (251+width*u,120-2*height*f(u))
    pts = [xy(i/100) for i in range(101)]
    d.poly(pts+[(438,120)],peach)
    d.line(pts,rust,1.65)
    d.line([xy(.5),(251+width*.5,120)],rust,.7,dash=True)
    for u in (0,.5,1):
        d.dot(*xy(u),2.35,rust)
    d.label(352,72,'0.375',8.5,'B',rust,'l')
    d.label(437,52,'0.50 at T',8.5,'B',rust,'r')
    d.label(390,96,'Energy at T',8.3,'R',ink)
    d.label(390,108,'ΔP × T / 2',8.8,'B',rust)
    for x in [24,251]:
        d.line([(x,38),(x,120),(x+width,120)],gray,.7)
    d.save(11)


def wind_balance():
    # Positive contributions offset a step loss in wind generation.
    d = Plot(144)
    d.label(4,8,'Change in net power supply (MW)',9.6,'B',ink,'l')
    d.label(441,8,'Illustrative islanded wind system',8.75,'R',gray,'r')
    base,step = 26,7.2
    for t in (0,-5,-10):
        y=base-step*t
        d.line([(24,y),(441,y)],gray if not t else light,.8 if not t else .55)
        d.label(19,y,str(t).replace('-','−'),8.3,'R',gray,'r')
    vals = [-10,3,4,2]
    names = ['Wind loss','Storage discharge','PEM load cut','ALK load cut','Residual deficit']
    residual=sum(vals)
    prev=0
    for i,v in enumerate(vals+[residual]):
        x=64+84*i
        if i==4: prev=0
        y0=base-step*prev
        y1=base-step*(prev+v)
        col=rust if v<0 else (navy if i==1 else teal)
        d.box(x-25,min(y0,y1),50,abs(y1-y0),col)
        if i<4:
            d.line([(x+25,y1),(x+59,y1)],gray,.75,dash=True)
        d.label(x,(y0+y1)/2 if i<4 else y1+10,f'{v:+d}'.replace('-','−'),9.0,'B',white if i<4 else rust)
        d.label(x,111,names[i],8.35,'B',ink,space=83)
        prev+=v
    d.line([(3,122),(442,122)],light)
    d.label(222.5,134,'Storage and load reductions cover 9 MW of the 10 MW loss. Another 1 MW is needed.',8.65,'B',ink)
    d.save(12)


def rotation():
    d=Plot(142)
    d.key(4,8,'Producing',navy)
    d.key(68,8,'Off',pale)
    d.box(102,4,8,8,navy)
    d.dot(106,8,2.1,white)
    d.label(114,8,'Start',8.35,'R',ink,'l')
    d.label(441,8,'Illustrative schedule with two stacks on each hour',8.45,'R',gray,'r')
    d.line([(222.5,20),(222.5,138)],light,.7)
    for k, mode in enumerate(['(a) Fixed priority','(b) Rotating pairs']):
        x=4+225*k
        d.label(x,26,mode,9.65,'B',ink,'l')
        d.label(x+143,26,'Hours 1–8',8.3,'R',gray,'r')
        d.label(x,43,'Stack',8.25,'B',gray,'l')
        for j in range(8): d.label(x+35.5+15*j,43,j+1,8.3,'R',gray)
        d.label(x+163,43,'On (h)',8.05,'B',gray)
        d.label(x+197,43,'Starts',8.05,'B',gray)
        stacks=[[int(i//2==(j//2%2 if k else 0)) for j in range(8)] for i in range(4)]
        assert all(sum(col)==2 for col in zip(*stacks))
        h_total=starts_total=0
        for i,row in enumerate(stacks):
            y=59+15*i
            d.label(x+11,y,'ABCD'[i],8.75,'B',ink)
            count=0
            for j, on in enumerate(row):
                d.box(x+28+j*15,y-6.8,14,13.6,navy if on else pale)
                if on and (not j or not row[j-1]):
                    d.dot(x+35+j*15,y,2.5,white)
                    count+=1
            d.label(x+163,y,sum(row),8.65,'B',navy)
            d.label(x+197,y,count,8.65,'B',teal)
            h_total += sum(row)
            starts_total += count
        d.line([(x,116),(x+211,116)],light,.8)
        d.label(x,128,'Total',8.75,'B',ink,'l')
        d.label(x+163,128,h_total,9,'B',navy)
        d.label(x+197,128,starts_total,9,'B',teal)
        assert h_total==16 and starts_total==(2,8)[k]
    d.save(13)


def modes():
    d=Plot(121)
    d.label(3,8,'Illustrative mode sequence',9.5,'B',ink,'l')
    d.label(224,8,'Equal time intervals',8.75,'R',gray)
    d.label(419,8,'Changes',8.5,'B',gray)
    left=49
    interval=56
    for j in range(6):
        d.label(left+interval*(j+.5),24,j+1,8.5,'R',gray)
    d.line([(3,32),(442,32)],light)
    backgrounds={'Off':(fog,gray),'Production':(navy,white),'Standby':(mint,teal),'Overload':(peach,rust)}
    for i,(branch,periods) in enumerate([
        ('ALK',[('Off',1),('Production',1),('Standby',2),('Production',2)]),
        ('PEM',[('Off',1),('Production',1),('Overload',1),('Production',2),('Off',1)])]):
        y=51+31*i
        d.label(4,y,branch,9.3,'B',ink,'l')
        t=0
        for state,duration in periods:
            bg,fg=backgrounds[state]
            x=left+t*interval
            w=interval*duration
            d.box(x+.55,y-12,w-1.1,24,bg)
            d.label(x+w/2,y,state,8.45,'B',fg,space=w-3)
            t+=duration
        assert t==6
        d.label(419,y,len(periods)-1,9.7,'B',ink)
    for j in range(7):
        x=left+interval*j
        d.line([(x,32),(x,37)],light,.7)
        d.line([(x,64),(x,69)],light,.7)
    d.line([(3,101),(442,101)],light)
    d.label(222.5,112,'ALK returns to production from standby. PEM leaves overload without shutting down.',8.65,'R',ink)
    d.save(14)


def inventory():
    # Four six-hour periods. Totals are constructed for a simple lossless tank.
    renewable=[0,150,200,0]
    purchases=[50,0,0,0]
    specific=50
    delivery=2
    inventory=[1]
    for r,g in zip(renewable,purchases):
        inventory.append(inventory[-1]+(r+g)/specific-delivery)
    assert min(inventory)==0 and inventory[-1]==inventory[0]
    d=Plot(155)
    d.label(3,8,'(a) Electricity used per interval (kWh)',9.35,'B',ink,'l')
    d.label(232,8,'(b) Hydrogen in storage (kg)',9.35,'B',ink,'l')
    d.key(29,24,'Renewable supply',teal)
    d.key(132,24,'Grid purchase',rust)
    d.label(341,24,'Delivery of 2 kg per interval',8.55,'R',gray)
    base=113
    for x,vals in [(25,[0,100,200]),(249,[0,1,2,3])]:
        for j,t in enumerate(vals):
            y=base-j*72/(len(vals)-1)
            d.line([(x,y),(x+185,y)],light,.6)
            d.label(x-5,y,t,8.15,'R',gray,'r')
        d.line([(x,41),(x,base),(x+185,base)],gray,.7)
    for k,(r,g) in enumerate(zip(renewable,purchases)):
        x=25+(k+.5)*185/4
        d.label(x,123,f'{k*6:02d}–{(k+1)*6:02d}',8.25,'R',gray)
        if r: d.box(x-14,base-.36*r,28,.36*r,teal)
        if g: d.box(x-14,base-.36*(r+g),28,.36*g,rust)
        d.label(x,base-.36*(r+g)+(8.8 if r+g else -8),r+g,8.3,'B',white if r+g else gray)
    pts=[(249+j*185/4,base-24*v) for j,v in enumerate(inventory)]
    d.line(pts,navy,1.6)
    for j,(x,y) in enumerate(pts):
        d.dot(x,y,2.4,navy)
        d.label(x,123,f'{j*6:02d}',8.3,'R',gray)
    d.line([(4,134),(441,134)],light)
    d.label(222.5,145,'Illustrative day in six-hour intervals  •  50 kWh per kg of hydrogen  •  Initial and final stock of 1 kg',8.55,'B',ink)
    d.save(15)


if __name__ == '__main__':
    starts()
    buffering()
    wind_balance()
    rotation()
    modes()
    inventory()
