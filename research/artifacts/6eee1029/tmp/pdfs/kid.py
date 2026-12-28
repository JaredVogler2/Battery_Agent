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
c.setTitle('Four clues about batteries')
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
    label(48,810,more+'     /     6eee1029',9,sea)
    c.linkURL(root+'/research/publication-review.md',(44,18,545,45),relative=0)
    c.showPage()
def block(y,id,title,kind,body,url):
    label(48,y,id,24,sea,'strong')
    label(100,y-16,kind,9,amber,'strong')
    label(100,y+6,title,16,ink,'strong')
    c.linkURL(root+'/manuscripts/'+url+'/README.md',(96,h-y-13,540,h-y+21),relative=0)
    for j,t in enumerate(body):
        label(100,y+34+17*j,t,11)
top('1 / 2','Four clues about batteries','What can we learn from a little math and other scientists’ battery tests?')
block(186,'01','A battery can lose its push','SIX RECHARGEABLE BATTERIES',[
    'Think of a water tank. How much water is inside? How hard does it',
    'push when you open the tap? A battery has two things like that,',
    'too. It stores charge, and its electrical push is called voltage.',
    'Together they tell us how much work the battery can do.',
    '',
    'In all six batteries, the work they could do fell below 80% of what',
    'they could do when first tested, before their stored charge fell',
    'below 80%. Even allowing for small meter errors, four still showed',
    'that order. For the other two, the events could have tied.'],'window-transfer')
label(100,381,'One real battery at cycle 1,091, compared with its first test',10.6,sea,'strong')
for i,(tag,v) in enumerate([('Charge held',82.4),('Work it did',79.9)]):
    y=408+i*24
    label(100,y,tag,10,ink,'strong')
    line(218,y-4,490,y-4,pale,10)
    line(218,y-4,218+v*2.72,y-4,sea if i==0 else amber,10)
    label(501,y,f'{v:g}%',10,ink,'strong')
line(218+80*2.72,391,218+80*2.72,440,ink,1.1)
label(100,457,'The thin line marks 80%. The average electrical push was down about 3%.',10,muted)
label(100,474,'Chart adapted from Duque, Kollmeyer & Naguib, BCNP1s, 1C, cycle 1091  /  CC BY-SA 4.0',8,sea)
c.linkURL('https://doi.org/10.5683/SP3/UYPYDJ',(100,h-479,387,h-462),relative=0)
c.linkURL('https://creativecommons.org/licenses/by-sa/4.0/',(388,h-479,542,h-462),relative=0)
line(48,485,w-48,485)
block(532,'02','Catch the beginning','A MATH RESULT',[
    'Imagine a jar of tiny sponges. Are they all soaking up water at one',
    'speed? Or are some fast and others slow? Tiny grains in batteries',
    'take in charged particles a little like that.',
    '',
    'We worked out when to look. In our model, four well-timed looks',
    'can tell two possible stories apart as well as watching the whole',
    'time, even if the starting level and size of the signal are unknown.',
    'In one example, starting a little late meant waiting 46% longer',
    'from the start. Wait too long to look and the fast sponges have',
    'already filled up. Small reading errors can hide the difference.'],'uptake-delay')
bottom('Our strongest idea for a paper is about when to take those four readings.','Tap a story title for the study or open the publication review here')
top('2 / 2','How fair was the test?','Two clues from sodium batteries, which use the same element found in table salt.')
block(184,'03','Start on the same line','33 SODIUM BATTERIES',[
    'Think of a toy car in slow and fast mode. Fast mode asks the battery',
    'for more electricity at once. As the batteries aged, the difference in',
    'electrical push between the two speeds seemed to grow in 30 of 33.',
    'What if the meters were slightly off? Here is what stayed clear.'],'sodium-rates')
for i in range(33):
    x=107+13.2*i
    k=sea if i<14 else amber if i==32 else muted
    if 14<=i<32: k=pale
    c.setFillColor(k)
    c.circle(x,h-298,5.25,fill=1,stroke=0)
label(100,324,'14 bigger gaps',10.6,sea,'strong')
label(291,324,'18 hard to tell',10.6,muted,'strong')
label(w-48,324,'1 smaller',10.6,amber,'strong','right')
for i,s in enumerate(['There was another catch. Imagine a race where each runner starts',
                      'a step ahead or right on the line. Let the tests start just a little',
                      'apart, by less than 1% of a battery’s full charge, and we can no',
                      'longer be sure the average gap grew. We do not know how far',
                      'apart the real starts were. That’s what we need to measure.']):
    label(100,358+i*17,s,11)
line(48,455,w-48,455)
block(503,'04','When did it give extra energy?','ONE PUBLISHED PAIR OF TESTS',[
    'Another team tried adding extra sodium. Imagine racing two toy cars.',
    'One stops first. The other keeps going. How much of its extra work',
    'happens after the first car stops?',
    '',
    'We compared the batteries over the same amount of charge, then',
    'counted what came next. About 81 out of every 100 bits of extra',
    'energy came from the part the first battery could never reach in',
    'that test. This tells us where the gain showed up. We still need the',
    'weights of all the parts to see how much a whole battery gained.'],'sodium-comparison')
line(100,701,184,701,muted,13)
line(184,701,544,701,sea,13)
label(100,729,'19% during the shared part',10,muted,'strong')
label(544,729,'81% after it',10,sea,'strong','right')
bottom('These clues can improve experiments. We have yet to build a better battery.','Read the evidence and the questions that remain')
c.save()
