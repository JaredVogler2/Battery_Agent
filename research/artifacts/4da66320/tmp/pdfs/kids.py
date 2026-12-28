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
c.setTitle('When does a fifth look help?')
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
    label(48,810,more+'     /     4da66320',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','When does a fifth look help?','Three clues about testing batteries, from tiny grains to whole cells.')
block(181,'01','The stopwatch puzzle','A MATH MODEL USING TWO REAL POWDER SAMPLES',[
    'Imagine pouring water onto tiny sponges. Some soak it up quickly.',
    'Others take longer. Could a few photos tell you whether the sponges',
    'are all the same speed? What if the stopwatch started a little late?',
    '',
    'We tried that puzzle in a computer model of battery grains. We used',
    'sizes that scientists measured and calculated how the grains might',
    'take in charged particles. Then we changed how late the clock could be.'], 'uptake-ramp')
for j,(tag,n) in enumerate([('Small delay',4),('Up to 5× as long',5)]):
    y=345+j*24
    label(100,y,tag,10,ink,'strong')
    for i in range(n):
        x=219+i*35
        c.setFillColor(sea if j else muted)
        c.circle(x,h-y+4,8,fill=1,stroke=0)
        label(x,y-1,str(i+1),8,HexColor('#FFFFFF'),'strong','center')
    label(384,y,'Four nearly match video' if not j else 'Five beat any four',10,sea if j else muted,'strong')
label(100,395,'The fifth photo gave a little more room for measurement mistakes.',10.4,ink)
label(100,411,'We still need to try this on real battery grains.',10.4,ink)
line(48,432,w-48,432)
block(471,'02','A heavier backpack','PUBLISHED SODIUM BATTERY TESTS',[
    'Imagine packing a spare water bottle. You carry more water, but the',
    'bottle adds weight. Across 97 trips through a battery test, the cell',
    'with extra sodium gave about 56% more energy per gram of the main',
    'materials. Counting the added salt’s weight brought that to 46%.',
    'The two cells also differed in other ways, like how thick they were.'], 'sodium-profiles')
line(48,593,w-48,593)
block(630,'03','Who won the race?','FOUR BATTERIES TESTED TWO WAYS',[
    'Two ways of running a battery took turns looking like the winner.',
    'Imagine two runners who have to stop at the same finish line.',
    'Even a tiny head start could change who wins. A battery can get a',
    'head start from energy left inside. To judge the race fairly, we need',
    'to measure what each battery had at the start and at the finish.'], 'storage-inventory')
bottom('Our strongest result tells us when one extra reading can help.','Tap a story title to see its evidence, or open the full review here')
c.save()
