"""Stand-alone analytical plots for Section 3.5. Dimensions are in printer points."""
from io import BytesIO
from pathlib import Path
from math import pi, log, exp, cos, radians
from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
import pypdfium2 as pdfium

from plot_support import HERE as SOURCE_DIR, OUTPUT, RESULTS, INPUTS, read_table
ROOT = OUTPUT
W,H=450,177
INK='#192f40'
GREY='#546778'
GRID='#d1dce0'
BLUE='#194e79'
GREEN='#007c78'
ORANGE='#b24d27'
WHITE='#ffffff'

def text(x,y,txt,size=8.0,color=INK,face='R',align='center',ang=0):
    c.saveState()
    c.setFillColor(HexColor(color))
    c.setFont(face,size)
    c.translate(x,y)
    if ang: c.rotate(ang)
    wid=metrics.stringWidth(txt,face,size)
    xmin={'left':0,'center':-wid/2,'right':-wid}[align]
    if not ang:
        assert x+xmin>=0 and x+xmin+wid<W+0.1, (txt,x+xmin,x+xmin+wid)
    c.drawString(xmin,0,txt)
    c.restoreState()

def line(x1,y1,x2,y2,color=INK,width=.55,style=None):
    c.saveState()
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    if style: c.setDash(style,0)
    c.line(x1,y1,x2,y2)
    c.restoreState()

def dot(x,y,color,size=2.35):
    c.setFillColor(HexColor(color))
    c.setStrokeColor(HexColor(WHITE))
    c.setLineWidth(.65)
    c.circle(x,y,size,stroke=1,fill=1)

ALT=[4,2]
def legend(x,y,caption,col,dash=None):
    line(x,y+2.3,x+16,y+2.3,col,1.32,dash)
    text(x+19,y,caption,7.8,INK,align='left')

class Axis:
    def __init__(self,n,title,xlim,ylim,xticks,yticks,xlab,ylab,border,logarithmic=False):
        self.left=35+225*n
        self.right=self.left+179
        self.bottom=32
        self.top=138
        self.logarithmic=logarithmic
        self.xlim=xlim
        self.ylim=ylim
        L,R,B,T=self.left,self.right,self.bottom,self.top
        text(L-30,165,'(a)' if n==0 else '(b)',9.6,INK,'B','left')
        text(L-13,165,title,9.6,INK,'B','left')
        for i in yticks:
            pos=self.y(i)
            if i!=ylim[0] and i!=border: line(L,pos,R,pos,GRID,.35)
            line(L-2.8,pos,L,pos)
            label=f'{i:g}' if logarithmic else f'{i:.1f}'
            if i==0: label='0'
            text(L-4.4,pos-2.7,label.replace('-','−'),7.55,INK,'R','right')
        for i in xticks:
            pos=self.x(i)
            line(pos,B-2.8,pos,B)
            text(pos,B-11.4,f'{i:g}',7.55)
        line(L,B,L,T)
        line(L,B,R,B)
        if border is not None:line(L,self.y(border),R,self.y(border),GREY,.8,[2.7,2])
        if xlab:
            text((R+L)/2,5,xlab,8.3)
        else:
            runs=[('Command center, ',8.3,5,'R'),('P',8.3,5,'I'),('0',6.4,3.3,'R'),(' (kW)',8.3,5,'R')]
            x=(L+R-sum(metrics.stringWidth(t,st,z) for t,z,y,st in runs))/2
            for t,z,y,st in runs:
                text(x,y,t,z,INK,st,'left')
                x+=metrics.stringWidth(t,st,z)
        text(L-26.4,(T+B)/2,ylab,8.3,ang=90)

    def scale(self,x,a,b):
        return log(x/a)/log(b/a) if self.logarithmic else (x-a)/(b-a)
    def x(self,t): return self.left+(self.right-self.left)*self.scale(t,*self.xlim)
    def y(self,t): return self.bottom+(self.top-self.bottom)*self.scale(t,*self.ylim)
    def curve(self,fn,col,dash=None):
        path=c.beginPath()
        for j in range(1001):
            xx=self.xlim[0]+(self.xlim[1]-self.xlim[0])*j/1000
            yy=fn(xx)
            assert self.ylim[0]-1.e-8<=yy<=self.ylim[1]+1.e-8
            (path.moveTo if j==0 else path.lineTo)(self.x(xx),self.y(yy))
        c.saveState()
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(1.35)
        c.setLineJoin(1)
        if dash: c.setDash(dash,0)
        c.drawPath(path)
        c.restoreState()
    def guide(self,x,y):
        line(self.x(x),self.bottom,self.x(x),self.y(y),GREY,.52,[1.2,1.6])

