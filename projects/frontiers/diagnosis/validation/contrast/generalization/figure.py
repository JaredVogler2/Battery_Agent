"""Reproducible SVG for the reserve branch-meter test."""
from argparse import ArgumentParser
from math import log10
from html import escape
from study import read,HERE
from reserve_analysis import ROOT


def draw():
    colors=("#1764a7","#ae4a02","#237253")
    modes=("C","W","C_to_W")
    names=("Capacity","WLTP","C → W")
    ink="#132d44"
    muted="#415c71"
    guide="#cbd6df"
    data={(r["mode"],r["method"]):r for r in read("comparison",ROOT) if r["grid"]=="0"}
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="616" viewBox="0 0 1120 616" role="img" aria-labelledby="title desc">',
         '<title id="title">Changing the discharge profile changes which meter reconstruction wins</title>',
         '<desc id="desc">A logarithmic dot plot with numerical values. Without the target meter, subtracting the other two strings from the pack beats pack divided by three for repeated protocols and loses across protocols. With sparse readings, interpolating the difference to peers helps WLTP but loses narrowly on constant demand.</desc>',
         '<rect width="1120" height="616" fill="white"/>',
         '<g font-family="DejaVu Sans, sans-serif">']

    def text(x,y,s,size=16,weight=400,color=ink,anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

    def line(x,y,u,v,c=guide,w=1):
        out.append(f'<path d="M{x} {y} L{u} {v}" stroke="{c}" stroke-width="{w}"/>')

    def marker(x,y,k):
        c=colors[k]
        if k==0:
            shape=f'circle cx="{x}" cy="{y}" r="5.5"'
        elif k==1:
            shape=f'path d="M{x} {y-7} l7 7 -7 7 -7 -7 Z"'
        else:
            shape=f'rect x="{round(x-5,2)}" y="{y-5}" width="10" height="10"'
        out.append(f'<{shape} fill="{c}" stroke="white" stroke-width="1.1"/>')

    def position(value):
        return round(309+122*(1+log10(value)),2)

    text(32,40,"Which branch-current estimate survives a change in load?",27,700)
    text(32,72,"Mean absolute error in measured branch change relative to nominal demand (mS). Lower is better.",17,400,muted)
    table=(855,946,1044)
    for i,(mode,title,x) in enumerate(zip(modes,names,table)):
        marker(x-36,104,i)
        text(x+6,109,title,14,700,colors[i],"middle")
        text(x,131,"n = "+data[mode,"zero"]["n"],13,400,muted,"middle")
    for a in (.1,1,10,100,1000):
        x=position(a)
        line(x,140,x,517)
        text(x,127,str(a),14,400,muted,"middle")
    text(551,104,"Log scale",14,400,muted,"middle")
    for y,s in ((157,"NO TARGET READINGS"),(389,"ONE IN 64 + ENDPOINTS")):
        out.append(f'<rect x="25" y="{y-16}" width="1070" height="25" fill="#e9f0f4"/>')
        text(34,y+1,s,13,700,muted)
    for y,key,label in ((190,"zero","Predict zero"),
                         (230,"two_voltage","Two voltage landmarks"),
                         (270,"third","Pack ÷ 3"),
                         (310,"peers","Mean of two peers"),
                         (350,"balance","Pack − both peers"),
                         (422,"straight","Direct interpolation"),
                         (462,"third_fill","Interpolate vs pack ÷ 3"),
                         (502,"peers_fill","Interpolate vs peers")):
        text(35,y+5,label)
        line(295,y,803,y,"#dfE6eb")
        for k,mode in enumerate(modes):
            e=float(data[mode,key]["mae"])
            marker(position(e),y+8*(k-1),k)
            text(table[k],y+5,f"{e:.2f}",16,700,colors[k],"middle")
    line(29,532,1090,532)
    text(32,562,"C is a capacity check. W is a dynamic WLTP discharge. Each comparison uses the same two voltage windows.",15,400,muted)
    text(32,588,"Reserved episodes from one NCA pack. This measures agreement with a branch meter, without an assigned shunt.",15,400,muted)
    return "\n".join(out+["</g></svg>",""])


def run(replace=False):
    output=HERE/"transfer.svg"
    content=draw()
    if replace:
        output.write_text(content)
    elif output.read_text()!=content:
        raise ValueError("Figure drift")


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
