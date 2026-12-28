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
c=Canvas(str(D/'Testing-five-battery-ideas.pdf'),pagesize=(612,792),invariant=1,pageCompression=1)
c.setCreator('Battery Agent')
c.setSubject('Five battery studies, their limits and experiments to distinguish the explanations')
c.setTitle('Testing five battery ideas')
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
    txt(304,764,'Open the evidence  ↗',9.2,'bold',teal,'c');link(238,745,136,31,site+folder)
    txt(568,764,f'{page:02d}   /   06',9,'bold',muted,'r')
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
header(1,'Follow-up studies  /  Volume 2')
txt(44,108,'Testing five battery ideas',31,'serb',ink,w=524)
para(44,147,'What can we learn before building a cell? We went back to five studies and looked for other ways to explain the same results. Our strongest lead is a test that depends on when you look.',516,12.5,19,muted,limit=4)
items=[
('10','When should we check recovery?','Try minute 81. The whole first hour can look identical.'),
('06','Can two readings reveal hidden loss?','A tiny change in the way voltage settles can hide a loss.'),
('07','Does a rebound mean silicon healed?','The ordinary binder has a bigger bounce.'),
('08','Can a model choose the better ion?','Two crystal structures flip the predicted ranking.'),
('09','Why does a battery lose voltage?','A smaller oxygen share cannot explain the entire fall.')]
for j,(code,title,sub) in enumerate(items):
    y=224+68*j
    line(44,y,568,y);txt(46,y+35,'F'+code,15,'bold',teal)
    txt(99,y+26,title,13.3,'bold',ink)
    txt(99,y+46,sub,10.6,'reg',muted)
    txt(566,y+34,'→',17,'reg',teal,'r')
    c.linkRect('',str(j+2),(44,792-y-67,568,792-y),relative=0,thickness=0)
rect(44,582,524,116,ink,9)
txt(62,610,'HOW TO READ THESE RESULTS',10.6,'bold',HexColor('#89DDD3'))
para(62,633,'The figures come from published measurements, computer calculations and mathematical models. These studies can guide a new experiment. We have yet to demonstrate an improved cell, establish novelty or test a design in the lab.',488,11.3,16,white,limit=4)
txt(44,725,'Select a question to jump to its chart. Each page links to the full method and checks.',9.5,'reg',muted)
c.showPage()

intro(2,'F10   /   Thermal recovery','adaptive/next/','When should we check recovery?',
      'Imagine the battery has many tiny gates. Some may start opening late. Others may take several steps to open. Both stories fit the six published readings. They can look identical for the first hour.')
txt(61,217,'What the two models allow at minute 81',12,'bold')
txt(61,239,'Recovered capacity as a percentage of the original reference',9.8,'reg',muted)
rows=read('adaptive/next/bounds.csv')
X=lambda v:215+(v-20)*27
for x in (20,22,24,26,28,30,32):
    line(X(x),253,X(x),345);txt(X(x),360,str(x)+'%',9,'reg',muted,'c')
for i,(tag,r) in enumerate([('Exact time',rows[0]),('±2 minutes',rows[2]),('±4 minutes',rows[4])]):
    y=266+i*35
    txt(62,y+5,tag,10.8,'bold')
    e,p=float(r['E_ceiling']),float(r['P_floor'])
    line(X(20),y-3,X(e),y-3,teal,4);dot(X(e),y-3,4,teal)
    line(X(p),y+3,X(32),y+3,rust,4);dot(X(p),y+3,4,rust)
    if i==0:txt(X(26),y+3,'4.13 pts',9.4,'bold',ink,'c')
key(63,388,'Up to five steps, upper limit',teal);key(316,388,'Starts by hour one, lower limit',rust)
txt(62,410,'Lines show one-sided bounds within the displayed window.',9,'reg',muted)
end('With one percentage point of error allowed on each published dot, the two explanations predict at most 23.98% and at least 28.12% recovery, rounded. No other whole minute guarantees a wider gap. Allow four minutes of uncertainty in the new reading and the predictions can overlap.',
    'Confirm the clock, the reference capacity and the time needed to take a reading. Use separate matched cells. If some gates can start as late as minute 70, this particular test loses its guarantee. This timing gives no advice about safe use.',
    'Lan et al.  ·  Advanced Science, 2024  /  Supplemental Fig. S11','10.1002/advs.202400953','Computed limits on digitized points  ·  CC BY 4.0')

