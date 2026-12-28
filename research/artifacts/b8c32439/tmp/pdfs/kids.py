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
c.setTitle('What changes in the cold?')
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
    label(48,810,more+'     /     b8c32439',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','What changes in the cold?','A battery’s voltage dips when you ask it to power something. How far?')
block(181,'01','Two pulls on the same battery','WHAT THE RECORDS SHOW',[
    'Imagine a toy car cruising, then racing uphill. The motor pulls more',
    'electric current uphill. We measure that pull in amps. Scientists tried',
    'two pulls on sodium-ion batteries at 10 °C (50 °F). We checked how',
    'far the voltage dipped after just one tenth of a second.'], 'impedance-pulses')
line(48,283,w-48,283)
block(325,'02','A smaller dip for each amp','WHAT SURPRISED US',[
    'The big pull used about ten times as many amps. The total voltage',
    'dip could still be bigger. But divide each dip by the number of amps,',
    'and the big pull had a smaller dip per amp in all 44 comparisons.',
    'These came from five batteries tested at different charge levels.'], 'pulse-kinetics')
label(100,444,'Could a simple rule explain it?',11.5,ink,'strong')
label(100,465,'Suppose twice the amps always meant twice the dip. Our test allowed',10.7)
label(100,481,'for a slow start and a tiny error of 1 millivolt per dip.',10.7)
for j,(name,n) in enumerate([('CY',22),('HAKADI',21)]):
    y=506+j*27
    label(100,y,name,10,muted,'strong')
    for i in range(22):
        x=185+12.6*i
        c.setFillColor(sea if i<n else amber)
        if i<n:c.circle(x,h-y+3,4.3,fill=1,stroke=0)
        else:c.rect(x-4,h-y-1,8,8,fill=1,stroke=0)
    label(530,y,str(n)+' of 22',10.7,ink,'strong','right')
label(100,562,'43 circles',10.5,sea,'strong')
label(178,562,'The simple rule fell short in these comparisons.',10.5)
label(100,581,'1 square',10.5,amber,'strong')
label(178,581,'The test could not tell us either way.',10.5)
label(100,603,'At 5 millivolts, all 44 were unclear. We don’t know the actual error.',10,muted)
line(48,622,w-48,622)
block(662,'03','Where does the dip come from?','WHAT WE CAN TEST NEXT',[
    'Chemical reactions inside a battery can change how it responds.',
    'Our math puts a minimum on the part they would have to play if',
    'our model fits. Other causes are possible. We need to try fresh',
    'batteries with clocks that track the pull and the dip together.'], 'pulse-kinetics')
bottom('We used battery tests shared by Mathias Rehm and his team.','Tap the headings for the calculations and the original study')
c.save()
