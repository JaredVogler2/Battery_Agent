"""Exact certificates for continuous and gridded sampling, including jitter."""
import argparse
from fractions import Fraction as F
from itertools import combinations,pairwise

from archive import curves, save, records, T, M
from prefix import points, at
from selector import boxes, events, critical, ambiguity, half, floor, EARLY, LATE, SECOND

WITNESSES = ((3,5),(15,18),(2,4),(5,11))
WARNING = 5460*T
GOAL = 60*T
check = records.check


def regions(path, stop, threshold=40):
    """Open pieces of |d| > threshold, including 0 or stop if applicable."""
    if not 0<=stop<=path[-1][0]:
        raise ValueError('deadline')
    v=[(t,x) for t,x in path if t<stop]+[(stop,at(path,stop))]
    pieces=[]
    for (a,x),(b,y) in pairwise(v):
        for sign in (1,-1):
            u,w=sign*x,sign*y
            if max(u,w)<=threshold:
                continue
            left,right=a,b
            if min(u,w)<=threshold:
                cross = a+F((threshold-u)*(b-a),w-u)
                if u<=threshold:
                    left=cross
                else:
                    right=cross
            if u>threshold and pieces and pieces[-1][1]==left:
                left=pieces.pop()[0]
            pieces.append((F(left),F(right)))
    return pieces


def geometry(a):
    """Three fixed queries with arbitrary times have a sharp noise threshold."""
    d={i:r[-1][0] for i,r in a.items()}
    paths=[points(a,'continuous',i,j) for i,j in WITNESSES]
    limits=[]
    cuts=[['i','j','half_gap_s','start_s','end_s','start_included','end_included',
           'first_slot_s','last_slot_s','slot_count']]
    for (i,j),path in zip(WITNESSES,paths):
        check(half(d,(i,j))>GOAL,'witness gap')
        stop=min(d[i],d[j])-WARNING
        (interval,)=regions(path,stop)
        l,h=interval
        slots=[t//T for t,x in points(a,'index',i,j) if t<=stop and abs(x)>40]
        check(slots==[t//T for t,x in points(a,'grid',i,j) if t<=stop and abs(x)>40],
              'grid disagreement')
        cuts.append([i,j,half(d,(i,j))/T,l/T,h/T,int(abs(at(path,l))>40),
                     int(abs(at(path,h))>40),min(slots),max(slots),len(slots)])
        limits.append(interval)
    (s0,s1),(r0,r1),(x0,x1),(y0,y1)=limits
    check(s0==0<s1<r0<r1<x0<y0<x1<y1,'obligation geometry')
    # A common initial response can keep both of the next two pairs alive.
    four=[2,4,15,18]
    spread=[]
    for t in (0,s1):
        v=[at(a[i],t) for i in four]
        spread.append(F(max(v)-min(v),M))
        check(spread[-1]<4,'no common observation')
    check(all(a[i][1][0]>s1 for i in four),'extra knot')
    # Overlap of the two late obligations. Absolute differences are affine.
    u,v=paths[2:]
    for path in (u,v):
        check(not any(y0<t<x1 for t,z in path) and at(path,y0)*at(path,x1)>0,
              'nonlinear overlap')
    left=abs(at(u,y0))-abs(at(v,y0))
    right=abs(at(u,x1))-abs(at(v,x1))
    check(left>0>right and abs(at(u,x1))==abs(at(v,y0))==40,'late crossing')
    cross=y0+F((x1-y0)*left,left-right)
    limit=F(abs(at(u,cross)),2)
    fixed=(0,4310*T,cross)
    box=boxes(a,times=fixed)
    threshold=min(floor(box[i],box[j],fixed) for i,j in combinations(a,2)
                  if half(d,(i,j))>GOAL)
    check(threshold==limit,'insufficient schedule')
    # The best early branch for the adaptive controller uses the actual maximum.
    peak,tmax=max((abs(x),t) for t,x in u if t<=min(d[2],d[4])-WARNING)
    check(SECOND<tmax<LATE,'deadline')
    b=boxes(a)
    for i,s in a.items():
        b[i][EARLY]=(at(s,tmax),)*2
    first=critical(b,d)
    check(first.ids==(2,4) and first.noise==F(peak,2) and not first.open,'peak')
    result=[['quantity','exact','decimal']]
    def add(label,x):
        result.append([label,x,f'{float(x):.10f}'])
    add('four_initial_range_mV',spread[0])
    add('four_range_at_s1_mV',spread[1])
    add('available_for_third_s',(x1-y0)/T)
    add('fixed_optimum_time_s',cross/T)
    add('fixed_fails_mV',threshold/M)
    add('adaptive_peak_time_s',F(tmax,T))
    add('adaptive_fails_mV',first.noise/M)
    # The third cycle falls from its start on the first segment. At the
    # following delay its lowest possible start sample reaches cycle 6 + 4 mV.
    (t0,v0),(t1,v1)=a[3][:2]
    slip=F(t1*(v0-a[6][0][1]-40),v0-v1)
    check(0<slip<min(a[3][1][0],a[6][1][0]) and a[6][0][1]>a[6][1][1],
          'first segment')
    b=boxes(a,jitter=slip)
    blockers=[z for z in events(b) if half(d,z.ids)>GOAL and z.noise<=20]
    check(blockers==[(20,False,(3,6),LATE)],'jitter binding pair')
    add('jitter_fails_s',slip/T)
    return cuts,result


def sensitivity(a):
    d={i:s[-1][0] for i,s in a.items()}
    yield ['clock','jitter_s','start_delay_s','first_failing_noise_mV','i','j',
           'third_s','error_2mV_s','error_2p3mV_s','error_2p4mV_s']
    for mode in ('index','grid'):
        for j in ([0] if mode=='index' else (0,1260,2500,5000,8000,8600,8610,10000,
                                               20000,40000,100000)):
            for first in ((j,) if not j else (j,0)):
                b=boxes(a,mode,j,first)
                z=critical(b,d)
                check(not z.open,'unattained first failure')
                e=[ambiguity(b,d,x) for x in (20,23,24)]
                yield [mode,j/T,first/T,f'{float(z.noise/M):.9f}',*z.ids,z.branch//T,
                       *(f'{float(x/T):.6f}' for x in e)]


def run(write=False):
    a=curves()
    cuts,limits=geometry(a)
    save('regions',cuts,write)
    save('fixed',limits,write)
    save('jitter_stress',sensitivity(a),write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