intro(3,'F06   /   Voltage diagnosis','diagnosis/next/','Can a real loss stay hidden?',
      'After a battery works, its voltage slowly settles. Imagine repeating the test so the two settling curves move in opposite directions. Their bumps might cancel out. How closely must we match them?')
txt(61,217,'When can settling hide a 1 millivolt loss?',12,'bold')
txt(61,239,'Smallest mismatch that can hide it, in millivolts. Higher means harder to hide.',9.5,'reg',muted)
key(62,264,'Best two times',sky);key(229,264,'Continuous observation',teal)
rr=read('diagnosis/next/thresholds.csv')
for j,r in enumerate([rr[1],rr[6]]):
    y=287+55*j
    txt(62,y+17,'±'+r['error_mV']+' mV',10.4,'bold')
    txt(62,y+32,'reading error',9,'reg',muted)
    for i,(field,color) in enumerate([('two_times_infimum_mV',sky),('continuous_lower_mV',teal)]):
        v=float(r[field])
        rect(183,y+i*20,v*104,14,color,2)
        txt(190+v*104,y+i*20+11,f'{v:.3f}',9.5,'bold',color)
txt(62,408,'Mismatch here compares the amplitudes of processes at different speeds.',9.5,'reg',muted)
end('At the larger reading error, two carefully timed readings on each trace do as well as watching continuously in this model. More precise meters benefit from extra readings. A separate test holds the starting amplitudes equal. With a 200 mV allowance, a difference under 0.88% in the settling rates can mask a 1 mV loss at ±0.1 mV.',
    'Measure lost charge independently. Check whether two real tests match in temperature, state of charge and settling speed. A hidden voltage drop alone cannot tell us whether a cell has microscopic cracks.',
    'Original model calculations  /  Background on charging records from Attia et al.','10.1038/s41586-020-1994-5','Synthetic examples',False)

intro(4,'F07   /   Silicon contacts','healing/next/','Does a rebound mean repair?',
      'Silicon grains swell and shrink. A binder holds them in place. Scientists changed how fast they cycled a cell, then returned to the original speed. We compared the charge before and after.')
txt(61,218,'Change after returning to the same slow rate',12,'bold')
txt(61,240,'Cycle 27 minus cycle 7, in mAh/g as plotted. Lines show graph-reading sensitivity.',9.3,'reg',muted)
X=lambda v:292+.292*v
line(X(0),252,X(0),380,muted,1)
for i,r in enumerate(read('healing/next/returns.csv')[:4]):
    y=267+i*34
    v,l,u=[float(r[a]) for a in ('change','change_low','change_high')]
    col=[sky,muted,muted,teal][i]
    txt(61,y+4,{'PVDF':'PVDF control','SHC25':'25% SHC','SHC10':'10% SHC'}.get(r['material'],r['material']),10.3,'bold',col)
    line(X(l),y,X(u),y,col,1.7)
    for k in (l,u):line(X(k),y-4,X(k),y+4,col,1.3)
    dot(X(v),y,4.5,col)
    txt(X(v),y-8,f'{v:+.0f}',9,'bold',col,'c')
for v in [-300,0,300,600,800]:txt(X(v),402,v,9.3,'reg',muted,'c')
end('The ordinary PVDF control gained about 640 mAh/g. The self-healing binder at 25% gained about 128. It still held far more charge overall, about 3,035 versus 1,698 mAh/g at cycle 27. All the sampled self-healing results can fit a model in which the silicon stays connected but delivers less at high speed.',
    'Track the very same contacts through a loss and a return of electrical access. Measure how much charge comes from the other ingredients and how much connected silicon can deliver during a fast test.',
    'Yuca et al.  ·  ACS Omega, 2025  /  Fig. 6c','10.1021/acsomega.5c04052','Digitized and compared  ·  CC BY 4.0')

