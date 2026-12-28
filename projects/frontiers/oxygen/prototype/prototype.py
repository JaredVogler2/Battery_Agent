"""F14. Two fixed mean voltages across 30 discharges from Zhang et al."""
import argparse
import csv
from hashlib import sha256
import io
from itertools import accumulate
from math import floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = '15b5f6c3c88d31ea4d99939797503afa7ca66362ce7dae1b019e420fd4278460'
N = 200


def table(rows):
    rows = list(rows)
    stream = io.StringIO()
    w = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k: f'{x:.10f}' if isinstance(x, float) else x for k, x in row.items()})
    return stream.getvalue()


def extract(path):
    import openpyxl
    import numpy as np
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('wrong workbook')
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    profiles = list(book['Figure 2c'].values)
    panel = list(book['Figure 2e'].values)[3:]
    book.close()
    assert [r[0] for r in panel] == list(range(5,301))
    perf = [dict(zip('cycle q_LR q_Zr ce_LR ce_Zr v_LR v_Zr'.split(), r)) for r in panel]
    bins, means = [], []
    for col in range(0,60,2):
        k = profiles[2][col]
        assert k == 5*col+10
        xy = [(r[col],r[col+1]) for r in profiles[4:] if isinstance(r[col],(float,int))]
        q,v = np.array(xy).T
        cut = v.argmax()+1
        u,h = q[:cut],v[:cut]
        x,y = q[cut:]-1,v[cut:]
        assert (u[0],u[-1],x[0],x[-1]) == (0,1,0,1)
        assert (np.diff(y)<0).all() and (np.diff(h)>0).all()
        assert (np.diff(x)>=0).all() and (np.diff(u)>=0).all()
        def integral(a,b):
            return np.cumsum(np.diff(a)*(b[:-1]+b[1:])/2)
        # A repeated final coordinate carries no additional area.
        area = np.r_[0.,integral(x,y)]
        f = np.arange(1,N)/N
        j = np.searchsorted(x,f,side='right')-1
        edge_v = np.r_[y[0],np.interp(f,x,y),y[-1]]
        edge_area = np.r_[0.,area[j]+(f-x[j])*(y[j]+edge_v[1:-1])/2,area[-1]]
        means.append(dict(cycle=k,charge=float(integral(u,h)[-1]),discharge=float(area[-1]),
                          median=float(edge_v[N//2]),n_charge=len(u),n_discharge=len(x)))
        for i,mean in enumerate(np.diff(edge_area)*N):
            bins.append(dict(cycle=k,bin=i,maximum=float(edge_v[i]),mean=float(mean),
                             minimum=float(edge_v[i+1])))
    return {'bins.csv':bins,'means.csv':means,'cycling.csv':perf}


class Curve:
    def __init__(self, k, bins):
        self.k = k
        self.bins = bins
        assert len(bins) == N
        self.area = [0., *accumulate(b['mean']/N for b in bins)]
        self.m = self.area[-1]

    def top(self,f,outer=False):
        """Bracket integral through f by a bin average or an endpoint cap."""
        if f >= 1:
            return self.m
        i = floor(f*N)
        t,b = f*N-i,self.bins[i]
        part = t*b['mean']
        if outer:
            part = min(t*b['maximum'],b['mean']-(1-t)*b['minimum'])
        return self.area[i]+part/N

    def gap(self,f,outer=False):
        return (self.top(f,outer)-f*self.m)/(f*(1-f))


def fit(curves,a,outer=False):
    # m0 = S + a*g. Larger g stretches the two endpoints away from m0.
    m = curves[0].m
    lo = max(max((m-c.m)/a,(c.m-m)/(1-a)) for c in curves)+1e-8
    hi = 3.
    def excess(g,c):
        f = a+(c.m-m)/g
        return f*(m+(1-a)*g)-c.top(f,outer)
    def worst(g):
        return max(excess(g,c) for c in curves)
    if not worst(lo)<=0<worst(hi):
        raise ValueError('no valid bracket')
    for _ in range(48):
        mid = (lo+hi)/2
        if worst(mid)>0:
            hi = mid
        else:
            lo = mid
    return lo,max(curves,key=lambda c:excess(lo,c)).k


def sweep(curves):
    for a in (.25,.35,.45,.5,.55,.65,.75,.85):
        g,active = fit(curves,a)
        high,_ = fit(curves,a,True)
        diff = curves[0].m-curves[-1].m
        yield dict(assumed_10=a,limiting_cycle=active,g_feasible=g,g_outer=high,
                   drop_floor=diff/high,drop_witness=diff/g,
                   R=curves[0].m+(1-a)*g,S=curves[0].m-a*g)


def witness(curves,a=.55,end=None):
    g,_ = fit(curves,a)
    if end is not None:
        g = (curves[0].m-curves[-1].m)/(a-end)
    for c in curves:
        f = a+(c.m-curves[0].m)/g
        assert 0 < f < 1 and g <= c.gap(f)+1e-10
        yield dict(cycle=c.k,share=f,mix=g/c.gap(f))


def ledger(cycling):
    for material in ('LR','Zr'):
        q = [r['q_'+material] for r in cycling]
        ce = [r['ce_'+material]/100 for r in cycling]
        loss = [y*(1/x-1) for x,y in zip(ce,q)]
        alt = sum(y*(1-x) for x,y in zip(ce,q))
        yield dict(material=material,q_5=q[0],q_300=q[-1],q_out=sum(q),
                   mean_CE=sum(ce)/len(ce),net_imbalance=sum(loss),
                   if_q_is_charge=alt,positive_only=sum(max(v,0.) for v in loss),
                   fraction_for_20pct_budget=.20*q[0]/sum(loss),
                   CE_for_20pct_budget=sum(q)/(sum(q)+.20*q[0]))


def stress(cycling):
    """Adverse absolute CE shifts. Inputs use percentage points, not fractions."""
    def difference(e):
        def net(name,shift):
            return sum(r['q_'+name]*(100/(r['ce_'+name]+shift)-1) for r in cycling)
        return net('Zr',e)-net('LR',-e)
    lo,hi = 0.,1.
    assert difference(lo)>0>difference(hi)
    for _ in range(50):
        mid = (lo+hi)/2
        if difference(mid)>0:
            lo = mid
        else:
            hi = mid
    for e in (0.,.1,.25,.5,hi,1.):
        yield dict(CE_shift_pp=e,excess_Zr_minus_LR=difference(e))


def dose():
    # Grams per 200 g of starting oxide. Anhydrous phosphate product equivalent.
    for name,al,p in [('Li_approximate',1.,.35),('low',.32*375.13/121.95,.32*132.06/121.95),
                      ('high',375.13/121.95,132.06/121.95)]:
        product = min(al/375.13,p/132.06)*121.95
        yield dict(case=name,Al_nitrate_nonahydrate_g=al,diammonium_phosphate_g=p,
                   AlPO4_equivalent_g=product,wt_percent_of_core=product/2)


def read(name):
    with (HERE/name).open() as file:
        return [{k:float(x) for k,x in r.items()} for r in csv.DictReader(file)]


def curves_from_bins():
    b = read('bins.csv')
    return [Curve(k,[r for r in b if r['cycle']==k]) for k in range(10,301,10)]


def run(source=None,write=False):
    def check(name,rows):
        out = table(rows)
        if write:
            (HERE/name).write_text(out)
        elif (HERE/name).read_text()!=out:
            raise ValueError(name)
    if source:
        for name,rows in extract(source).items():
            check(name,rows)
    curves = curves_from_bins()
    check('bounds.csv',sweep(curves))
    check('witness.csv',witness(curves))
    check('matched.csv',witness(curves,end=.34))
    check('ledger.csv',ledger(read('cycling.csv')))
    check('doses.csv',dose())
    check('stress.csv',stress(read('cycling.csv')))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
    print('Checked 30 profiles, eight share scenarios and two charge ledgers.')
