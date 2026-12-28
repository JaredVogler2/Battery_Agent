"""Plot measured analogues against charge-balanced zero. Standard library."""
from pathlib import Path
import positive as m


def render():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="910" height="530" viewBox="0 0 910 530">',
           '<title>First positive discharge in Sugiyama US12015153B2</title>',
           '<desc>Three digitized discharge curves against net first-cycle capacity. The undoped oxide returns 64.9 mAh/g above its first charge, mostly below 3 V.</desc>',
           '<rect width="910" height="530" fill="#ffffff"/>',
           '<g font-family="Arial, sans-serif" fill="#182e43">']
    def text(x,y,s,sz=15,anchor="start",color="#182e43",bold=0):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="{color}">{s}</text>')
    def line(x,y,u,v,color="#d3dbe1",w=1,dash="none"):
        out.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
    def tx(q):
        return 70 + 3.1*(q+180)
    def ty(v):
        return 425 - (v-2)*109
    base = "#2d455c"
    color = "#006960"
    text(28,35,"Where does the extra discharge come out?",24,bold=1)
    text(28,61,"Positive electrode vs Li metal  ·  first cycle  ·  0.1 C  ·  4.8 to 2.0 V",16)
    out.append(f'<rect x="{tx(0)}" y="{ty(5)}" width="{tx(80)-tx(0)}" height="{ty(2)-ty(5)}" fill="#ecf6f4"/>')
    for k in range(4,11):
        v = k/2
        text(57,ty(v)+5,f"{v:.1f}",14,"end")
        line(tx(-180),ty(v),tx(80),ty(v),base if v == 3 else "#d3dbe1",1,"4 4" if v == 3 else "none")
    for q in range(-160,81,40):
        t = f"{q:+d}" if q else "0"
        text(tx(q),448,t,14,"middle")
        line(tx(q),ty(2),tx(q),ty(5),base if q==0 else "#d3dbe1",1.5 if q==0 else 1)
    text(55,86,"V",14,"end",bold=1)
    text(tx(40),ty(4.68),"Net discharge &gt; 0",15,"middle",color,bold=1)
    text(tx(40),ty(4.37),"First input returned",14,"middle")
    text(tx(40),ty(4.15),"at the zero line",14,"middle")
    undoped = m.calibration()[-1]
    late = undoped.d - m.at_voltage(m.samples(undoped),3.)
    text(tx(42),ty(3.48),f"{late:.1f} mAh/g below 3 V",15,"middle",color,bold=1)
    for c, name, ink, x, dash in zip(m.calibration(),
            ("Al substitution","Mo substitution","Undoped oxide"),
            ("#9f5c00","#725499",color),(94,276,458),("10 4","3 4","none")):
        line(x,83,x+35,83,ink,3,dash)
        text(x+43,88,name,14,color=ink,bold=1)
        points = ' '.join(f"{tx(q-c.c):.2f},{ty(v):.2f}" for q,v in m.samples(c))
        out.append(f'<polyline points="{points}" fill="none" stroke="{ink}" stroke-width="{3 if c.fig==7 else 2.4}" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
    text(470,478,"Discharge minus first charge  (mAh/g)",16,"middle",bold=1)
    text(28,511,"Source  ·  Sugiyama, US12015153B2, Figs. 5–7. Figure-derived alignment assumes a common mass basis.",14)
    out.append("</g></svg>\n")
    return "\n".join(out)


if __name__ == "__main__":
    Path(__file__).with_name("net.svg").write_text(render())
