"""Draw interval comparisons from reprocessed author artwork."""
import csv
import sys
from read import HERE


def render():
    with (HERE/"ranges.csv").open() as f:
        data={r["trace"]:r for r in csv.DictReader(f) if r["case"]=="stress"}
    with (HERE/"tail.csv").open() as f:
        tail={r["trace"]:r for r in csv.DictReader(f) if r["case"]=="stress"}
    ink="#113042"
    teal="#00756a"
    rust="#a94621"
    gray="#506479"
    light="#dde6eb"
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 415" '
         'font-family="DejaVu Sans, sans-serif" role="img">',
         '<title>Reading ranges on published alkaline battery discharges</title>',
         '<rect width="1050" height="415" fill="#fafcfc"/>']
    def label(x,y,text,size=16,c=ink,bold=False,anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" '
                   f'text-anchor="{anchor}" font-weight="{700 if bold else 400}">{text}</text>')
    def line(x,y,X,Y,c=light,w=1):
        out.append(f'<path d="M{x:.2f} {y:.2f} H{X:.2f} V{Y:.2f}" stroke="{c}" '
                   f'stroke-width="{w}" fill="none"/>')
    def pos(q):
        return 227+(q-1100)*2.06
    label(28,40,"More charge after fewer hours",24,ink,True)
    label(648,40,"Where the energy gain occurs",22,ink,True)
    label(28,72,"Delivered charge, mAh",16,gray)
    label(648,72,"Steady 8 mW vs 40 mW at 20% duty",16,gray)
    line(617,23,617,352)
    for n in (1100,1150,1200,1250):
        line(pos(n),115,pos(n),345)
        label(pos(n),105,n,14,gray,False,"middle")
    for i,(key,txt) in enumerate(zip(("2-steady","4-50s","4-5s","4-0.5s","4-steady"),
                                 ("13.3 mW steady","50 s pulse","5 s pulse","0.5 s pulse","8 mW steady"))):
        y=135+i*48
        c=teal if "steady" in key else rust
        r=data[key]
        a,b=[pos(float(r[f"q_{s}_mAh"])) for s in ("min","max")]
        label(28,y+5,txt,15,c,True)
        h=(float(r["t_min_h"])+float(r["t_max_h"]))/2
        label(211,y+5,f"{h:.0f} h",14,gray,False,"end")
        line(a,y,b,y,c,6)
        for e in (a,b):
            line(e,y-10,e,y+10,c,2)
        if key in tail:
            b=100*float(tail[key]["tail_fraction_min"])
            yy=102+i*60
            label(648,yy-14,txt,15,ink,True)
            line(648,yy,997,yy,light,13)
            line(648,yy,648+3.49*b,yy,teal,13)
            label(995,yy-14,f"{int(10*b)/10:.1f}% minimum",15,teal,True,"end")
    label(648,322,"Share delivered beyond the total charge",15,gray)
    label(648,344,"of the corresponding pulsed cell.",15,gray)
    line(30,365,1010,365)
    label(28,394,"Narayanaswamy et al., Fig. 9    /    Axis stress of ±5 mV and ±1 mWh    /    Cell variation excluded",16,ink)
    return "\n".join(out+["</svg>",""])


if __name__=="__main__":
    dest=HERE/"charge.svg"
    if "--write" in sys.argv:
        dest.write_text(render())
    elif dest.read_text()!=render():
        raise ValueError("Different comparison")