intro(5,'F08   /   Multivalent ions','multivalent/next/','Which ion has the easier hop?',
      'Magnesium and calcium can carry charge through a crystal. We checked a prediction tool against more detailed calculations. Two forms of vanadium pentoxide gave a particularly revealing test.')
txt(61,217,'Calcium barrier minus magnesium barrier',12,'bold')
txt(61,239,'Below zero favors calcium. Above zero favors magnesium. Units are meV.',9.7,'reg',muted)
key(62,263,'Detailed calculation',teal);key(263,263,'Prediction tool',rust)
X=lambda v:277+.177*v
line(X(0),273,X(0),383,muted,1)
for i,(prefix,label) in enumerate([('a','Alpha'),('d','Delta')]):
    r=next(r for r in read('multivalent/next/pairs.csv') if r['pair']=='Mg/Ca' and r['name1']==prefix+'-V2O5_Mg')
    y=279+i*55
    txt(62,y+25,label,11,'bold')
    for j,(name,col) in enumerate([('target',teal),('relaxed',rust)]):
        v=float(r[name+'_meV2'])-float(r[name+'_meV1'])
        left=min(X(0),X(v))
        rect(left,y+21*j,abs(X(v)-X(0)),16,col,2)
        txt(X(v)+(6 if v>0 else -6),y+12+21*j,f'{v:+.0f}',9.5,'bold',col,'l' if v>0 else 'r')
txt(62,406,'The tool predicts a bigger magnesium advantage in Delta. The calculation flips sign.',9.2,'reg',muted)
end('A correction that preserves the tool’s ordering cannot fix both cases. It must miss at least one difference by 544 meV or more. Across nine pairs, the apparent benefit of the tool also depends on how much weight each study gets. All of these comparisons use calculations. A real battery has many other obstacles.',
    'Check both structures and both ions with one consistent calculation method. Test whether the crystal structures survive at the proposed filling levels before comparing how easily ions move in real samples.',
    'Devi et al.  ·  Scientific Data, 2025  /  Gautam et al. series','10.1038/s41597-025-06196-x','Selected and differenced  ·  CC BY 4.0')

intro(6,'F09   /   Oxygen storage','oxygen/next/','Where did the voltage go?',
      'Oxygen accounts for a smaller share of charge as this battery ages. We tested whether that change alone could explain the voltage drop. Imagine dividing each discharge into two groups of charge.')
txt(61,218,'Minimum drop in at least one group’s mean voltage',12,'bold')
txt(61,240,'Millivolts, using the oxygen shares reported for cycles 2 and 100',9.7,'reg',muted)
key(61,264,'Shares alone',sky);key(225,264,'With oxygen signal constraints',teal)
rr=read('oxygen/next/crosscheck.csv')
for i,(name,tag) in enumerate([('fig2','Figure 2'),('fig1c','Figure 1c')]):
    y=280+i*55
    r=next(q for q in rr if q['source']==name and q['bins']=='8000')
    txt(62,y+25,tag,11,'bold')
    for j,(col,n) in enumerate([(sky,'shares_mV'),(teal,'one_span_mV')]):
        v=float(r[n]);rect(152,y+21*j,1.1*v,16,col,2)
        txt(158+1.1*v,y+12+21*j,f'{v:.1f}',9.5,'bold',col)
txt(62,404,'Two plots of the same experiment. The numerical cross-check uses 8,000 divisions.',9.3,'reg',muted)
end('In Figure 2 the average discharge voltage fell by about 374 mV. Even assigning the oxygen charge in the most favorable way, the oxygen group or the remaining group must have fallen by at least 212 mV. Adding the signal constraints raises that to about 313 mV. The calculation cannot tell us which group fell.',
    'Measure which atoms supply charge at each step, along with gas release and the voltage under load. A group’s average can change simply because it supplies its charge at a different time. The means do not identify the underlying chemistry.',
    'Marie et al.  ·  Nature Materials, 2024  /  Figs. 1c and 2','10.1038/s41563-024-01833-z','Reconstructed profiles  ·  CC BY 4.0')
c.save()

