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
c.setTitle('How many peeks does it take?')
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
    label(48,810,more+'     /     acc24f14',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+('.md' if url.endswith('four') else '/README.md'),(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','How many peeks does it take?','When you turn a toy off, its battery voltage keeps changing for a while.')
block(183,'01','Play the guessing game','THE QUESTION',[
    'Imagine watching a ball slow down. You want to guess where it',
    'will be in one second. You can peek now and a few times before',
    'now. Would it help to see every moment in between?',
    'We asked that question about a battery’s voltage.'], 'rest-forecast')
line(48,280,w-48,280)
block(324,'02','The timing of a peek matters','WHAT WE PROVED IN A MATH MODEL',[
    'With two seconds of history, three well-timed peeks were almost',
    'as good as watching the whole time. Look back a little farther,',
    'and a fourth peek can help. Each dot below is one peek.'], 'rest-forecast/four')
def xpos(t):return 185+(t-1.7)*101
for y,pts,k,n in [(425,[2.33552,3.34819,4],sea,'3 peeks'),(461,[1.7,2.16396,3.2948,4],amber,'4 peeks')]:
    label(100,y+4,n,11,k,'strong')
    line(xpos(pts[0]),y,xpos(4),y,k,1.75)
    for j in range(10):
        line(xpos(4)+j*10,y,xpos(4)+j*10+4,y,muted,.7)
    c.setFillColor(k)
    for pt in pts:c.circle(xpos(pt),h-y,4,stroke=0,fill=1)
    label(xpos(5),y+5,'?',15,ink,'strong','center')
for v,n in [(1.7,'1.7 seconds'),(4,'Now (4 s)'),(5,'Guess (5 s)')]:
    label(xpos(v),487,n,9.5,muted,'book','center')
label(100,516,'The extra peek cut the biggest possible miss by about 6%.',11,ink,'strong')
label(100,534,'We assumed that every peek could be a tiny bit wrong.',10.8)
line(48,554,w-48,554)
block(600,'03','What did real batteries do?','WHAT WE SAW IN EARLIER EXPERIMENTS',[
    'A simple trick did well on three lithium batteries. Look at how',
    'much the voltage changed in the last nine-tenths of a second.',
    'Guess it will change about nine-tenths as much in the next second.',
    'We learned the trick on two batteries and checked it on the third.',
    'We took turns so each battery got to be the test once.'], 'rest-forecast')
label(100,724,'Four peeks beat three on lithium and did worse on one sodium cell.',10.7,sea,'strong')
bottom('We found a way to study batteries. Longer battery life is still unproven.','Data by Anselma and colleagues and Mönikes   /   See the paper for sources and test results')
c.save()

