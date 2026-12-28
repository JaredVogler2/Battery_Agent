"""Draw the secondary case study from the pinned discharge integrals."""
import csv
from html import escape
from pathlib import Path
from compare import read, label
from paths import series, constant
from switch import best

HERE=Path(__file__).resolve().parent
INK='#172d3e'
GREY='#52667a'
LINE='#d6e0e9'
BLUE='#007975'
AMBER='#b24424'


def figure():
    rows=read()
    x,y,p=series(rows[53,23],rows[53,24],label(24))
    e,m=constant(x,y)
    res=[q-m*t for t,q in zip(x,y)]
    b=(max(res)+min(res))/2
    v=best(x,y,p,1)
    assert v.states[0]==0
    with (HERE/'milp.csv').open() as f:
        costs=[float(r['error_mAh']) for r in csv.DictReader(f) if r['clock']=='0']
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1150 535" role="img">',
       '<title>Cell 53, a steady smaller conductance and intermittent alternatives</title>',
       '<rect width="1150" height="535" fill="white"/>',
       '<g font-family="DejaVu Sans,Arial,sans-serif">']

    def text(x,y,t,size=16,c=INK,bold=False,align='start'):
        a.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{c}" font-size="{size}" '
                 f'text-anchor="{align}" font-weight="{700 if bold else 400}">{escape(t)}</text>')
    def line(pts,c=LINE,w=1,dash='none'):
        coords=' '.join(f'{i:.2f},{j:.2f}' for i,j in pts)
        a.append(f'<polyline points="{coords}" fill="none" stroke="{c}" stroke-width="{w}" '
                 f'stroke-dasharray="{dash}"/>')
    def dot(x,y,r=5,c=INK):
        a.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="white" stroke-width="1.4"/>')

    text(32,40,'Cell 53   /   Did the 30 Ω bypass switch?',27,INK,True)
    text(32,72,'Recorded discharge from 4.00 to 3.50 V   ·   11 voltage markers   ·   Ordinary cycle 23 versus cycle 24',17,GREY)
    text(32,119,'A    Charge difference at each marker (mAh)',19,INK,True)
    text(612,119,'B    Smallest maximum error (mAh)',19,INK,True)
    text(32,148,'One switch at nominal strength',15,AMBER,True)
    text(336,148,'Steady 17.99 mS',15,BLUE,True)
    text(612,148,'Up to 5% resistance error and a fitted voltage shift',15,GREY)
    X=lambda t:84+464*t/300
    Y=lambda q:413-233*q/210
    for q in (0,50,100,150,200):
        line([(X(0),Y(q)),(X(300),Y(q))])
        text(73,Y(q)+5,str(q),15,GREY,False,'end')
    for t in (0,75,150,225,300):
        text(X(t),437,str(t),15,GREY,False,'middle')
    k=v.transitions[0]
    c=v.levels[0]
    line([(X(t),Y(c+max(0,t-k))) for t in (0,k,x[-1])],AMBER,3,'7 5')
    line([(X(t),Y(b+m*t)) for t in (0,x[-1])],BLUE,3.5)
    for t,q in zip(x,y):
        dot(X(t),Y(q),5.5)
    text(316,468,'Charge predicted for a continuous bypass (mAh)',15,INK,False,'middle')
    X=lambda t:666+42*t
    Y=lambda q:413-233*q/66
    for q in (0,15,30,45,60):
        line([(X(0),Y(q)),(X(10),Y(q))])
        text(654,Y(q)+5,str(q),15,GREY,False,'end')
    line([(X(0),Y(e)),(X(10),Y(e))],BLUE,2.5,'6 4')
    line([(X(i),Y(q)) for i,q in enumerate(costs)],INK,2.7)
    for i,q in enumerate(costs):
        dot(X(i),Y(q),5.2)
        text(X(i),437,str(i),15,GREY,False,'middle')
    text(692,Y(costs[0])+5,'61.68',15,INK,True)
    text(728,Y(costs[1])-4,'33.31',15,INK,True)
    text(1018,368,'3.10',15,INK,True)
    text(876,468,'Maximum number of switches',15,INK,False,'middle')
    text(32,510,'The steady fit needs 2.97 mAh per marker. Sensor uncertainty can change this comparison. No switch log is available.',15,GREY)
    return '\n'.join(a+['</g></svg>',''])


if __name__=='__main__':
    (HERE/'switches.svg').write_text(figure())
