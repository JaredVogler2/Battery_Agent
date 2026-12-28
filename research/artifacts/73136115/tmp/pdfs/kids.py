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
c.setTitle('A puzzle in a blue grain')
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
    label(48,810,more+'     /     73136115',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','A puzzle in a blue grain','How can two very different answers make the same light show?')
block(181,'01','Watch one tiny grain','WHAT SCIENTISTS SAW',[
    'Scientists shone light on a blue grain of battery material. As charge',
    'moved in and out, the light bouncing back grew brighter and dimmer.',
    'After drying, the grain responded about 3½ times faster. How much',
    'easier was it for electricity to get through?'], 'contact-provenance')
line(48,283,w-48,283)
block(325,'02','Two answers tie','WHAT THE MATH SHOWS',[
    'Imagine two toy sponges that soak up water at different speeds.',
    'A grain can have fast and slow ways of storing charge, too. That',
    'lets two models tell different stories about how much resistance',
    'fell, yet predict the very same change in timing at two beats.'], 'contact-identification')
label(100,441,'Predicted shift in the light’s timing after drying',10.7,ink,'strong')
label(100,468,'Resistance fell by',10,muted)
label(320,468,'5 times',11,sea,'strong','center')
label(460,468,'20 times',11,amber,'strong','center')
for j,(t,f) in enumerate([('One beat every 5 seconds',.2),('One beat every 2½ seconds',.4)]):
    with open('../../check/projects/charging/results/contact_matching_phase.csv') as src:
        phase=next(float(r['paired_deg']) for r in csv.DictReader(src) if r['test']=='two' and float(r['Hz'])==f)
    shift=phase/360/f
    y=499+j*47
    label(100,y,t,10.5)
    for x,col in [(320,sea),(460,amber)]:
        label(x,y-1,f'{shift:.3f} s',11,col,'strong','center')
        line(x-53,y+10,x+53,y+10,pale,6)
        line(x-53,y+10,x-53+106*shift/.30,y+10,col,6)
label(100,586,'Both models also match all 32 brightness readings within 5% of the',10.6)
label(100,602,'biggest change on each side of the test. We chose that allowance.',10.6)
line(48,622,w-48,622)
block(662,'03','How to test the bigger answer','WHAT TO MEASURE NEXT',[
    'Try very slow and very fast electrical beats. In our model, the',
    '20-fold answer needs the grain to hold over 7 times as much',
    'charge per volt at the slow end. A smaller difference would be a',
    'clue against that answer. We still need the electrical test.'], 'contact-identification')
bottom('This tells us how to check a claim about one grain.','Tap each heading for the math and the original study by Niu and colleagues')
c.save()
