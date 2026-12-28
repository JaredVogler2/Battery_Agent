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
c.setTitle('Can a perfect fit fool us?')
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
    label(48,810,more+'     /     13cd6e3b',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','Can a perfect fit fool us?','Three clues from battery experiments that other scientists shared.')
block(182,'01','Two powders, six speeds','LITHIUM BATTERIES   /   TEN TEST CELLS',[
    'Picture two jars of tiny battery grains. Scientists measured the charge',
    'each gave back at six speeds. One kind did much better at high',
    'speed. Could a mistake on the weighing scale explain the difference?',
    'We used math to check a wide range of possible weighing mistakes.'], 'rate-scaling')
label(100,291,'How close could the model get to all 12 averages?',10.6,ink,'strong')
for j,(tag,num,col) in enumerate([('Change the weights','Misses at least one',amber),('Adjust one powder’s speed','Fits all 12',sea)]):
    y=319+j*30
    label(100,y,tag,10,ink)
    if j==0:
        label(535,y,num,10.6,col,'strong','right')
    else:
        for i in range(12):
            c.setFillColor(col)
            c.circle(278+13.5*i,h-y+4,4.2,stroke=0,fill=1)
        label(535,y,num,10.6,col,'strong','right')
label(100,381,'We could choose grain sizes inside the reported ranges. But leave out',10.7)
label(100,398,'one cell from each jar, and our perfect recipe stops working. It tells us',10.7)
label(100,415,'what is possible. We still have to find out what really happened.',10.7)
line(48,439,w-48,439)
block(482,'02','Can a ruler tell the whole story?','SODIUM   /   SIXTEEN INDIVIDUAL GRAINS',[
    'Imagine guessing how fast water soaks into sponges just by measuring',
    'how big they are. We tried a similar idea with battery grains. Even',
    'when we let the computer pick a size for every grain, some electrical',
    'results were off by a factor of three or more. Next we need to check',
    'how well each grain touched the surface carrying the electricity.'], 'particle-kinetics')
line(48,602,w-48,602)
block(644,'03','How much sodium is left?','SODIUM BATTERIES   /   TWO TEST CELLS',[
    'When a battery works, its voltage dips. Imagine a bike brake rubbing',
    'on a wheel. If that drag stays steady, our count of the sodium left',
    'doesn’t add up on any of 97 rides. If it can change, 45 rides still',
    'don’t add up. These are repeat tests on just two batteries. We need',
    'to measure the drag directly to understand where the sodium went.'], 'sodium-polarization')
bottom('The next test should weigh fresh powders and check the current.','Tap each title for the evidence, or open the publication review here')
c.save()
