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
c.setTitle('What can we learn from a battery?')
label(48,47,'BATTERY AGENT     /     SCIENCE NOTES',10,sea,'strong')
label(w-48,47,'28 DEC 2026',10,ink,'strong','right')
line(48,61,w-48,61,ink,.7)
label(48,104,'What can a battery tell us?',29,ink,'display')
label(48,131,'Two findings worth writing about, and one mystery still to solve.',12,muted)
def block(y,id,title,kind,body):
    label(48,y,id,25,sea,'strong')
    label(102,y-16,kind,9,amber,'strong')
    label(102,y+6,title,16,ink,'strong')
    for j,t in enumerate(body):
        label(102,y+33+16*j,t,10.8)
block(181,'01','Three good looks can be enough','A MATH DISCOVERY',[
    'Imagine a jar of tiny sponges. Do they all soak up water at one speed,',
    'or are some fast and some slow? Battery grains take in tiny charged',
    'particles a bit like that. In our math model, three carefully timed looks',
    'can tell these two stories apart as well as watching the whole time.',
    'If we need to check the starting level too, we take a fourth look.'])
label(102,299,'How long do we have to watch?',11,sea,'strong')
for i,(tag,n) in enumerate([('Start already known',100),('Start also measured',158)]):
    y=323+i*23
    label(102,y,tag,10,muted)
    line(230,y-4,230+n*1.57,y-4,sea if i==0 else amber,9)
    label(237+n*1.57,y,str(n)+' units',10,ink,'strong')
label(102,369,'One pretend experiment with small reading errors needed 58% more time.',10,muted)
label(102,384,'Waiting helps here because the two stories look almost the same at first.',10,muted)
line(48,408,w-48,408)
block(454,'02','A bigger job means less push','REAL TESTS ON SIX BATTERIES',[
    'Imagine using a toy car in slow mode, then in fast mode. Fast mode',
    'asks the battery for more electricity at once. The battery gives less',
    'push, called voltage. As all six batteries got older, the gap between',
    'their slow and fast test voltages grew. We compared the same amount',
    'of charge each time. That is a clue about why an old battery may',
    'struggle with a big job even when it still has charge left.'])
line(48,591,w-48,591)
block(635,'03','Which parts went on the scale?','A SODIUM BATTERY MYSTERY',[
    'Imagine weighing a lunch with and without its box. The food stays',
    'the same, but the weight changes. Scientists reported more charge',
    'per gram after adding sodium. Using their listed amounts and equal',
    'sheet sizes, the extra sodium could explain the gain if they weighed',
    'one battery material. If they weighed both, it falls short. We need',
    'the actual weights and sizes to solve the mystery.'])
line(48,772,w-48,772,ink,.6)
label(48,796,'We found better ways to test ideas. We have yet to build a better battery.',11,ink,'strong')
label(48,816,'Read the working papers and see the numbers    /    Battery Agent    /    4c746e22',9,sea)
c.linkURL('https://github.com/JaredVogler2/Battery_Agent/blob/'+Path('../../revision.txt').read_text().strip()+'/research/publication-review.md',(40,10,540,38),relative=0)
c.showPage()
c.save()
