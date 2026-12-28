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
c.setTitle('When does the grain blink?')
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
    label(48,810,more+'     /     c805b4d7',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+('/phase.md' if id=='01' else '/README.md'),(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 1','When does the grain blink?','What a tiny blue grain can teach us about how charge moves.')
block(181,'01','Time the light','A PREDICTION TO TEST',[
    'Imagine a light blinking to a beat. Scientists watched light bounce',
    'off one grain as electricity moved in and out. After drying the grain,',
    'they saw a change. Did electricity meet a little less resistance or a',
    'lot less? Our math says the timing of the light could tell us.'], 'optical-controls')
label(100,297,'Predicted change in timing for a beat every 2½ seconds',10.5,ink,'strong')
label(100,322,'Resistance drops',9.5,muted)
label(540,322,'Time shift',9.5,muted,'book','right')
for y,txt,a,b,col,caption in [(346,'Up to 5 times',0,.2894,sea,'At most 0.29 s'),(379,'20 times or more',.4109,.625,amber,'At least 0.41 s')]:
    label(100,y,txt,10.1,ink)
    line(220,y-4,426,y-4,pale,9)
    line(220+206*a/.625,y-4,220+206*b/.625,y-4,col,9)
    label(540,y,caption,10.4,col,'strong','right')
label(100,412,'That leaves a gap of about 0.12 seconds. The model allows an error',10.7)
label(100,428,'of 5% of peak brightness change. This timing test still needs to be run.',10.7)
line(48,451,w-48,451)
block(493,'02','Does a second speed help?','SEVEN SETS OF MEASUREMENTS',[
    'Picture a sponge soaking up water. Some parts may fill quickly',
    'and others slowly. In four of seven tests, giving our model extra',
    'speeds could not fix its biggest percentage mismatch. In the other',
    'three it helped. A good fit can still hide what is happening inside.'], 'optical-relaxation')
line(48,602,w-48,602)
block(643,'03','How deep does the charge go?','TWENTY-NINE GRAINS',[
    'Think of a cube with a painted shell. If its bottom face sits on a',
    'table, you might paint only five faces. You could use the same paint',
    'by putting it on a little thicker. Something similar happens when we',
    'estimate how deep charge reaches in a grain. We need to know',
    'which faces are actually doing the work.'], 'optical-depth')
bottom('These predictions come from published measurements and math.','Tap a title to see the evidence, or open the research review here')
c.save()
