"""Conceptual power paths and modeled two-step transition."""
from transfer import SHARE,DWELL,LIFT,LOAD_C,load_current
from evidence import HERE

BLUE="#125b80"
GREEN="#00776a"
DARK="#172b3b"
RUST="#b34521"
MUTED="#5c7281"


def render():
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 510" role="img">',
           '<title>Transfer at fixed source current, modeled example</title>',
           '<desc>The old path shares the current at fixed voltage. After assumed isolation the new series path raises the load voltage. The load current must drop temporarily to charge its capacitor.</desc>',
           '<rect width="1140" height="510" fill="#fbfcfd"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif" fill="#172b3b">']

    def text(x,y,value,size=14,color=DARK,weight=400,align="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" font-size="{size}" font-weight="{weight}">{value}</text>')

    def line(x,y,z,w,color=DARK,thick=2):
        parts.append(f'<path d="M{x} {y}L{z} {w}" stroke="{color}" stroke-width="{thick}"/>')

    def block(x,y,w,h,title,subtitle):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#e9f0f6" stroke="#497887"/>')
        text(x+w/2,y+21,title,14,DARK,700,"middle")
        text(x+w/2,y+41,subtitle,13,MUTED,400,"middle")

    text(26,36,"One source, two paths during transfer",20,DARK,700)
    text(26,63,"Idealized equivalent. Tap and bus voltages use the source return.",14,MUTED)
    block(28,110,115,56,"Old tap","V + kB")
    line(143,138,230,138)
    line(178,138,178,259)
    line(178,259,213,259)
    block(230,110,153,56,"Old path","reverse block")
    line(383,138,572,138)
    block(213,231,125,56,"Added lift","Δ in series")
    line(338,259,366,259)
    block(366,231,105,56,"Pass","variable")
    line(471,259,501,259)
    line(501,259,501,138)
    line(178,259,178,326)
    line(178,326,213,326)
    block(213,298,125,56,"Preload","released")
    line(338,326,350,326)
    line(350,326,350,259)
    line(572,138,572,232)
    block(534,232,76,56,"Load","u, j")
    line(572,288,572,370)
    line(86,370,572,370)
    line(86,370,86,166)
    line(501,259,501,310)
    line(484,310,518,310,DARK,3)
    line(484,320,518,320,DARK,3)
    line(501,320,501,370)
    for x,y in [(178,138),(178,259),(350,259),(501,138),(501,259),(501,370)]:
        parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{DARK}"/>')
    text(401,124,"(1−s) J",15,BLUE,700)
    text(402,218,"s J",15,GREEN,700)
    text(399,330,"1 mF",14)
    text(25,407,"The same source feeds the isolated converters.",15,DARK,700)
    text(25,430,"Their input currents count toward the 13.497 A limit.",14)
    text(25,467,"The model requires the old path to open at zero current",14)
    text(25,487,"before the bus rises. It cannot verify isolation.",14)
    line(633,22,633,488,"#cad7df",1)
    text(665,36,"Two-step entry at 49.06 V",20,DARK,700)
    text(665,63,"Forecast with 13.497 A input and an adjustable load.",14,MUTED)
    text(760,98,"Share",13,MUTED)
    text(844,98,"Wait",13,MUTED)
    text(967,98,"Raise voltage",13,MUTED)
    start,end=725,1115
    for x in (start,start+97.5,start+130,end):
        line(x,110,x,405,"#cedce5",1)
    data=[]
    for n in range(241):
        t=n*.003/240
        r=min(1.,t/SHARE)
        s=r*r*(3-2*r)
        h=max(0.,(t-SHARE-DWELL)/LIFT)
        j=load_current(49.06,13.497,0,2,s,5.,None)
        u=49.06+10*h*h*(3-2*h)
        data.append([u,j,j-LOAD_C*10*6*h*(1-h)/LIFT,10*(1-h*h*(3-2*h))*j*s])
    for idx,top,bottom,low,high,color in ((0,120,177,48,60,BLUE),(1,220,287,0,14,MUTED),
                                           (2,220,287,0,14,GREEN),(3,338,405,0,120,RUST)):
        if idx!=2:
            for y,value in ((top,high),(bottom,low)):
                line(start,y,end,y,"#cedce5",1)
                text(start-8,y+5,value,12,MUTED,400,"end")
        xy=" ".join(f"{start+n*390/240:.2f},{bottom-(bottom-top)*(p[idx]-low)/(high-low):.2f}" for n,p in enumerate(data))
        parts.append(f'<polyline points="{xy}" stroke="{color}" stroke-width="3" fill="none"/>')
    for y,label in ((152,"V"),(258,"A"),(373,"W")):
        text(658,y,label,15,DARK,700)
    text(735,200,"Load voltage",14,BLUE,700)
    text(735,313,"Path current J",14,MUTED,700)
    text(918,313,"Load current j",14,GREEN,700)
    text(735,430,"Pass dissipation",14,RUST,700)
    for x,l in ((725,"0"),(822.5,"0.75"),(855,"1"),(985,"2"),(1115,"3")):
        text(x,461,l,13,DARK,400,"middle")
    text(920,487,"Elapsed time (ms)",14,DARK,400,"middle")
    parts.append("</g></svg>")
    return "\n".join(parts)+"\n"


if __name__=="__main__":
    (HERE/"transfer.svg").write_text(render())
