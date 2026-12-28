"""Original charts of inventory calculations. No microscopy or source curves."""
from common import HERE, records
from html import escape
from sys import argv


def draw():
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="562" '
             'viewBox="0 0 1000 562" role="img" aria-labelledby="title desc">',
             '<title id="title">An outer layer and a full electrode carry different inventories</title>',
             '<desc id="desc">The compact 5 nm Li15Si4 skin model permits 0.042 mAh in '
             'the half cell. The plotted half-cell extraction is 0.557 mAh. During three '
             'activation cycles, the full-cell cumulative difference rises to 0.308 '
             'mAh per square centimetre after falling on charges two and three.</desc>',
             '<rect width="1000" height="562" fill="#f8faf8"/>',
             '<g font-family="DejaVu Sans,sans-serif" fill="#193746">']
    def label(x,y,t,size=15,bold=False,align="start"):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
                     f'font-weight="{700 if bold else 400}">{escape(t)}</text>')
    def line(x1,y1,x2,y2,color="#bdc8ce",w=1):
        lines.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{color}" stroke-width="{w}"/>')
    label(35,42,"Does a thin surface layer carry the full reserve?",27,True)
    label(35,76,"Wang et al.  •  Two independent checks using reported silicon cell data",17)
    line(35,97,965,97)
    label(35,137,"A   Outward charge in a half cell",19,True)
    label(35,166,"mAh per 1.5 mg Si",15)
    label(506,137,"B   Full cells during activation",19,True)
    label(506,166,"Cumulative net input difference, mAh/cm²",15)
    line(473,127,473,468)
    shell = {r["witness"]:float(r["max_mAh"]) for r in records("geometry")
             if r["nm"]=="5" and r["d0_um"]=="1"}
    half = next(float(r["value"]) for r in records("reserve_readings") if r["unit"]=="mAh")
    for i,(name,q) in enumerate([("5 nm layer, crystal density",shell["plot"]),
                                 ("5 nm layer, no expansion",shell["no_expansion"]),
                                 ("Measured outward, plot", half)]):
        y = 225+i*88
        label(36,y-15,name,15,True)
        color = "#21635e" if i==2 else "#b75125"
        lines.append(f'<rect x="36" y="{y}" width="{590*q:.2f}" height="24" fill="{color}"/>')
        label(45+590*q,y+18,f"{q:.3f}",16,True)
    label(35,459,"Model uses 1 µm initial spheres.",14)
    pts = [r for r in records("trajectory") if r["method"]=="CE"]
    xx = lambda i: 550+61*i
    yy = lambda q: 409-586*q
    for tick in (0,.1,.2,.3):
        line(550,yy(tick),921,yy(tick))
        label(538,yy(tick)+5,f"{tick:.1f}",14,False,"end")
    xs = [(xx(0),yy(0))]
    for i in range(1,7):
        mid,lo,hi = [float(pts[i+off-1]["D_mAh_cm2"]) for off in (0,6,12)]
        x,y = xx(i),yy(mid)
        for p in [lo,hi]:
            line(x-4,yy(p),x+4,yy(p),"#59727b",2)
        line(x, yy(lo),x,yy(hi),"#59727b",2)
        xs.append((x,y))
    for i,(x,y) in enumerate(xs):
        if i:
            line(*xs[i-1],x,y,"#21635e",2.8)
        if i%2:
            lines.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#b75125"/>')
        else:
            lines.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#21635e"/>')
        label(x,442,"Start" if not i else ("C" if i%2 else "D")+str((i+1)//2),13,False,"middle")
    label(520,470,"C  charge      D  discharge      Bars show reading stress.",14)
    line(35,490,965,490)
    label(35,519,"B subtracts the treated cell’s net input from the control at each endpoint.",15)
    label(35,543,"Different cells and units. Neither measurement identifies where lithium resides.",15)
    return "\n".join(lines+["</g></svg>", ""])


def verify(write=False):
    p = HERE/"inventory.svg"
    if write:
        p.write_text(draw(),encoding="utf-8")
    if p.read_text(encoding="utf-8") != draw():
        raise ValueError("figure mismatch")


if __name__ == "__main__":
    verify("--write" in argv)
