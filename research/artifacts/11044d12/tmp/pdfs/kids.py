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
c.setTitle('Does grain size explain the gap?')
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
    label(48,810,more+'     /     11044d12',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','Does grain size explain the gap?','What we learned from published battery tests and a computer model.')
block(181,'01','The grain-size puzzle','LITHIUM BATTERIES   /   TEN TEST CELLS',[
    'Think of a battery powder as a jar of tiny grains. Could one jar do',
    'better just because its grains are smaller? At a very fast discharge,',
    'the gap between the two groups was bigger than either simple rule',
    'below could explain, if the current per gram was the same.'], 'size-response')
label(100,289,'How big a gap could each rule explain?',10,ink,'strong')
label(538,289,'mAh per gram',9,muted,'book','right')
for j,(tag,value) in enumerate([('Smaller is better',31.42130627),('Middle sizes do best',56.35576994),('Measured gap',62.5972)]):
    y=312+j*23
    label(100,y,tag,10,ink,'strong' if j==2 else 'book')
    col=amber if j==2 else sea
    line(240,y-4,240+3.5*value,y-4,col,9)
    label(530,y,'%.1f'%value,10,col,'strong','right')
label(100,390,'The first two bars show limits under our assumptions. We still need to',10.6,ink)
label(100,407,'check the weights and currents before we can say what caused the gap.',10.6,ink)
line(48,430,w-48,430)
block(471,'02','Where did the extra charge go?','SODIUM BATTERIES   /   TWO TEST CELLS',[
    'Imagine putting 44 extra coins in a jar. That alone cannot explain a',
    'change of 69 coins. In one battery test, added sodium could account',
    'for about 44 units of charge, but the first charge went up by about 69.',
    'We need to find out how much came from the starting material or',
    'from other chemical reactions.'], 'sodium-inventory')
line(48,594,w-48,594)
block(630,'03','When five snapshots beat four','A MATH EXPERIMENT',[
    'Imagine watching sponges soak up water. Are they all soaking it up',
    'at the same speed? In our model of battery grains, five well-timed',
    'snapshots can tell two stories apart when four cannot, even when',
    'we do not know exactly how fast the water was poured.',
    'The gain is small. We still need to try it with real measurements.'], 'channel-design')
bottom('The next experiment should weigh the samples and check the current.','Tap a story title to see its evidence, or open the full review here')
c.save()
