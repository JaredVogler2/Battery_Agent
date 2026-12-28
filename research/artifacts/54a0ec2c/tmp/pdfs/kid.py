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
c.setTitle('What can one extra reading tell us?')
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
    label(48,810,more+'     /     54a0ec2c',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','What can one extra look tell us?','Three lessons from a math model and two teams’ battery measurements.')
block(181,'01','When four photos miss a clue','THE MATH EXPERIMENT',[
    'Imagine a jar of little sponges soaking up water. Do they all soak it up',
    'at the same speed? Or are some fast and some slow? Tiny grains in a',
    'battery take in charged particles a little like those sponges.',
    '',
    'In our math model, four well-timed photos can tell those stories apart',
    'as well as a video if we know when the soaking started. Now imagine',
    'the clock started a little late and nobody knows exactly how late.'], 'uptake-onset')
for j,(tag,n) in enumerate([('Four looks',4),('Five looks',5)]):
    y=345+j*24
    label(100,y,tag,10,ink,'strong')
    for i in range(5):
        x=204+i*43
        if i<n:
            c.setFillColor(sea if j else muted)
            c.circle(x,h-y+4,8,fill=1,stroke=0)
            label(x,y-1,str(i+1),8,HexColor('#FFFFFF'),'strong','center')
    label(414,y,'Still a puzzle' if not j else 'Can tell them apart',10,amber if not j else sea,'strong')
label(100,395,'In one example, five photos solve the puzzle where any four miss a clue.',10.4,ink)
label(100,411,'The extra photo only helps for a tiny range of measurement errors.',10.4,ink)
line(48,432,w-48,432)
block(471,'02','The winner changed','MEASUREMENTS FROM FOUR SODIUM BATTERIES',[
    'Scientists tried two ways to run a battery. We compared them at',
    'the same amount of energy delivered. One way looked less wasteful',
    'on the first try. The other looked less wasteful on the second try.',
    'All four batteries switched. We need to check how much energy each',
    'one had at the start before we pick a winner.'], 'output-match')
line(48,593,w-48,593)
block(630,'03','Count the extra weight','MEASUREMENTS FROM A DIFFERENT TEAM',[
    'Imagine adding a spare water bottle to your backpack. Now you can',
    'carry more water. You also carry more weight. Adding a material with',
    'extra sodium to a battery can be a trade like that. Once we counted',
    'the extra weight, the estimated gains got smaller in all three examples.',
    'We still need most of the energy readings to know the actual totals.'], 'sodium-throughput')
bottom('The next test is to measure exactly when each experiment starts.','Tap a story title to see its evidence, or open the full review here')
c.save()
