"""Display the limiting clock tradeoff in Lan example units."""
import csv
from pathlib import Path
from io import StringIO

HERE = Path(__file__).resolve().parent


def figure(source):
    data={(r['case'],r['u']):r for r in csv.DictReader(StringIO(source))}
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="412" viewBox="0 0 880 412">',
         '<title>End timing and specimen variation in the 81-minute example</title>',
         '<desc>Increasing end age uncertainty from zero to two minutes widens the guaranteed intervals. At one point of mismatch the narrow prior starts losing precision above 42 seconds and the wide prior above 64 seconds.</desc>',
         '<rect width="880" height="412" fill="white"/>',
         '<g font-family="Arial, sans-serif" fill="#193249">']
    def line(x,y,z,w,color="#cfdbe2",weight=1):
        out.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{z:.2f}" y2="{w:.2f}" stroke="{color}" stroke-width="{weight}"/>')
    def label(x,y,body,pts=14,origin='start',bold=0):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{pts}" text-anchor="{origin}" font-weight="{700 if bold else 400}">{body}</text>')
    label(38,34,"The same clock gives different guarantees",23,bold=1)
    label(38,60,"Limiting width in percentage points, by end age uncertainty",16)
    colors=('#245b94','#a34119')
    for i,s in enumerate(['Identical curves','±1 point per specimen']):
        line(480+166*i,54,504+166*i,54,colors[i],3)
        label(510+166*i,58,s,14)
    for k,(kind,name) in enumerate([('wide','0 to 100 points'),('lan','With the six Lan markers')]):
        tx=lambda x:72+422*k+2.94*x
        ty=lambda y:339-41*(y-1.5)
        label(tx(60),99,name,17,'middle',1)
        for i in range(2,7):
            line(tx(0),ty(i),tx(120),ty(i))
            label(tx(0)-14,ty(i)+5,i,14,'end')
        for i in range(0,121,30):
            line(tx(i),ty(1.5),tx(i),ty(6.6))
            label(tx(i),ty(1.5)+21,i,14,'middle')
        for j,color in enumerate(colors):
            row=data[kind,str(j)]
            y1,y2,t1,t2=(float(row[a]) for a in
                          ('floor_exact','floor_blind','exact_through_s','blind_from_s'))
            pt=[(0,y1),(t1,y1),(t2,y2),(120,y2)]
            for (x,y),(z,w) in zip(pt,pt[1:]):
                line(tx(x),ty(y),tx(z),ty(w),color,3)
            label(tx(2),ty(y1)-8,f"{y1:.2f}",14,bold=1)
            label(tx(119),ty(y2)-8,f"{y2:.2f}",14,'end',1)
    label(452,396,"Bound on independent end age error (seconds)",16,'middle',1)
    return '\n'.join(out+['</g></svg>\n'])


if __name__=="__main__":
    (HERE/"clock.svg").write_text(figure((HERE/"thresholds.csv").read_text()))
