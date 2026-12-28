"""A chart of remaining delivered energy through each cost assumption."""
import argparse
from evidence import HERE, read


def ledger():
    for r in read("routes.csv"):
        if (r["route"],r["plot"],float(r["input_A"])) != ("trim9","eta_pct",11.7):
            continue
        v = [float(r["free_tail_only_vs98_Wh"])]
        for key,factor in [('guard_loss_Wh',.98), ('charged_ready_Wh',.98),
                           ('events_Wh',1.), ('extra_Wh',1.)]:
            v.append(v[-1]-factor*float(r[key]))
        assert abs(v[-1]-float(r["vs98_Wh"]))<1e-6
        yield int(r["cycle"]),v


def chart():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 442" role="img" aria-labelledby="title desc">',
           '<title id="title">The adjustable branch spends its margin before readiness</title>',
           '<desc id="desc">The adjusted discharge margins for cycles 5 and 400 are initially positive but both turn negative when the converter enters early. Both lose over 4 Wh after all assumed costs.</desc>',
           '<rect width="900" height="442" fill="#ffffff"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#142e44">']
    def label(x,y,t,size=14,anchor="start",colour="#142e44",weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{colour}" font-weight="{weight}">{t}</text>')
    label(28,32,"The 9 V minimum uses up the margin at early entry",23,weight=700)
    label(28,56,"Delivered Wh versus ideal bypass and 98% below 48 V     /     11.7 A     /     Nominal efficiency transfer",14)
    x = lambda v: 700 + 80*v
    for k in range(-5,2):
        colour = "#557085" if not k else "#d5dfe6"
        out.append(f'<path d="M{x(k)} 109 V387" stroke="{colour}" stroke-width="{2 if not k else 1}"/>')
        label(x(k),102,"0" if not k else f"{k:+}",14,"middle")
    rows = dict(ledger())
    colours = {5:"#10656a",400:"#a54722"}
    for n,xx in ((5,28),(400,130)):
        label(xx,96,"Cycle "+str(n),15,colour=colours[n],weight=700)
    names = ["Convert below 48 V", "Enter at 49.06 V", "Pay readiness", "Pay transfer events", "Pay electronics overhead"]
    for m,name in enumerate(names):
        h=136+55*m
        label(28,h+4,name,15,weight=600)
        for n,y in ((5,h-11),(400,h+11)):
            val=rows[n][m]
            end=x(val)
            out.append(f'<path d="M700 {y} H{end:.2f}" stroke="{colours[n]}" stroke-width="12"/>')
            label(round(end+(9 if val>0 else -9)),y+5,f"{val:+.2f}",14,"start" if val>0 else "end",colours[n],700)
    label(28,420,"Each row includes the previous costs. Values are modeled from cell profiles and standalone component charts.",14)
    return "\n".join([*out, '</g>', '</svg>', ''])


def replay(write=False):
    path = HERE/'margin.svg'
    if write:
        path.write_text(chart())
    elif path.read_text()!=chart():
        raise ValueError("margin chart differs")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    replay(p.parse_args().write)
