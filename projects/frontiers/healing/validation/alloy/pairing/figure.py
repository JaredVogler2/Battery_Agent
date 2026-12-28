"""Original comparison of digitized cycling records and model bounds."""
from xml.sax.saxutils import escape
import argparse
import cycle
import blend
from pair import HERE
from limits import truncate
from materials import exact_pair, level

INK, GRAY = "#173146","#496075"
BLUE, GOLD, SKY = "#006b71","#b64c21","#5e76af"


def make(kind):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="522" '
             'viewBox="0 0 1080 522" role="img">',
             '<rect width="1080" height="522" fill="#f8fafb"/>']

    def text(x,y,s,size=16,color=INK,bold=0,align="start"):
        parts.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" '
                     f'font-weight="{700 if bold else 400}" font-size="{size}" '
                     f'font-family="DejaVu Sans, sans-serif" text-anchor="{align}">'
                     f'{escape(str(s))}</text>')

    def line(x,y,u,v,color="#cfdae1",w=1,dash=False):
        parts.append(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{color}" '
                     f'stroke-width="{w}"'+(' stroke-dasharray="6 4"' if dash else '')+'/>')

    def trace(pts,color,w=3):
        p = " ".join(f"{x:.2f},{y:.2f}" for x,y in pts)
        parts.append(f'<polyline points="{p}" stroke="{color}" stroke-width="{w}" '
                     'fill="none" stroke-linejoin="round"/>')

    def dot(x,y,color):
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" stroke="white" '
                     f'stroke-width="1" fill="{color}"/>')

    line(525,29,525,446)
    line(32,464,1046,464)
    if kind=="cycling":
        text(35,46,"01   Published full cells",23,bold=1)
        text(35,78,"Delivered charge per discharge  •  mAh/cm²",16,GRAY)
        text(553,46,"02   Can energy still be worse?",23,bold=1)
        text(553,78,"Lowest possible cumulative Wh/kg ratio",16,GRAY)
        for left,k in ((80,0),(597,1)):
            x = lambda i: left+i*8.1
            for i in [0,10,20,30,40,50]:
                text(x(i),397,i,14,GRAY,0,"middle")
            text(x(25),428,"Cycle",15,GRAY,0,"middle")
            if k==0:
                y = lambda q: 371-q*80
                for d in [0,1,2,3]:
                    line(x(0),y(d),x(50),y(d))
                    text(x(0)-12,y(d)+5,d,14,GRAY,0,"end")
                for name,color,label in [("FG",BLUE,"With FG"),("Si",SKY,"Plain Si"),
                                         ("sulfide",GOLD,"With sulfide")]:
                    pts = [(x(i),y(q)) for n,i,_,_,q in list(cycle.points())[1:] if name==n]
                    trace(pts,color)
                    dot(*pts[-1],color)
                    u,z = {"FG":(33,2.23),"Si":(15,1.45),"sulfide":(10,.36)}[name]
                    text(x(u),y(z),label,15,color,1)
            else:
                y = lambda d: 371-(d-.5)*415
                for v in (.5,.6,.7,.8,.9,1.,1.1):
                    line(x(0),y(v),x(50),y(v),INK if v==1 else "#cfdae1",1.8 if v==1 else 1,v==1)
                    text(x(0)-8,y(v)+5,f"{v:.1f}",14,GRAY,0,"end")
                for name,color in [("sulfide",GOLD),("Si",SKY)]:
                    pts = [(x(r[1]),y(r[-1])) for r in list(cycle.duty())[1:]
                           if r[0]==1 and r[2:5]==(name,4,"no_separator_or_metal")]
                    trace(pts,color)
                    dot(*pts[-1],color)
                text(x(1),y(1.035),"Above 1 guarantees a lead",14,INK,1)
                text(x(5),y(.89),"FG / sulfide",15,GOLD,1)
                text(x(30),y(.645),"FG / plain Si",15,SKY,1)
                text(x(50),y(1.06),"1.025",15,GOLD,1,"end")
                text(x(50),y(.78),"0.845",15,SKY,1,"end")
        text(35,496,"Kitaba et al., Fig. S21 (CC BY 4.0)  •  Bound uses both coatings, ±4 pixels, 2.4 V for FG and 4.2 V for controls.",15,GRAY)
    else:
        text(35,46,"01   The ranking changes",23,bold=1)
        text(35,78,"Modeled specific energy  •  Wh/kg",16,GRAY)
        text(553,46,"02   Cost of inactive material",23,bold=1)
        text(553,78,"Ceiling over all three-oxide blends  •  Wh/kg",16,GRAY)
        for i,(h,label) in enumerate([("O2","Parent"),("Mo","Mo"),("Al","Al")]):
            t,m = exact_pair("pre",h,delta_pos=level(h))
            a = t.run(m)
            b = truncate(t,m,a,a.charge_mAh)
            y = 139+i*90
            text(35,y+18,label,16,INK,1)
            for j,(v,color) in enumerate([(a.Wh_kg,SKY),(b.Wh_kg,BLUE)]):
                x,u = 115+v*.87,y+26*j
                line(115,u,x,u,color,19)
                text(x+7,u+5,f"{v:.1f}",14,color,1)
        line(38,408,68,408,SKY,11)
        text(78,413,"First discharge",15)
        line(217,408,247,408,BLUE,11)
        text(257,413,"Capped at first input",15)
        x = lambda f: 604+1040*(f-.48)
        y = lambda v: 383-.96*(v-180)
        for f in [.5,.6,.7,.8,.85]:
            text(x(f),409,f"{100*f:.0f}%",14,GRAY,0,"middle")
        for v in (200,250,300,350,400,450):
            line(604,y(v),x(.87),y(v),INK if v==300 else "#cfdae1",1.6 if v==300 else 1,v==300)
            text(595,y(v)+5,v,14,GRAY,0,"end")
        bounds = list(blend.optimistic())[1:]
        for case,color in [("bare",GOLD),("stack",BLUE)]:
            pts = [(x(r[2]),y(r[3])) for r in bounds if r[:2]==("printed",case) and r[2]<.87]
            trace(pts,color)
            for a,b in pts:
                dot(a,b,color)
        text(x(.49),y(386),"Coatings only",15,GOLD,1)
        text(x(.665),y(231),"With hardware",15,BLUE,1)
        text(x(.67),439,"Active fraction in positive coating",15,GRAY,0,"middle")
        text(35,496,"Preloaded Si  •  Bounds limit discharge to first electrical input  •  Separate half-cell measurements",15,GRAY)
    return "\n".join(parts+["</svg>",""])


def check(write=False):
    for name in ("cycling","pairing"):
        s = make(name)
        path = HERE/(name+".svg")
        if write:
            path.write_text(s)
        if path.read_text() != s:
            raise ValueError(path.name)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write",action="store_true")
    check(p.parse_args().write)
