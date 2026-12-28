"""Recreate one fully timed synthetic trace and the integer tick controls."""
from xml.sax.saxutils import escape
import csv
import sys
from campaign import campaigns,simulate
from elapsed import HERE

NAVY="#102d42"
BLUE="#007069"
MUTED="#405d72"
WARM="#a93e19"
GRAY="#d8e3e8"


def render():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 670" '
         'font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
         '<title id="title">Five tests can span four independent recovery origins</title>',
         '<desc id="desc">With one common origin, 50 integer-second nominal starts '
         'are required at the stated uncertainty. Staggering by 95 minutes lets five '
         'tests reach the goal in a theoretical lithium–sulfur example.</desc>',
         '<rect width="1120" height="670" fill="#fbfcfc"/>']
    def label(x,y,text,size=16,color=NAVY,bold=False,align="start"):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{align}">'
                   f'{escape(str(text))}</text>')
    def line(x,y,X,Y,color=GRAY,width=1,dash=""):
        style=f' stroke-dasharray="{dash}"' if dash else ''
        out.append(f'<path d="M{x:.2f} {y:.2f} L{X:.2f} {Y:.2f}" '
                   f'stroke="{color}" stroke-width="{width}"{style}/>')
    def dot(x,y,r,c):
        out.append(f'<circle cx="{x:.2f}" cy="{y}" r="{r}" fill="{c}"/>')
    label(34,38,"When the next test can use an earlier result",27,NAVY,True)
    label(35,67,"Simulated Li–S example    /    100 mAh interval goal at age 330 min    /    current 680 ± 6.8 mA",17,MUTED)
    def x(t):
        return 113+t*1.35
    for k in range(0,701,100):
        line(x(k),119,x(k),349)
        label(x(k),107,k,14,MUTED,False,"middle")
    label(35,107,"min",14,MUTED)
    rows=simulate(campaigns()[1],28)
    for i,row in enumerate(rows):
        y=143+i*46
        a,start,end,deadline=map(lambda v: float(v)/60 if v is not None else None,
                                 (row[9],row[11],row[18],row[-4]))
        label(35,y+5,f"Cell {i+1}",15,MUTED,True)
        line(x(a),y,x(a+start),y,"#acc5ce",8)
        dot(x(a),y,5,NAVY)
        line(x(a+start),y,x(a+end),y,BLUE,12)
        dot(x(a+end),y,5,WARM if not row[-3] else BLUE)
        if deadline is not None:
            line(x(a+deadline),y-16,x(a+deadline),y+16,WARM,2)
        if i==1:
            label(x(a+end)+14,y+5,"Still running at decision",15,WARM,True)
        if i==4:
            label(x(a+end)+11,y+5,"Final",14,BLUE,True)
    dot(43,382,5,NAVY)
    label(58,387,"Recovery begins",15)
    line(226,382,251,382,"#acc5ce",8)
    label(262,387,"Rest",15)
    line(338,382,363,382,BLUE,11)
    label(374,387,"Probe to report",15)
    line(542,371,542,393,WARM,2)
    label(556,387,"Decision",15)
    label(1082,387,"Wall time from first origin",15,MUTED,False,"end")
    line(35,413,1085,413)
    label(35,450,"If all recovery clocks start together",22,NAVY,True)
    label(35,480,"Minimum specimens by command spacing, with the start grid aligned to the shared origin",16,MUTED)
    with (HERE/"pathcheck"/"grid.csv").open() as f:
        data={float(r["nominal_tick_s"]):r for r in csv.DictReader(f)
              if r["current_radius_mA"]=="6.8"}
    for i,t in enumerate((1,10,20,30,60)):
        left=35+213*i
        fail=data[t]["zero_phase_n"]=="impossible"
        title="No solution" if fail else data[t]["zero_phase_n"]+" cells"
        label(left,520,f"{t} s command",15,MUTED,True)
        label(left,555,title,24,WARM if fail else BLUE,True)
        limit=float(data[t]["zero_phase_floor_mAh"])
        label(left,580,f"Floor {limit:.2f} mAh",15,MUTED)
    line(35,600,1085,600)
    label(35,628,"Cell 2 contributes a bound at the deadline. The controller ignores its eventual charge reading.",16,NAVY)
    label(35,652,"Figure-derived prior and assumed error budgets. No physical campaign was run.",15,MUTED)
    return "\n".join(out+["</svg>",""])


if __name__=="__main__":
    dest=HERE/"timing.svg"
    if "--write" in sys.argv:
        dest.write_text(render())
    elif dest.read_text()!=render():
        raise ValueError("Timing figure changed")
