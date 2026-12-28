"""M13–14. Passive voltage losses and Qin matched charge/discharge balances."""
import argparse
from array import array
from bisect import bisect_left, bisect_right
from decimal import Decimal as D, localcontext
from itertools import accumulate, islice
from pathlib import Path
import re
from statistics import median
from zipfile import ZipFile

from sodium_inventory import BANDS, TARGETS, budget, ledger, with_endpoints
from sodium_profiles import MASS, WINDOW, read, rows, save, series

# Half-ticks. One voltage unit is 0.05 mV. One capacity unit is 0.005 mAh/g.
ERRORS = (1,100,400)
EXTENDED = (25,30,35,40,45,50,60,80,100,120)
LEVELS = tuple(2*v for v in TARGETS)
FINE = tuple(range(72000,43999,-20))


def charges(z):
    """Read charge up to the same blank separator used by M09 and M12."""
    names = list(next(islice(rows(z,21),2,3))[1])
    latest = {c.encode():3 for c in names}
    index = {c.encode():i for i,c in enumerate(names)}
    values = [array('H') for c in names]
    match = re.compile(rb'<c r="([A-Z]+)([0-9]+)"[^>]*><v>([^<]*)</v></c>')
    with z.open('xl/worksheets/sheet21.xml') as stream:
        carry = b''
        while latest and (chunk:=stream.read(2**20)):
            block = carry+chunk
            cut = block.rfind(b'</row>')+6
            if cut<6:
                raise ValueError('sheet format')
            carry = block[cut:]
            for col,key,value in match.findall(block[:cut]):
                if col not in latest or (i:=int(key))<=3:
                    continue
                n = latest[col]
                if i==n+2:
                    del latest[col]
                    continue
                if i!=n+1:
                    raise ValueError('unexpected charge gap')
                latest[col] = i
                j = index[col]
                x = float(value)*(10000 if j%2 else 100)
                if abs(x-round(x))>1e-6:
                    raise ValueError('unexpected unit')
                values[j].append(round(x))
    if latest or len(values)!=400:
        raise ValueError('incomplete extraction')
    return [dict(enumerate(zip(values[i:i+200:2],values[i+1:i+200:2]),lag))
            for i,lag in ((0,6),(200,4))]


class Branch:
    """Capacity from reversal and running minimum voltage for first passages."""
    def __init__(self,curve,reverse=False):
        q,v = curve
        if (not q or len(q)!=len(v) or q[0] or q[-1]<=0
                or any(b-a not in (0,1) for a,b in zip(q,q[1:]))):
            raise ValueError('invalid branch')
        self.q = array('H',(2*(q[-1]-x) for x in reversed(q))) if reverse else array('H',(2*x for x in q))
        self.v = array('i',(2*x for x in (reversed(v) if reverse else v)))
        self.neg = array('i',accumulate((-x for x in self.v),max))
        self.tick = 2 if reverse else 1

    def bracket(self,low,high):
        """Enclose first crossings for every queried level in [low, high]."""
        if low>high:
            raise ValueError('unordered voltages')
        i,j = bisect_left(self.neg,-high),bisect_left(self.neg,-low)
        if i==0 or j==len(self.q):
            return None
        return self.q[i-1]-self.tick,self.q[j]+self.tick

    def near(self,x):
        # A segment crossing x has endpoints at most one displayed step
        # outside the coordinate-error band. Keep all repeated coordinates.
        radius = self.tick+2
        l,u = bisect_left(self.q,x-radius),bisect_right(self.q,x+radius)
        if not 0<l<u<len(self.q):
            raise ValueError('interior point out of range')
        return min(self.v[l:u]),max(self.v[l:u])


def jump(pair):
    discharge,charge = pair
    return charge.v[0]-discharge.v[0]


def gap(pair,x):
    d,c = pair
    return c.near(x)[0]-d.near(x)[1]


def width(intervals):
    """Lower bound on the span of treated minus control capacity at equal V."""
    if len(intervals)<2:
        raise ValueError('insufficient voltage overlap')
    return max(0,max(l for l,u in intervals)-min(u for l,u in intervals)),len(intervals)


def shifted(pair,error,lo,hi):
    """A constant differential loss in [lo,hi] per matched cycle."""
    control,treated = pair[0][0],pair[1][0]
    intervals = []
    for t in LEVELS:
        a = control.bracket(t-error,t+error)
        b = treated.bracket(t+lo-error,t+hi+error)
        if a and b:
            intervals.append((b[0]-a[1],b[1]-a[0]))
    return width(intervals)


