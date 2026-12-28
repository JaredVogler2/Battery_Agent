from pathlib import Path
import csv
from pypdf import PdfWriter,PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
for name,font in (('book','DejaVuSans'),('strong','DejaVuSans-Bold'),('display','DejaVuSerif')):
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+font+'.ttf'))
w,h=A4

ink,muted,sea,amber,pale=map(HexColor,['#152E44','#465F72','#086563','#AA4F20','#D6E2E6'])
def label(x,y,s,n=10,k=ink,face='book',align='left'):
    span=pdfmetrics.stringWidth(s,face,n)
    assert span<=w-2*42 and (align!='left' or x+span<w-40),s
    c.setFillColor(k)
    c.setFont(face,n)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,h-y,s)
def line(x,y,X,Y,k=pale,size=1):
    c.setLineWidth(size)
    c.setStrokeColor(k)
    c.line(x,h-y,X,h-Y)
from math import pi, sqrt, exp, fsum, ceil, log10
c=canvas.Canvas('cover.pdf',pagesize=A4)
label(48,47,'BATTERY AGENT     /     MEASUREMENT STUDIES',10,sea,'strong')
label(w-48,47,'28 DEC 2026',10,ink,'strong','right')
line(48,61,w-48,61,ink,.7)
label(48,113,'When does a fifth',32,ink,'display')
label(48,152,'measurement matter?',32,ink,'display')
for i,s in enumerate(['An uncertain start can change how many observations distinguish two',
    'ideal diffusion models. In one example the best four readings tolerate',
    'errors up to a boundary of 0.55382% of the step. Five push that limit',
    'to 0.55490%. The mathematical difference is strict and small.']):
    label(48,196+i*18,s,12,ink)
line(48,272,w-48,272)
label(48,305,'The five times a competing fit reaches its limit',14,ink,'strong')
label(48,326,'Mixture minus shifted homogeneous fit, as a percent of the full step',10,muted)
def uptake(t):
    if t<.01: return 6*sqrt(t/pi)-3*t
    return 1-6/pi**2*fsum(exp(-pi*pi*t*n*n)/(n*n) for n in range(1,40))
with open('../../check/projects/charging/results/uptake_five.csv') as stream:
    row=next(csv.DictReader(stream))
o,g,r,b=[float(row[n]) for n in ('offset','gain','rate','age')]
def res(t):
    return 100*((uptake((t+.0002)/.5)+uptake((t+.0002)/1.5))/2-o-g*uptake((t+b)*r))
X=lambda t:105+425*log10(1+1e5*t)/log10(100001)
Y=lambda a:447-75*a
for v in (-1.10979662,0,1.10979662):
    y=Y(v)
    line(100,y,538,y,pale,1.)
    label(90,y+4,(f'{v:+.2f}' if v else '0'),9.5,muted,'book','right')
for t,s in [(0,'0'),(1e-4,'0.0001'),(.001,'0.001'),(.01,'0.01'),(.1,'0.1'),(1,'1')]:
    x=X(t)
    line(x,352,x,544,pale,.6)
    label(x,562,s,9,muted,'book','center')
coords=[]
for i in range(800):
    t=(100001**(i/799)-1)/1e5
    coords.append((X(t),Y(res(t))))
for (x,y),(u,v) in zip(coords,coords[1:]):
    line(x,y,u,v,sea,1.8)
for i,t in enumerate([0,.00096567508829,.04888441442664,.23789291164006,1],1):
    x,y=X(t),Y(res(t))
    assert abs(abs(res(t))-1.10979662)<1e-6
    c.setFillColor(amber)
    c.circle(x,h-y,4.5,fill=1,stroke=0)
    label(x+(-10 if i==5 else 10),y+(-6 if i%2 else 13),str(i),10,amber,'strong','center')
label(48,589,'Normalized clock time. The axis expands early readings using log(1 + 100,000 t).',10,muted)
label(48,612,'Each model can be off by half the gap. At 0.554% error the five marked readings',10,ink)
label(48,627,'rule out a common trace. Section 5 proves that every four-reading schedule can fail.',10,ink)
line(48,655,w-48,655)
root='https://github.com/JaredVogler2/Battery_Agent/blob/'+Path('../../revision.txt').read_text().strip()
for i,(page,title,url) in enumerate([(2,'Uncertain start times and diffusion','uptake-onset'),
(8,'Comparing efficiency at equal delivered energy','output-match'),
(12,'How sodium additive mass changes estimated gains','sodium-throughput')]):
    label(48,688+30*i,str(page).zfill(2),11,amber,'strong')
    label(85,688+30*i,title,11.6,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(44,h-696-i*30,530,h-674-i*30),relative=0)
line(48,774,w-48,774,ink,.7)
label(48,799,'Working papers     /     54a0ec2c     /     Read the publication assessment',9,sea)
c.linkURL(root+'/research/publication-review.md',(40,20,545,55),relative=0)
c.showPage()
c.save()
writer=PdfWriter()
writer.append('cover.pdf')
writer.append('body.pdf')
writer.add_metadata({'/Title':'When does a fifth measurement matter?','/Subject':'Battery Agent research papers, 28 December 2026'})
for i,n in [(0,'Overview'),(1,'When can five measurements distinguish diffusion models better than any four?'),(7,'Efficiency at equal energy'),(11,'Sodium additive mass')]:
    writer.add_outline_item(n,i)
assert len(writer.pages)==14
writer.write('../../output/pdf/measurement-studies.pdf')
