"""Two-cell comparison of measured Li-S specimen traces under common timing."""
from argparse import ArgumentParser
from html import escape
from files import read,HERE


def svg():
    ys=[float(r["delta_mV"]) for r in read("difference")]
    cells=[r for r in read("windows") if r["temp"]=="20" and r["index"]=="38"]
    gap=float(cells[1]["mAh"])-float(cells[0]["mAh"])
    margin=float(cells[1]["lo"])-float(cells[0]["hi"])-64
    navy="#153347"
    grey="#465d70"
    guide="#c7d4de"
    teal="#006a65"
    rust="#a4421a"
    items=['<svg xmlns="http://www.w3.org/2000/svg" width="1090" height="600" viewBox="0 0 1090 600" role="img" aria-labelledby="title desc">',
           '<title id="title">Nearly identical relaxation voltages, different remaining charge</title>',
           '<desc id="desc">At 20 degrees Celsius after the 38th middle pulse, absolute voltage differences stay below one millivolt. Remaining delivered charge differs by 73.13 milliampere-hours. The two ranges of compatible common centers with a 32 milliampere-hour allowance do not overlap.</desc>',
           '<rect width="1090" height="600" fill="white"/>',
           '<g font-family="DejaVu Sans,sans-serif">']

    def label(x,y,t,size=15,b=400,color=navy,align="start"):
        items.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{b}" fill="{color}">{escape(t)}</text>')

    def line(x,y,z,w,c=guide,size=1):
        items.append(f'<line x1="{x}" y1="{y}" x2="{z}" y2="{w}" stroke="{c}" stroke-width="{size}"/>')

    label(35,40,"Nearly identical relaxation voltages, different remaining charge",26,700)
    label(35,72,"Two 3.4 Ah Li–S pouches at 20 °C   /   Rest after pulse 38 at 1.45 A   /   Same recorded time at rest end",16,400,grey)
    label(35,115,"Cell 1 minus cell 2 voltage (mV)",17,700)
    label(1047,115,f"Largest absolute difference   {max(map(abs,ys)):.3f} mV",16,700,teal,"end")
    for q in (-1,0,1):
        y=210-67*q
        line(96,y,1046,y,guide if q else grey)
        label(78,y+5,f"{q:+}" if q else "0",14,400,grey,"end")
    coords=" ".join(f"{96+i*950/600:.2f},{210-67*y:.2f}" for i,y in enumerate(ys))
    items.append(f'<polyline points="{coords}" fill="none" stroke="{teal}" stroke-width="1.25"/>')
    for sec in range(0,601,120):
        label(96+sec*950//600,298,str(sec),14,400,grey,"middle")
    label(571,322,"Seconds since first zero-current reading",15,400,grey,"middle")
    label(35,365,"Remaining pulse-service charge (mAh)",17,700)
    label(1047,365,f"Measured difference   {gap:.2f} mAh",16,700,rust,"end")
    def x(q):
        return round(155+(q-1140)*5.55,3)
    for q in range(1140,1301,20):
        line(x(q),383,x(q),492)
        label(x(q),513,str(q),14,400,grey,"middle")
    for row,y,c in zip(cells,(400,467),(teal,rust)):
        point=float(row["mAh"])
        a,b=x(float(row["lo"])-32),x(float(row["hi"])+32)
        label(35,y+6,"Cell "+row["cell"],16,700,c)
        line(a,y,b,y,c,7)
        for h in (a,b):
            line(h,y-10,h,y+10,c,2)
        items.append(f'<circle cx="{x(point)}" cy="{y}" r="8" stroke="white" stroke-width="2" fill="{c}"/>')
        label(x(point),y+26 if y==400 else y-14,f"{point:.2f}",15,700,c,"middle")
    label(35,555,f"Bars allow ±32 mAh plus uncertain transitions between adjacent currents. The nearest ends remain {margin:.2f} mAh apart.",15,400,grey)
    label(35,580,"Cranfield data by Auger, Fotouhi and Longo (CC BY 4.0). Mixed-pulse service ends at the recorded 1.5 V limit.",14,400,grey)
    return "\n".join(items+["</g></svg>",""])


def run(write=False):
    path=HERE/"relaxation.svg"
    s=svg()
    if write:
        path.write_text(s)
    elif path.read_text()!=s:
        raise ValueError("Figure changed")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    run(p.parse_args().write)
