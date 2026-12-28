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
c=canvas.Canvas('../../output/pdf/battery-discoveries.pdf',pagesize=A4)
c.setTitle('What does a battery remember?')
root='https://github.com/JaredVogler2/Battery_Agent/blob/'+Path('../../revision.txt').read_text().strip()
def top(page,title,sub):
    label(48,47,'BATTERY AGENT     /     SCIENCE NOTES',10,sea,'strong')
    label(w-48,47,'28 DEC 2026      •      '+page,10,ink,'strong','right')
    line(48,61,w-48,61,ink,.7)
    label(48,104,title,28,ink,'display')
    label(48,131,sub,11.7,muted)
def bottom(title,more):
    line(48,761,w-48,761,ink,.6)
    label(48,786,title,10.8,ink,'strong')
    label(48,810,more+'     /     5708e90d',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','What does a battery remember?','A battery can still be settling down when the next test starts.')
block(181,'01','A tug on a cold battery','THE EXPERIMENT',[
    'Imagine a toy car cruising, then speeding up. The motor asks for',
    'more electric current. Each time, the battery’s voltage dips. We used',
    'a team’s published tests to ask what happens when a cold battery',
    'has to supply three times the current after a long rest.'], 'pulse-history')
line(48,283,w-48,283)
block(325,'02','Three times the current','ONE BATTERY AT 10 °C  /  50 °F',[
    'A tenth of a second into the test, the first dip was 116 millivolts.',
    'A millivolt is one thousandth of a volt. If the dip tripled along with',
    'the current, we’d expect about 347 millivolts using the unrounded',
    'measurements. The actual dip grew less than that.'], 'pulse-history')
with open('../../check/projects/charging/results/pulse_history_primary.csv') as src:
    r=next(q for q in csv.DictReader(src) if q['pair']=='1-3' and q['cell']=='PJ002' and q['soc']=='30' and q['T']=='10')
a,b=map(float,(r['dip_low'],r['dip_high']))
for j,(t,v,k) in enumerate([('Small pull',a,muted),('If the dip tripled',3*a,amber),('Big pull',b,sea)]):
    y=450+39*j
    label(100,y,t,10.3,ink,'strong')
    line(223,y-4,223+.65*v,y-4,k,12)
    label(235+.65*v,y,f'{v:.0f} mV',10.5,k,'strong')
label(100,568,'Our more careful test also allowed for timing and measurement',10.5)
label(100,584,'errors. In 17 of 19 checks on five cold sodium-ion batteries, the',10.5)
label(100,600,'simplest electrical model still fell short.',10.5)
line(48,622,w-48,622)
block(662,'03','Check before the next pull','WHAT THE MATH ADDS',[
    'After a short rest, part of the dip might come from the last test.',
    'We found a way to use one extra voltage reading just before the',
    'pull to estimate how much. A new experiment should shuffle the',
    'order of the pulls to see if doing the biggest one last mattered.'], 'pulse-history')
bottom('These tests can’t tell us which chemical reaction caused the change.','Published data by Mathias Rehm and colleagues   /   Tap a heading for details')
c.save()
