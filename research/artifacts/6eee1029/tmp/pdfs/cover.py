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
c=canvas.Canvas('cover.pdf',pagesize=A4)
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
label(48,50,'BATTERY AGENT     /     DIFFUSION METHODS',10,sea,'strong')
label(w-48,50,'28 DEC 2026',10,ink,'strong','right')
line(48,63,w-48,63,ink,.6)
label(48,117,'How long must we observe',30,ink,'display')
label(48,157,'particle diffusion?',30,ink,'display')
label(48,198,'C44  /  C45  /  C46      /      THEORETICAL WORKING PAPERS',10,sea,'strong')
for i,s in enumerate(['Can a single diffusion time explain the uptake of a mixture? In an ideal sphere',
                      'model, three well-chosen readings give as much discrimination as an entire',
                      'trace if the baseline is known. With a free baseline, four readings suffice,',
                      'including the initial level. The time available still limits what they reveal.']):
    label(48,234+17*i,s,11)
line(48,311,w-48,311)
label(48,344,'The cost of estimating the baseline',15,ink,'strong')
label(48,365,'Critical observation duration for equal weights at diffusion times 0.25 and 2.25',10,muted)
label(48,383,'Both explanations allow the same error per reading, as a fraction of the step.',10,muted)
for x,col,lab in ((144,sea,'Known baseline'),(322,amber,'Free baseline')):
    line(x,412,x+19,412,col,5)
    label(x+28,415,lab,10,col,'strong')
label(48,445,'Error',10,muted,'strong')
for i in range(5):
    x=144+85*i
    line(x,453,x,620,pale,.7)
    label(x,445,f'{i/4:g}',9,muted,'book','center')
with open('../../check/projects/charging/results/uptake_horizon.csv') as stream:
    data=list(csv.DictReader(stream))
for i,target in enumerate(['.001','.005','.01','.02']):
    y=474+i*42
    label(48,y+4,f'{float(target)*100:g}%',11,ink,'strong')
    for j,col in enumerate([sea,amber]):
        b=[float(row['horizon']) for row in data if row['match']=='mean_length'
           and row['target']==target and int(row['free_offset'])==j]
        assert len(b)==2
        val=sum(b)/2
        xx=144+340*val
        line(144,y-7+j*14,xx,y-7+j*14,col,6)
        label(xx+5,y-4+j*14,f'{val:.3f}',9,col,'strong')
label(48,650,'At 2% error, the critical duration increases by 58%.',12,ink,'strong')
label(48,671,'Separation requires a duration strictly above the crossing. Values are rounded',10,muted)
label(48,687,'in the same reference units as the diffusion times. This is a synthetic example.',10,muted)
line(48,712,w-48,712,ink,.6)
label(48,739,'02    Calibration, observation count and kernel proof',11,sea,'strong')
label(48,762,'08    Finite durations, error bounds and independent checks',11,sea,'strong')
label(48,785,'14    Delayed starts, the last usable reading window and late limits',11,sea,'strong')
label(48,812,'Review copy     /     6eee1029     /     Open the source, data and scripts',9,muted)
root='https://github.com/JaredVogler2/Battery_Agent/tree/'+Path('../../revision.txt').read_text().strip()
c.linkURL(root,(48,h-820,480,h-798),relative=0)
c.showPage()
c.save()
out=PdfWriter()
out.append("cover.pdf")
out.append("body.pdf")
out.add_metadata({'/Title':'How long must we observe particle diffusion?','/Subject':'C44, C45 and C46 • Mathematical working papers'})
path=Path('../../output/pdf/diffusion-methods.pdf')
out.write(path)
check=PdfReader(path)
print(len(check.pages),'pages,',path.stat().st_size,'bytes')
assert len(check.pages)==19 and 'ideal uptake' in check.pages[7].extract_text()
for page in check.pages:
    for ref in page.get('/Annots',[]):
        action=ref.get_object().get('/A',{})
        if '/URI' in action:
            assert action['/URI'].startswith('https://'),action