def cover(pair,error,step=10):
    """Continuous offset cover. Each interval is at most 0.5 mV wide."""
    caps = [(jump(p)+2*error)//2 for p in pair]
    # Stored voltages and jumps are even, hence the division is exact.
    if min(caps)<0 or any(jump(p)%2 for p in pair) or step<=0:
        raise ValueError('invalid switch bounds')
    low,high = -caps[1],caps[0]
    return cover_interval(pair,error,low,high,step)


def cover_interval(pair,error,low,high,step=10):
    if low>high or step<=0:
        raise ValueError('invalid cover')
    if low==high:
        return shifted(pair,error,low,high)
    tests = [shifted(pair,error,l,min(l+step,high)) for l in range(low,high,step)]
    return min(x for x,n in tests),min(n for x,n in tests)


def passive(pair,error,slip=False,levels=LEVELS):
    """Enclose equilibrium first passages between both measured branches."""
    def bounds(curves,t):
        d,c = curves
        extra = abs(c.q[-1]-d.q[-1])+2 if slip else 0
        early = d.bracket(t+error,t+error)
        late = c.bracket(t-error,t-error)
        if early and late and late[1]+extra<=d.q[-1]-1:
            if early[0]>late[1]+extra:
                raise ValueError('incompatible branch ordering')
            return early[0],late[1]+extra
    intervals = []
    for t in levels:
        a,b = (bounds(curves,t) for curves in pair)
        if a and b:
            intervals.append((b[0]-a[1],b[1]-a[0]))
    return width(intervals)


def gaps(pairs):
    for j,name in enumerate(('control','oxalate')):
        # mA if 1 C is 100 mA/g NVP, using Table 14 cycle-test masses in mg.
        current = 20*MASS[j][0]/1000
        jumps = [jump(pair[j])/20 for pair in pairs.values()]
        same = sum(a[j][0].q[1]==2 and a[j][0].v[1]==a[j][0].v[0] for a in pairs.values())
        for x in (1,5,10):
            values = [gap(pair[j],200*x)/20 for pair in pairs.values()]
            excess = [v-j for v,j in zip(values,jumps)]
            yield dict(arm=name,from_reversal_mAh_g=x,implied_mA=current,repeated_initial=same,
                jump_min_mV=min(jumps),jump_median_mV=median(jumps),jump_max_mV=max(jumps),
                apparent_min_ohm=min(jumps)/(2*current),apparent_max_ohm=max(jumps)/(2*current),
                interior_lower_min_mV=min(values),interior_lower_max_mV=max(values),
                min_gap_increase_mV=min(excess),above_5mV=sum(z>20 for z in excess),
                above_20mV=sum(z>80 for z in excess))


def summaries(pairs,hist,errors=ERRORS):
    salt,eta = budget(D('.005'))
    for e in errors:
        for method,fn in [('zero',lambda p:shifted(p,e,0,0)),
                          ('constant',lambda p:cover(p,e)),
                          ('passive',lambda p:passive(p,e)),
                          ('slip',lambda p:passive(p,e,True)),
                          ('passive_fine',lambda p:passive(p,e,False,FINE)),
                          ('slip_fine',lambda p:passive(p,e,True,FINE)),
                          ('wide',lambda p:cover_interval(p,e,-5000,5000,step=40))]:
            if e not in ERRORS and method!='wide':
                continue
            data = {k:fn(pair) for k,pair in pairs.items()}
            for band,a,b in BANDS:
                ks = range(a,b+1)
                short = {k:hist[k+3]['prior']+D(data[k][0])/200-salt-eta for k in ks}
                yield dict(model=method,voltage_error_mV=e/20,band=band,count=len(ks),
                    min_levels=min(data[k][1] for k in ks),max_levels=max(data[k][1] for k in ks),
                    min_range_lower_mAh_g=min(data[k][0] for k in ks)/200,
                    max_range_lower_mAh_g=max(data[k][0] for k in ks)/200,
                    min_margin_mAh_g=float(min(short.values())),max_margin_mAh_g=float(max(short.values())),
                    excluded=sum(z>0 for z in short.values()),translation_excluded=sum(data[k][0]>0 for k in ks))


def pulse(z):
    data = list(rows(z,14))
    for col in 'CFJM':
        if 'IR-Drop' not in data[1][1][col]:
            raise ValueError('unexpected Figure 5h')
        vals = [v[col]*1000 for n,v in data if n>2 and col in v and isinstance(v[col],float)]
        yield dict(column=col,count=len(vals),min_mV=min(vals),median_mV=median(vals),max_mV=max(vals))


def run(path,write=False):
    checks,records,_ = read(path)
    if [a['e_minus_f'] for a in checks]!=[5,3]:
        raise ValueError('alignment')
    with ZipFile(path) as z:
        c = charges(z)
        cols = [series(z,20,*s) for s in ('AB','AC','DE','DF')]
        pulses = list(pulse(z))
    data = [tuple(D(str(col[n])) for col in cols) for n in range(1,104)]
    ends = [{n:D(curve[0][-1])/100 for n,curve in arm.items()} for arm in c]
    pairs = {k:[(Branch(records[j][k]['curve']),Branch(c[j][k+3],True)) for j in (0,1)] for k in WINDOW}
    with localcontext() as ctx:
        ctx.prec = 40
        tick = D('.005')
        hist = with_endpoints(ledger(data,tick,D('.1')),data,ends,tick)
        save('polarization_gaps',list(gaps(pairs)),write)
        save('polarization_pulse',pulses,write)
        save('polarization_bounds',list(summaries(pairs,hist)),write)
        severity = summaries(pairs,hist,tuple(20*t for t in EXTENDED))
        save('polarization_variation',[dict(required_span_mV=2*(r['voltage_error_mV']-5),**r)
                                       for r in severity],write)
    print('Verified reversal gaps, 97 paired profiles and continuous offset covers.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
