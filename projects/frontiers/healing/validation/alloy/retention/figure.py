"""Original diagram of derived contrasts, not a redraw of the source panels."""
from pathlib import Path
from html import escape
import json
from study import binder_tables

HERE = Path(__file__).resolve().parent


def diagram():
    rows, _, gates = binder_tables(json.loads((HERE/'statistics.json').read_text())['jun'])
    rows = [r for r in rows if r['cycle'] >= 10]
    ink, muted, rust, teal, light = '#152f43','#47647a','#ae482a','#007c72','#dbe5ec'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 515" role="img" aria-labelledby="t d">',
           '<title id="t">Diverging preloaded silicon full cells</title>',
           '<desc id="d">Between cycles 10 and 100 the extra cumulative input minus discharge for PVDF versus PPMA11 grows to 72.64 mAh per gram NCM. Different residual and permanent-loss paths reproduce the same result.</desc>',
           '<rect width="1050" height="515" fill="#fff"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x,y,t,size=15,color=ink,bold=False,anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(t)}</text>')

    def line(x1,y1,x2,y2,color=light,width=1):
        svg.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" stroke="{color}" stroke-width="{width}"/>')

    text(35,40,"What happened to the extra charge?",28,ink,True)
    text(35,70,"Two preloaded silicon full cells at 5 MPa and 30 °C     /     All differences in mAh per gram of NCM",16,muted)
    text(35,118,"A   PVDF minus PPMA11 since cycle 10",18,ink,True)
    text(605,118,"B   Two explanations fit every cycle",18,ink,True)
    text(35,150,"Cumulative input less discharge",15,teal,True)
    text(35,174,"Extra decline in discharge capacity",15,rust,True)
    tx = lambda cycle: 78+(cycle-10)*4.3
    ty = lambda v: 400-v*2.45
    for val in range(0,81,20):
        line(78,ty(val),465,ty(val))
        text(64,ty(val)+5,str(val),14,muted,False,'end')
    for i in (10,30,50,70,90,100):
        text(tx(i),425,str(i),14,muted,False,'middle')
    text(270,450,'Cycle',15,muted,False,'middle')
    for col,color,sign in [('PVLi_minus_PPLi_B',teal,1),('PVLi_minus_PPLi_D',rust,-1)]:
        pts = [(tx(r['cycle']),ty((r[col]-rows[0][col])*sign)) for r in rows]
        for a,b in zip(pts,pts[1:]):
            line(*a,*b,color,3)
        for x,y in pts:
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}"/>')
        text(480,pts[-1][1]+6,f"{(rows[-1][col]-rows[0][col])*sign:.2f}",16,color,True)
    line(565,100,565,445)
    t = gates[0]['pre_T']
    text(605,156,f"Extra unreturned charge through cycle 100",15,muted)
    text(605,199,f"{t:.2f}",34,teal,True)
    for y,label,s1,s2 in [(250,'All retained',t,0),(340,'All lost',0,t)]:
        text(605,y,label,16,ink,True)
        text(605,y+27,f'{s1:.2f}  residual   +   {s2:.2f}  permanent sink',15,muted)
    line(605,300,997,300)
    text(605,405,"An independent residual assay can",16,teal,True)
    text(605,428,"separate these possibilities.",16,teal,True)
    line(35,466,1015,466)
    text(35,495,"Derived from Jun et al., Source Data S40     •     Single traces, conditional inventory model     •     F17",14,muted)
    return '\n'.join(svg+['</g>','</svg>',''])


if __name__ == '__main__':
    (HERE/'contrast.svg').write_text(diagram())