def draw6():
    a=Axis(0,'Ramp demand at two amplitudes',(.2,4),(.1,16),
           [.2,.5,1,2,4],[.1,.2,.5,1,2,5,10],'Timescale ratio, Ro','Required ramp / limit',1,True)
    legend(a.left+2,149,'A = 0.10 kW',BLUE)
    legend(a.left+91,149,'A = 0.50 kW',ORANGE,ALT)
    a.guide(1,3.5)
    for amp,col,dash in [(.1,BLUE,None),(.5,ORANGE,ALT)]:
        f=lambda ro:2*pi*amp/(60*ro*.020)
        a.curve(f,col,dash)
        dot(a.x(1),a.y(f(1)),col)
        text(a.x(1)+5,a.y(f(1))+1.7,f'{f(1):.3f}',7.7,col,'B','left')
    b=Axis(1,'Margin across the production range',(0,10),(-.5,.4),
           [0,2,4,6,8,10],[-.4,-.2,0,.2,.4],None,'Safety margin, Sa',0)
    legend(b.left+2,149,'A = 0 kW',BLUE)
    legend(b.left+91,149,'A = 0.50 kW',ORANGE,ALT)
    for amp,col,dash in [(0,BLUE,None),(.5,ORANGE,ALT)]:
        b.curve(lambda x:min(x-amp-4,10-x-amp)/10,col,dash)
    for x in [4.5,9.5]:
        dot(b.x(x),b.y(0),ORANGE)
        text(b.x(x),b.y(0)-14,f'{x:g}',7.5,ORANGE,'B')

def draw7():
    a=Axis(0,'Exposure budget per added event',(100,300),(.3,1.05),
           [100,150,200,250,300],[.4,.6,.8,1.0],'Additional events, N','Max. share of residual budget (%)',None)
    line(a.left+2,151.3,a.left+18,151.3,GREEN,1.32)
    text(a.left+21,149,'Equal event weights, 100/N',7.8,INK,'R','left')
    f=lambda n:100/n
    for x in [127,253]:
        a.guide(x,f(x))
    a.curve(f,GREEN)
    for x in [127,253]:
        dot(a.x(x),a.y(f(x)),GREEN)
        text(a.x(x)+5 if x==127 else a.x(x)+5,a.y(f(x))+3.5 if x==127 else a.y(f(x))+13,
             f'{x}, {f(x):.3f}%',7.7,GREEN,'B','left' if x==127 else 'center')
    b=Axis(1,'Coincidence of shared loads',(0,180),(.75,1.38),
           [0,30,60,90,120,150,180],[.8,.9,1,1.1,1.2,1.3],'Phase difference (degrees)','Peak coupling, Cp',1)
    legend(b.left+2,149,'c = 1.00',BLUE)
    legend(b.left+91,149,'c = 0.90',ORANGE,ALT)
    b.guide(120,1)
    for cr,col,dash in [(1,BLUE,None),(.9,ORANGE,ALT)]:
        b.curve(lambda x:(.8+.4*cos(radians(x)/2))/cr,col,dash)
    dot(b.x(120),b.y(1),BLUE)
    text(b.x(120)-5,b.y(1)-11,'120°',7.7,BLUE,'B','right')

for num,fn in [(6,draw6),(7,draw7)]:
    buf=BytesIO()
    c=canvas.Canvas(buf,pagesize=(W,H))
    c.setFillColor(HexColor(WHITE)); c.rect(0,0,W,H,stroke=0,fill=1)
    fn()
    c.showPage()
    c.save()
    pdf=pdfium.PdfDocument(buf.getvalue())
    page=pdf[0]
    for scale, tag in [(8, '')]:
        bitmap=page.render(scale=scale)
        bitmap.to_pil().save(ROOT/f'fig{num}{tag}.png',dpi=(scale*72,scale*72))
        bitmap.close()
    page.close()
    pdf.close()
