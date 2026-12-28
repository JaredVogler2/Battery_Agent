"""Generate the illustrated brief with Python 3, ReportLab and DejaVu.
From the package folder run python3 render.py <unpacked repository root>.
"""
from pathlib import Path
import csv, math, os, sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
D=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else D.parents[2]
rev=(D/'revision.txt').read_text().strip()
base=root/'projects/frontiers'
site='https://github.com/JaredVogler2/Battery_Agent/tree/'+rev+'/projects/frontiers/'
def read(path):
    with (base/path).open() as stream: return list(csv.DictReader(stream))
for key,font in zip(('reg','bold','serif','serb'),('Sans','Sans-Bold','Serif','Serif-Bold')):
    pdfmetrics.registerFont(TTFont(key,str(Path(os.getenv('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))/('DejaVu'+font+'.ttf'))))
os.environ['SOURCE_DATE_EPOCH']='1798416000'
c=Canvas(str(D/'Five-battery-experiments.pdf'),pagesize=(612,792),invariant=1,pageCompression=1)
c.setCreator('Battery Agent')
c.setSubject('Five battery studies, their limits and experiments to distinguish the explanations')
c.setTitle('Five battery experiments')
c.setAuthor('Battery Agent | Research notes')
ink,teal,rust,muted,pale,mist,white,lt,sky,cream=map(HexColor,('#142F44','#046963','#AF4922','#475F70','#D6E2E6','#F1F6F6','#FFFFFF','#E1F2EF','#386D96','#FAEEE5'))
def txt(x,y,s,n=11,f='reg',a=ink,al='l',w=None):
    s=str(s)
    sw=pdfmetrics.stringWidth(s,f,n)
    if w is not None: assert sw<w+.1,(s,sw,w)
    xpos=x-{'l':0,'c':sw/2,'r':sw}[al]
    assert 0<xpos and xpos+sw<612,(x,y,s)
    c.setFillColor(a);c.setFont(f,n);c.drawString(xpos,792-y,s)
def link(x,y,w,h,url):
    c.linkURL(url,(x,792-y-h,x+w,792-y),relative=0,thickness=0)
def para(x,y,s,w,n=11.5,h=17,a=ink,f='reg',limit=6):
    lines=['']
    for k in s.split():
        cur=(lines[-1]+' '+k).strip()
        if pdfmetrics.stringWidth(cur,f,n)>w:lines.append(k)
        else: lines[-1]=cur
    assert len(lines)<=limit,(len(lines),s)
    for q in lines:txt(x,y,q,n,f,a,w=w);y+=h
    return y
def rect(x,y,w,h,color,r=0):
    c.setFillColor(color);c.roundRect(x,792-y-h,w,h,r,stroke=0,fill=1)
def line(x,y,X,Y,col=pale,th=1):
    c.setLineWidth(th);c.setStrokeColor(col);c.line(x,792-y,X,792-Y)
def dot(x,y,r,col):
    c.setFillColor(col);c.circle(x,792-y,r,stroke=0,fill=1)
def chain(ps,col,width=2):
    path=c.beginPath()
    for i,(x,y) in enumerate(ps):
        (path.moveTo if i==0 else path.lineTo)(x,792-y)
    c.setStrokeColor(col);c.setLineWidth(width);c.setLineJoin(1);c.drawPath(path,stroke=1)
def key(x,y,text,col):
    rect(x,y-7,9,9,col,1);txt(x+15,y+1,text,9.3,'bold',col)
def header(page,section,folder=''):
    c.bookmarkPage(str(page));c.addOutlineEntry(section,str(page))
    rect(0,0,612,6,teal)
    rect(44,30,5,12,teal);rect(51,27,5,15,teal);rect(58,24,5,18,teal)
    txt(73,40,'BATTERY AGENT',10.4,'bold',teal);txt(568,40,section.upper(),9.3,'bold',muted,'r',338)
    line(44,56,568,56)
    line(44,742,568,742)
    txt(44,764,'28 DEC 2026    /    '+rev[:8],8.8,'bold',muted)
    txt(304,764,'Open the evidence  ↗',9.2,'bold',teal,'c');link(238,745,136,31,folder if folder.startswith("https") else site+folder)
    txt(568,764,f'{page:02d}   /   07',9,'bold',muted,'r')
def intro(page,section,folder,title,desc):
    header(page,section,folder)
    txt(44,99,title,23,'serb',ink,w=524)
    para(44,131,desc,523,12.1,18,muted,limit=3)
    rect(44,190,524,235,mist,10)
def end(what,how,auth,doi,detail,cc=True):
    txt(44,459,'WHAT IT MEANS',10.6,'bold',teal)
    para(44,482,what,524,11.6,17,limit=5)
    rect(44,572,524,103,lt,8)
    txt(60,596,'THE NEXT TEST',10.2,'bold',teal)
    para(60,617,how,491,10.8,15,limit=4)
    txt(44,702,auth,9,'bold',ink,w=520)
    txt(44,720,'doi.org/'+doi+'  ↗',8.9,'reg',teal)
    link(44,709,194,14,'https://doi.org/'+doi)
    txt(559,720,detail,8.9,'reg',muted,'r',290)
    if cc:link(477,709,90,15,'https://creativecommons.org/licenses/by/4.0/')
    c.showPage()
patent=site.split('/projects/')[0]+'/research/patents/'
header(1,'Volume 3    /    Research decisions','round-three.md')
txt(44,113,'Five battery experiments',31,'serb',w=524)
para(44,151,'Which ideas are worth building? We checked five proposals against published battery data and U.S. patent claims. Two deserve early attention in the laboratory.',518,13.0,20,muted)
rect(44,229,524,143,ink,10)
txt(62,257,'02     /     FIRST MATERIAL TO TEST',10,'bold',lt)
txt(62,294,'Keep the extra charge',22,'serb',white)
para(62,321,'A zirconium-containing cathode lasted better in one study. Can a phosphate surface treatment cut the charge that fails to come back?',474,11.6,17,white)
link(44,229,524,143,site+'oxygen/prototype/')
rect(44,387,524,135,lt,10)
txt(62,414,'03     /     FIRST INSTRUMENT TO TEST',10,'bold',teal)
txt(62,448,'Track where the ions go',22,'serb')
para(62,475,'A magnesium experiment appears to use more room than the material has. A second reservoir could help locate the missing charge.',474,11.6,17)
link(44,387,524,135,site+'multivalent/prototype/')
for i,(title,folder) in enumerate([('A battery that recovers while we measure it','adaptive/prototype/'),('When a bigger rebound delivers less charge','healing/prototype/'),('Six unusual voltage traces in the cold','diagnosis/prototype/'),('What the patent claims already cover',patent)]):
    y=558+33*i
    line(44,y+12,568,y+12)
    txt(44,y,'0'+str(i+4),10,'bold',teal)
    txt(83,y,title,11.4,'bold')
    txt(555,y,'↗',13,'reg',teal,'r')
    link(44,y-15,520,26,folder if i==3 else site+folder)
para(44,699,'Research proposals based on existing measurements and models. No new cell has been built, no safety decision is authorized and no patent application has been filed.',519,10.3,15,muted)
c.showPage()


def chart(label,x0,x1,ymax,yticks,xticks,xlabel):
    txt(62,215,label,10,'bold',ink,w=490)
    X=lambda n: 105+(n-x0)*424/(x1-x0)
    Y=lambda n: 370-124*n/ymax
    for n in yticks:
        line(105,Y(n),529,Y(n));txt(96,Y(n)+3,f'{n:,}',8.4,'reg',muted,'r')
    for n in xticks:
        txt(X(n),386,str(n),9,'reg',muted,'c')
    txt(317,410,xlabel,9,'bold',muted,'c')
    return X,Y


intro(2,'F14    /    Oxygen storage','oxygen/prototype/','The cost of holding more charge',
      'By cycle 300 the material with zirconium delivered 53% more charge than the control. The difference between all the charge put in and taken out was more than three times as large.')
data=read('oxygen/prototype/cycling.csv')
X,Y=chart('Cumulative charge in minus charge out  /  mAh per gram',5,300,800,[0,200,400,600,800],[5,50,100,150,200,250,300],'Cycle number')
for g,col in [('LR',sky),('Zr',rust)]:
    acc=0;pts=[]
    for row in data:
        acc+=float(row['q_'+g])*(100/float(row['ce_'+g])-1)
        pts.append((X(int(row['cycle'])),Y(acc)))
    chain(pts,col,2.4);dot(*pts[-1],3,col)
    txt(535,Y(acc)+3,str(round(acc)),9,'bold',col)
key(112,238,'Zirconium',rust);key(210,238,'Control',sky)
end('The balance assumes the source capacities are discharge values. It cannot tell us how much usable lithium disappeared. If the reported efficiencies are off in opposite directions by about 0.55 percentage points, the ordering can reverse.',
    'Compare two phosphate doses with untreated and sham-treated controls on both materials. Require at least half the imbalance removed and 95% of final energy retained against the sham. Check gas, resistance and lithium in full cells.',
    'Zhang et al.  /  Nature Communications (2021)  /  Fig. 2e source data',
    '10.1038/s41467-021-23365-9','Adapted and accumulated  ·  CC BY 4.0')

intro(3,'F13    /    Magnesium and calcium','multivalent/prototype/','More ions than the host can hold?',
      'Imagine counting every electron left behind as magnesium stored in vanadium oxide. By the fifteenth reduction we would need 6.58 Mg per formula unit. Even complete reduction of the vanadium allows only five.')
data=read('multivalent/prototype/cycles.csv')
X,Y=chart('Apparent magnesium inventory  /  Mg per V₂O₅ at each reduction peak',1,15,7,[0,2,4,6],[1,3,5,7,9,11,13,15],'Cycle number')
line(105,Y(5),529,Y(5),rust,1.4)
txt(113,Y(5)-8,'Five Mg limit for vanadium alone',9,'bold',rust)
pts=[(X(int(d['cycle'])),Y(float(d['required_x']))) for d in data]
chain(pts,teal,2.1)
for x,y in pts:dot(x,y,3,teal)
end('At least 8.83% of reduction charge needs another explanation if the only store is vanadium and no hidden resets occur. A tiny unseen drain could matter. About 1.28 microamps over 730 active hours on 2 mg would erase the contradiction. The data do not establish such a drain.',
    'Measure both metal and charge through every cycle. Switch a known electrolyte reserve in and out while keeping the stack wetted. Include a separate counterelectrode measurement and a calcium comparison.',
    'Trócoli et al.  /  ACS Applied Energy Materials (2022)  /  Fig. 3c',
    '10.1021/acsaem.2c02371','Digitized and converted  ·  CC BY 4.0')

intro(4,'F15    /    Thermal recovery','adaptive/prototype/','The test takes time too',
      'A cell can keep recovering while we measure it. At a current delivering 50% of reference capacity per hour, recording a 41.67% discharge takes another 50 minutes. That can change which explanations fit.')
txt(63,218,'Can delayed first-order recovery fit all six points?',11,'bold')
txt(63,239,'One percentage point allowed per reading. Each tile is a separate fit.',10,'reg',muted)
data=read('adaptive/prototype/certificate.csv')
for i,row in enumerate(data[:6]):
    x=64+82*i; col=teal if row['status']=='feasible' else rust
    rect(x,266,73,75,white,7)
    txt(x+36.5,299,row['rate'],19,'bold',ink,'c')
    txt(x+36.5,324,'Fits' if col==teal else 'Excluded',9,'bold',col,'c')
txt(305,368,'Delivery rate in percentage points per hour',10,'bold',muted,'c')
txt(305,401,'At 50, allowing 1.3 points per reading restores a fit.',10.5,'bold',teal,'c')
end('The model treats available charge as immediately usable and assumes current does not change recovery. The six published values do not establish these conditions. An alternative with several steps fits at 50 and 60. The earlier 81-minute prediction assumes an instantaneous reading.',
    'Record both start and cutoff time. Hold back a second current for prediction using matched specimens. Include controls for ordinary voltage drop under load and separate temperature and phase measurements. Never infer safe restart from this calculation.',
    'Lan et al.  /  Advanced Science (2024)  /  Fig. S11',
    '10.1002/advs.202400953','Digitized data and model  ·  CC BY 4.0')

intro(5,'F12    /    Silicon recovery','healing/prototype/','Which electrode works harder?',
      'In these silicon half-cells, the orange formulation bounced back more and lasted better. The blue one delivered an estimated 8% more total charge over cycles 5–100 because it started so far ahead.')
data=read('healing/prototype/throughput_pixels.csv')
X,Y=chart('Discharge capacity  /  mAh per gram of silicon',5,100,3000,[0,1000,2000,3000],[5,20,40,60,80,100],'Cycle number')
for g,col in [('G1',sky),('S1',rust)]:
    pts=[]
    for row in data:
        if row['source']!=g: continue
        edges=[float(n) for pair in row['red_y'].split()[1:3] for n in pair.split(':')]
        q=(185.5-sum(edges)/len(edges))*4000/179
        pts.append((X(int(row['cycle'])),Y(q)))
    assert abs(q-({"G1":402.23,"S1":916.20}[g]))<.01
    chain(pts,col,2.2);dot(*pts[-1],3,col)
key(296,245,'G1  /  146 Ah per g',sky);key(421,245,'S1  /  135 Ah per g',rust)
end('S1 rebounded about 24% from its low point. G1 gained 14%. Wider tracing errors or differences in electrode loading can change their cumulative ranking. A separate voltage analysis shows the reaction shapes differ. Neither result establishes that broken contacts repaired themselves.',
    'Follow the same particles and electrical paths. Compare reversible and disabled bonding while measuring charge in two fixed voltage ranges. Demand a lost connection that returns, extra reversible charge and a gain in usable energy after added weight.',
    'Foss et al.  /  Scientific Reports (2020)  /  Figs. 2a, 3a and 4b',
    '10.1038/s41598-020-70001-5','Digitized and summed  ·  CC BY 4.0')

intro(6,'F11    /    Voltage diagnosis','diagnosis/prototype/','A strange signal in the cold',
      'Most sodium-cell voltages in this comparison fell more slowly as time passed. Six sped up instead. All six occurred at 10 °C after the highest-current recharge, which also came last.')
txt(62,217,'What happened in 881 paired rests?',11,'bold')
txt(62,238,'Counts above a simple voltage-decline threshold',9.5,'reg',muted)
allrow=read('diagnosis/prototype/summary.csv')[0]
for y,label,field,col in [(266,'Charge alone','charge_above',sky),(311,'Both pulses','pair_above',teal)]:
    n=int(allrow[field]);w=n/881*310
    txt(64,y+14,label,10,'bold')
    rect(172,y,310,18,pale,3);rect(172,y,w,18,col,3)
    txt(533,y+14,str(n),12,'bold',col,'r')
line(63,350,548,350,pale)
txt(63,378,'Of the 22 paired alerts',10.5,'bold')
txt(63,401,'20 contradicted the model',10.2,'bold',rust)
txt(270,401,'2 undecided',10.2,'bold',muted)
txt(426,401,'0 conclusive',10.2,'bold',teal)
end('This is a check on the model. No independent fault labels were available. The six accelerating traces came from three cells at two charge levels. All 102 other matched comparisons in that product slowed. A constant leak alone cannot explain the acceleration under the assumed settling law.',
    'Randomize the order of pulses and record temperature closely. Add known leakage on independent cells and keep an explicit undecided outcome. Fewer alerts alone cannot establish better detection.',
    'Rehm et al.  /  TUM battery records  /  GEIS_RDC',
    '10.14459/2024mp1762675','Derived counts and model  ·  CC BY 4.0')

header(7,'Prior claims    /    Selected comparisons',patent)
txt(44,100,'Where the patent claims overlap',24,'serb',w=524)
para(44,136,'Two searches of 5.29 million U.S. first claims returned 1,096 distinct grants. We selected 14 for technical comparison. A separate older grant is discussed in the cathode study.',521,12,18,muted)
items=[
    ('Paired pulses','US 12,292,482','Aging from charging and discharging relaxation curves already appears in a grant. Test the value of rejecting inconsistent measurements.'),
    ('Silicon','US 9,018,916','Two differential-capacity peaks are used to sense silicon oxide electrode state. Integrating windows alone is a weak distinction.'),
    ('Ion inventory','US 11,870,067','A synthesis claim on vanadium oxide nanowires escaped the initial battery filter. Check the control material and how it was made.'),
    ('Cathode surface','US 10,651,500','Lithium metal phosphate nanoparticles on an oxide are claimed with specific formula and size limits. Measure the final coating chemistry.'),
    ('Thermal recovery','US 10,693,188','A phase-separating electrolyte and reversible thermal shutdown are established ideas. Evaluate the proposed test instrument separately.')]
for i,(title,num,body) in enumerate(items):
    y=217+76*i
    line(44,y-17,568,y-17)
    txt(44,y+4,title,11,'bold');txt(44,y+24,num,9.2,'bold',teal)
    para(205,y+4,body,361,10.3,15,ink,limit=4)
rect(44,593,524,107,cream,9)
txt(60,617,'DISCLOSURE AND LIMITS',10,'bold',rust)
para(60,639,'This is an incomplete search of filtered U.S. grants from 2005 through part of 2025. It cannot establish patentability or freedom to operate. Public release may affect filing rights. The linked review records sources, missing coverage and evidence needed for each proposal.',490,10.3,14,limit=4)
txt(44,721,'PatentsView data via mhurhangee  /  U.S. Granted Patents, Claim 1',9,'reg',muted)
c.showPage()
c.save()
