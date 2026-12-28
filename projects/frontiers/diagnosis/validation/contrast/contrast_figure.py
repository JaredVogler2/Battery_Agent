"""Draw the per-cell paired means and a charge-balance failure, without image deps."""
from html import escape
from statistics import mean
import argparse

from analysis import read,profiles,terms,HERE,fmt

INK='#102c42'
FAINT='#506678'
TEAL='#007867'
GOLD='#ae4813'
GRID='#dce6eb'


def paired():
    rows=[r for r in read('changes') if r['test'] in ('rise','fall') and abs(float(r['target']))>=10]
    for c in sorted({int(r['cell']) for r in rows}):
        s=[r for r in rows if int(r['cell'])==c]
        yield dict(cell=c,n=len(s),**{k:mean(abs(float(r[k])-float(r['target'])) for r in s)
                                      for k in ('clock','voltage35','segment_time37','meter35')})


def svg():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 510" role="img">',
         '<title>Two voltage landmarks lower typical error while missing cell 46</title>',
         '<rect width="1100" height="510" fill="white"/>',
         '<g font-family="DejaVu Sans, Arial, sans-serif">']
    def label(x,y,s,size=14,color=INK,bold=False,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(s)}</text>')
    def dot(x,y,r,color):
        out.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{color}"/>')
    def line(x,y,u,w,col=GRID,width=1):
        out.append(f'<path d="M{x:.3f},{y:.3f}L{u:.3f},{w:.3f}" stroke="{col}" stroke-width="{width}"/>')
    label(30,32,'Two voltage landmarks lower the mean error on every cell',23,bold=True)
    label(30,59,'Cui et al.  •  19 cells, 171 nominal changes of at least 10 mS in magnitude',15,FAINT)
    label(30,98,'Mean absolute error by cell (mS)',17,bold=True)
    label(603,98,'Why the largest miss persists',17,bold=True)
    label(603,123,'Cell 46, episodes 21 → 22. Charge difference (mAh)',14,FAINT)
    for x,c,title in [(38,TEAL,'4.00 to 3.50 V'),(218,GOLD,'Start to 3.50 V')]:
        dot(x,119,5,c)
        label(x+11,124,title,14,c)
    left=lambda v:75+51*v
    for v in range(0,9,2):
        line(left(v),141,left(v),453)
        label(left(v),476,str(v),14,FAINT,anchor='middle')
    for n,r in enumerate(paired()):
        y=151+16*n
        x1,x2=left(r['voltage35']),left(r['clock'])
        label(54,y+4,str(r['cell']),12,FAINT,anchor='end')
        line(x1,y,x2,y,'#97a9b4',2)
        dot(x1,y,4,TEAL)
        dot(x2,y,4,GOLD)
        if r['cell']==52:
            line(34,y+8,500,y+8)
    for y,s in [(265,'NCM811'),(423,'NCM523')]:
        label(557,y,s,12,FAINT,anchor='end')
    line(582,84,582,481)
    raw,_=profiles()
    x,_,j,d,_=terms(raw[46,21],raw[46,22],720,4.,3.5,True)
    pos=lambda i:655+40*i
    height=lambda s:418-1.45*s
    for s in (0,50,100,150):
        line(pos(0),height(s),pos(10),height(s))
        label(640,height(s)+5,str(s),13,FAINT,anchor='end')
    for i,r in enumerate(x):
        if i%2==0:
            label(pos(i),461,f'{r.level:.1f}',13,FAINT,anchor='middle')
    for data,color in (([20*(a-j[0]) for a in j],GOLD),([a-d[0] for a in d],TEAL)):
        for n,v in enumerate(data):
            if n:
                line(pos(n-1),height(data[n-1]),pos(n),height(v),color,2.5)
            dot(pos(n),height(v),4,color)
    label(1054,155,'20 mS throughout  ·  169.5',14,GOLD,True,'end')
    label(1054,394,'Meter contrast  ·  1.6',14,TEAL,True,'end')
    label(853,486,'Matched rest voltage (V)',14,FAINT,anchor='middle')
    out.extend(['</g>','</svg>',''])
    return '\n'.join(out)


def report(write=False):
    for fn,s in [('comparison.svg',svg()),('paired.csv',fmt(list(paired())))]:
        if write:
            (HERE/fn).write_text(s)
        elif (HERE/fn).read_text()!=s:
            raise ValueError(fn)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    report(p.parse_args().write)
