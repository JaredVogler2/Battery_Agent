"""Draw the nominal branches and paired instrument intervals from the public tables."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 436" role="img">',
         '<title>How much energy needs each voltage step, and can the comparison be resolved?</title>',
         '<desc>Model at 11.7 A. Most energy below 48 V needs one step. Measuring the added voltage and converter input current narrows predicted intervals against a 98 percent reference.</desc>',
         '<rect width="1080" height="436" fill="#fcfdff"/>',
         '<g font-family="DejaVu Sans, Arial, sans-serif" fill="#182432">']
colors = ["#006b6b", "#2d8d9f", "#7cbcc2", "#d09a48"]
orange = "#bf5527"


def label(x,y,s,size=14,anchor="start",bold=400):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{bold}">{s}</text>')


def line(x,y,a,b,c="#d9dfe5",w=1):
    parts.append(f'<path d="M{x:.1f} {y:.1f}L{a:.1f} {b:.1f}" stroke="{c}" stroke-width="{w}"/>')


def values(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def render():
    label(26,36,"How many 5 V steps are active?",20,bold=700)
    label(26,62,"Energy below 48 V per discharge (Wh)")
    label(546,36,"Can we distinguish a 98% alternative?",20,bold=700)
    label(546,62,"Stepped output minus reference after costs (Wh)")
    for k,color in enumerate(colors):
        x = 80+104*k
        line(x,95,x+20,95,color,12)
        label(x+28,100,f"{k+1} step"+("s" if k else ""),13)
    for x,color,title in [(595,"#667989","Terminal readings"),(817,orange,"Branch readings")]:
        line(x,95,x+26,95,color,5)
        label(x+32,100,title,13)
    for x in range(0,401,100):
        line(77+x,120,77+x,340)
        label(77+x,362,x,13,"middle")
    to_x = lambda v: 946 + 53*v
    for v in range(-6,3,2):
        x = to_x(v)
        line(x,120,x,340,"#172432" if not v else "#d9dfe5",2 if not v else 1)
        label(x,362,v,13,"middle")
    left = [r for r in values("results.csv") if r["first"]=="1" and r["study"]=="Song40"]
    right = [r for r in values("balance.csv") if float(r["A"])==11.7 and r["peer_pct"]=="98"]
    for index,(a,b) in enumerate(zip(left,right)):
        y = 149 + 54*index
        label(63,y+5,a["cycle"],15,"end",700)
        label(588,y+5,b["cycle"],15,"end",700)
        x = 77.
        for k,color in enumerate(colors):
            width = float(a[f"tap{k+1}_Wh"])
            line(x,y,x+width,y,color,26)
            x += width
        for mode,dy,color in [("terminal",-7,"#667989"), ("branch",7,orange)]:
            l = to_x(float(b[mode+"_lo_Wh"]))
            h = to_x(float(b[mode+"_hi_Wh"]))
            line(l,y+dy,h,y+dy,color,5)
            for x in (l,h):
                line(x,y+dy-5,x,y+dy+5,color,2)
    label(26,398,"Song cycles 5, 50, 150 and 400  ·  16 matched cells  ·  11.7 A  ·  Steady-state projections",14,bold=700)
    label(26,421,"Bars on the right show assumed channel errors. They exclude hardware variation, transition uncertainty and model error.",13)
    parts.append('</g></svg>')
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    (HERE/"meters.svg").write_text(render())
