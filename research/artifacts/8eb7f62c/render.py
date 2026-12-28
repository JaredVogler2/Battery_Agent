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
root=Path(sys.argv[1]) if len(sys.argv)>1 else D/'check'
rev=(D/'revision.txt').read_text().strip()
base=root/'projects/frontiers'
site='https://github.com/JaredVogler2/Battery_Agent/tree/'+rev+'/projects/frontiers/'
def read(path):
    with (base/path).open() as stream: return list(csv.DictReader(stream))
for key,font in zip(('reg','bold','serif','serb'),('Sans','Sans-Bold','Serif','Serif-Bold')):
    pdfmetrics.registerFont(TTFont(key,str(Path(os.getenv('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))/('DejaVu'+font+'.ttf'))))
os.environ['SOURCE_DATE_EPOCH']='1798416000'
c=Canvas(str(D/'Five-battery-questions.pdf'),pagesize=(612,792),invariant=1,pageCompression=1)
c.setCreator('Battery Agent')
c.setSubject('Five battery studies, their limits and experiments to distinguish the explanations')
c.setTitle('Five open questions about future batteries')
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
header(1,'Research brief  /  Five investigations')
txt(44,107,'Five open questions about',32,'serb',ink,w=524)
txt(44,148,'future batteries',32,'serb',teal)
para(44,185,'Could a battery notice damage, mend a broken connection or wake up after getting too hot? We checked what other scientists’ measurements and calculations can already tell us.',522,12.1,18,muted,limit=3)
items=[
('01','Can a battery tell us it is hurt?','Most voltage records fit two very different explanations.','diagnosis'),
('02','Can the glue in a battery help it last?','Extra binder still looks helpful after counting its weight.','healing'),
('03','Which ion has an easier trip?','In one crystal, the answer flips as the empty spaces fill.','multivalent'),
('04','How much charge can oxygen supply?','A simple calculation spends more charge than the step allows.','oxygen'),
('05','What wakes up a battery after heat?','Two explanations fit the same graph. Try checking sooner.','adaptive')]
for j,(code,title,sub,name) in enumerate(items):
    y=251+65*j
    line(44,y,568,y);txt(46,y+35,code,17,'bold',teal)
    txt(91,y+25,title,13.3,'bold',ink)
    txt(91,y+45,sub,10.6,'reg',muted)
    txt(566,y+33,'→',17,'reg',teal,'r')
    c.linkRect('',str(j+2),(44,792-y-64,568,792-y),relative=0,thickness=0)
rect(44,592,524,112,ink,9)
txt(62,620,'WHERE TO START',10.6,'bold',HexColor('#89DDD3'))
para(62,643,'Check the recovery clock first. If it is right, an early reading could separate two explanations. For materials research, repeat the ion comparison under the same conditions. Neither lead has yet produced a working new battery.',483,11.3,16,white,limit=4)
txt(44,727,'Select a question for its chart. Source links and calculations are on each page.',9.5,'reg',muted)
c.showPage()
intro(2,'01   /   Reading damage','diagnosis/','Is that a leak or just settling?',
      'After charging stops, the voltage usually falls a little. Imagine a glass of fizzy water. The foam sinks even if no water leaks out. Can a voltage meter alone tell the difference?')
counts={int(a['error_uV']):int(a['both']) for a in read('diagnosis/counts.csv') if a['file']=='all' and float(a['drift_mV_h'])==1}
txt(61,218,'How often do both explanations fit?',13,'bold')
txt(61,240,'Allowed error per reading',9.6,'reg',muted)
txt(549,240,'Records out of 248',9.6,'reg',muted,'r')
for j,t in enumerate((50,100,250)):
    y=258+j*40
    txt(61,y+16,'±'+format(t/1000,'.2f')+' mV',11,'bold',ink)
    rect(149,y,331,22,pale,3);rect(149,y,counts[t]/248*331,22,teal if j==1 else sky,3)
    txt(549,y+16,counts[t],12,'bold',teal if j==1 else ink,'r')
txt(61,396,'The two models differ by a steady fall of 1 millivolt per hour.',10,'reg',muted)
end('At the middle setting, 229 records fit both ordinary settling and settling plus an extra fall. The model allows up to 200 millivolts of initial settling. A tighter error allowance changes the result considerably. These records contain no pictures of damage and no independent measurement of a leak.',
    'Measure lost charge separately and have someone score cell images without seeing the voltage. Then test the warning on a different batch. Count false alarms as well as missed damage.',
    'Attia et al.  ·  Nature, 2020  /  Archived LFP charge rests','10.1038/s41586-020-1994-5','New model counts from 248 records',False)
intro(3,'02   /   Repairable electrodes','healing/','Can extra glue be worth its weight?',
      'Silicon swells and shrinks as a battery works. A binder acts like glue that holds the grains together. Extra glue leaves less room for silicon, so we counted the weight of both.')
rows=read('healing/bounds.csv')
txt(61,216,'Estimated charge per gram of dry coating',12,'bold')
key(64,240,'25% binder',teal);key(190,240,'10% binder',rust)
Y=lambda v:376-119*v/2000
X=lambda k:119+379*(k-10)/90
for v in (0,1000,2000):
    line(112,Y(v),506,Y(v));txt(103,Y(v)+3,f'{v:,}',9.2,'reg',muted,'r')
for k in (10,30,50,70,100):txt(X(k),393,k,9.2,'reg',muted,'c')
txt(305,412,'Nominal cycle number',9.2,'bold',muted,'c')
txt(549,240,'mAh/g',9.5,'bold',muted,'r')
for q,a in [('dry10',rust),('dry25',teal)]:
    ps=[(X(int(s['cycle'])),Y(float(s[q]))) for s in rows]
    chain(ps,a,2.1)
    for x,y in ps:dot(x,y,3,a)
    txt(508,ps[-1][1]+4,round(float(rows[-1][q])),10.5,'bold',a)
end('At cycle 100 the estimates are 961 versus 462 milliamp-hours per gram, assuming the original graph counts charge per gram of silicon. That is about twice as much in the higher-binder coating. Both lines fall over time. Keeping contacts from breaking could explain the gap even if no contact ever healed.',
    'Watch the same grains lose and regain an electrical connection. Compare with a similar binder that cannot reconnect. Test how much charge the other ingredients store, and confirm the original mass basis.',
    'Yuca et al.  ·  ACS Omega, 2025  /  Fig. 6d and composition tables','10.1021/acsomega.5c04052','Digitized and reweighted  ·  CC BY 4.0')
intro(4,'03   /   Magnesium and calcium','multivalent/','Which ion has an easier trip?',
      'Ions move through tiny spaces inside a crystal. A hop is like climbing over a hill. The lower the hill, the easier that hop can be. Filling the spaces changes the hill.')
txt(61,217,'Cobalt oxide spinel  /  calculated energy barrier',12,'bold')
key(62,241,'Calcium',teal);key(175,241,'Magnesium',rust)
txt(550,241,'Lower is easier  ·  meV',9.5,'reg',muted,'r')
vals={(int(s['n']),s['ion']):int(s['target_meV']) for s in read('multivalent/inputs.csv') if s['host']=='Co'}
for j,(num,tag) in enumerate(((1,'Low filling'),(7,'High filling'))):
    top=261+67*j
    txt(62,top+27,tag,11,'bold')
    for k,(ion,col) in enumerate([('Ca',teal),('Mg',rust)]):
        v=vals[num,ion];y=top+k*23
        rect(163,y,v*.433,18,col,2)
        txt(169+v*.433,y+13,v,10,'bold',col)
txt(61,405,'One hop in a calculated structure. Real ions take many hops.',10,'reg',muted)
end('Calcium has the lower barrier by 285 units at low filling. Magnesium has the lower barrier by 240 at high filling. The units are thousandths of an electron volt. A screening method that overlooks filling can miss the switch. The calculation alone cannot tell us how quickly a real cell will charge.',
    'Check whether both crystal states can exist. Repeat all four calculations under the same conditions, then test how ions move in samples at several fillings. Use a second material to check whether the switch is unusual.',
    'Devi et al.  ·  Scientific Data, 2025  /  Canepa series, selected structures','10.1038/s41597-025-06196-x','Filtered and compared  ·  CC BY 4.0')
intro(5,'04   /   Oxygen storage','oxygen/','Does the oxygen share add up?',
      'Suppose you spend 25 coins in one turn. If a receipt says you spent 32 of them on fruit alone, something needs checking. Here, the coins are bits of electrical charge.')
txt(61,217,'From one-quarter to halfway through discharge',12,'bold')
txt(61,239,'Each bar shows a share of the entire discharge.',10,'reg',muted)
part={int(r['cycle']):100*float(r['oxygen_fraction']) for r in read('oxygen/intervals.csv') if r['segment']=='QD-HD'}
for j,(tag,v,col) in enumerate([('Whole step',25,sky),('Oxygen, cycle 2',part[2],teal),('Oxygen, cycle 100',part[100],rust)]):
    y=258+38*j
    rect(192,y,9.5*v,22,col,2)
    txt(61,y+16,tag,10.6,'bold',ink)
    txt(200+9.5*v,y+16,f'{v:.1f}%',10.3,'bold',col)
c.setDash(3,3);line(429.5,249,429.5,365,ink,1);c.setDash()
para(61,385,'The apparent excess at cycle 100 disappears when the signal is allowed to move within the published error bars.',488,10,14,muted,limit=2)
end('The calculation assumes the signal always converts into charge at the same rate within a discharge. It also assumes oxygen supplies 34% overall at cycle 100 and that other reactions contribute in the same direction. The apparent excess gives us a way to test those assumptions. It provides no evidence for extra energy.',
    'At a fixed oxygen share, repeat the measurements at half and full discharge with smaller errors. Also measure the gas released and how much charge comes from metals. An independent calibration could change which readings matter most.',
    'Marie et al.  ·  Nature Materials, 2024  /  Fig. 2 and reported oxygen shares','10.1038/s41563-024-01833-z','Recalculated from the figure  ·  CC BY 4.0')
intro(6,'05   /   Adaptive electrolytes','adaptive/','What wakes a battery after heat?',
      'One explanation is a gate that stays shut for a while. Another is a row of gates that start opening right away, one after another. Both can match six published dots. Look before the first dot to see where they disagree.')
txt(61,216,'Recovered capacity as a percentage of the reference',12,'bold')
key(62,238,'Delayed start',rust);key(197,238,'Several steps',teal)
dot(348,235,3.4,ink);txt(358,239,'Published graph',9.4,'bold')
on=next(s for s in read('adaptive/onset.csv') if s['minutes']=='51')
def delayed(m):
    t=max(0,(m-51)/60)
    p=float(on['fast_mass'])
    return 100-p*math.exp(-t*float(on['fast_per_h']))-(100-p)*math.exp(-t*float(on['slow_per_h']))
def stages(m):
    def E(k):
        z=k*m/60
        return 1-math.exp(-z)*sum(z**i/math.factorial(i) for i in range(5))
    return sum(w*E(k) for w,k in ((9,.222),(40.5,.723),(50.5,3.335)))
dots=[]
for s in read('adaptive/serial.csv'):
    x=float(s['minutes'])
    assert abs(float(s['serial5'])-stages(x))<1e-6
    if s['graph']:
        v=float(s['graph']); dots.append((x,v))
        assert abs(delayed(x)-v)<1 and abs(stages(x)-v)<1
for xa,xb,ma,my,hz,vy,label in ((93,287,1440,100,(0,6,12,18,24),(0,50,100),'Full day  /  hours'),(351,536,60,15,(0,20,40,60),(0,5,10,15),'First hour  /  minutes')):
    X=lambda x:xa+(xb-xa)*x/ma
    Y=lambda y:376-110*y/my
    for v in vy:
        line(xa,Y(v),xb,Y(v));txt(xa-7,Y(v)+3,str(v)+'%',8.6,'reg',muted,'r')
    for k in hz:txt(X(k*(60 if ma==1440 else 1)),392,k,9,'reg',muted,'c')
    txt((xa+xb)/2,412,label,9.4,'bold',muted,'c')
    if ma==60:
        c.setDash(2,2);line(X(50),Y(13),X(50),376,muted);c.setDash()
        txt(X(50)-5,Y(10),'50 min',9.5,'bold',ink,'r')
    for fn,col in ((delayed,rust),(stages,teal)):
        chain([(X(t/4),Y(fn(t/4))) for t in range(ma*4+1)],col,1.8)
        if ma==60: dot(X(50),Y(fn(50)),3.2,col)
    for x,y in dots:
        if x<=ma:dot(X(x),Y(y),3.6,white);dot(X(x),Y(y),2.7,ink)
end('At 50 minutes the examples predict 0% and 7.55% recovery. Both match all six dots within one percentage point. Our calculation rules out some simpler models if the clock is correct. Changing when the clock starts can change that conclusion. These curves cannot tell anyone when it is safe to use a battery.',
    'First check when cooling started and what the percentages refer to. Then have a qualified lab compare separate matched cells early in recovery. A result could rule out one or both curves without proving a specific mechanism.',
    'Lan et al.  ·  Advanced Science, 2024  /  Supplemental Fig. S11','10.1002/advs.202400953','Digitized points and fitted curves  ·  CC BY 4.0')
c.save()

