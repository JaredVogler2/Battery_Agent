"""Raw cumulative-meter independent transfer checks. Only Python standard library."""
from pathlib import Path
from collections import defaultdict, namedtuple
from statistics import fmean,median
from bisect import bisect_left
import sys,traceback
Row=namedtuple('Row','n time h v i q w temp stepq stepw')
def lookup(points):
    knots=defaultdict(list)
    for v,w in points:knots[v].append(w)
    x=sorted(knots); y=[fmean(knots[v]) for v in x]
    def interp(v):
        if v<=x[0]:return y[0]
        if v>=x[-1]:return y[-1]
        j=bisect_left(x,v)
        return (y[j]*(v-x[j-1])+y[j-1]*(x[j]-v))/(x[j]-x[j-1])
    return interp,len(points)-len(x)
def measure(path,verbose=False):
    cache=[]; meta={}
    from io import StringIO
    data=path.read_bytes()
    if data.count(b'~Resultfile')>1:
        off=data.rindex(b'~Resultfile')
        assert data[off:].startswith(data[:off])
        data=data[off:]
    with StringIO(data.decode('latin1')) as f:
        for line in f:
            if line.startswith('~Time'): break
            a,b,c=line.partition(':')
            if b:meta[a[1:]]=c.strip()
        header=line.strip().split('\t')
        names=['~Time[h]','t-Step[h]','U[V]','I[A]','Ah[Ah]','Wh[Wh]','T1[°C]','Ah-Step','Wh-Step']
        ix=[header.index(n) for n in names]
        prev=None
        for line in f:
            z=line.rstrip().split('\t')
            n=int(z[header.index('Line')])
            if n not in (15,16,17,24,25) and not (38<=n<=48 or 64<=n<=76):continue
            if n!=prev: cache.append([]);prev=n
            r=Row(n,*[float(z[j]) for j in ix])
            cache[-1].append(r)
    nums=[b[0].n for b in cache]; cap=float(meta['Nominal battery capacity [Ah]'])
    assert nums[:8]==[15,16,17,15,16,17,24,25],nums[:8]
    def profile(start,end):
        b=cache[start:end+1]
        ref=cache[start-1][-1]
        last=b[-1][-1]
        q,w=ref.q-last.q,ref.w-last.w
        dq=dw=ah=wh=0.
        for s in b:
            h=0.
            dq-=s[-1].stepq
            dw-=s[-1].stepw
            for r in s:
                assert r.h>=h
                ah-=(r.h-h)*r.i
                wh-=(r.h-h)*r.i*r.v
                h=r.h
        return q,w,ah,wh,dq,dw
    half=profile(4,5);slow=profile(7,7)
    h=half[1]/slow[1];ex=(19*h-10)/9
    curve,ties=lookup([(r.v,r.w-cache[7][-1].w)for r in cache[7]])
    checks=[]
    for ref in (half,slow):checks.append(max(abs(ref[2]/ref[0]-1),abs(ref[3]/ref[1]-1)))
    def seq(a,b,c,last):
        end=len(nums)-1-nums[::-1].index(last)
        starts=[j for j,n in enumerate(nums)if n in(a,b,c)]
        result=[]
        for j in starts:
            pause=cache[j][-1]
            q,w,ah,wh,sq,sw=profile(j+1,end)
            result.append((pause.v,w,pause.temp))
            if j==starts[0]:q0,w0=q,w
            checks.append(max(abs(ah-q)/q0,abs(wh-w)/w0))
            assert abs(w-sw)<1e-5 and abs(q-sq)<1e-5
            assert .95<pause.h<1.05 and all(abs(r.i)<1e-4 for r in cache[j])
        assert all(u[1]>v[1] for u,v in zip(result,result[1:]))
        return result
    small=seq(38,40,48,46)
    fast=seq(65,68,76,74)
    stair,t2=lookup([(v,w) for v,w,t in small])
    vals=[(v,w,curve(v),stair(v),curve(v)*h,curve(v)*ex)for v,w,t in fast]
    errors=[[t[k]-t[1] for t in vals]for k in range(2,6)]
    def mae(e):return fmean(map(abs,e))
    err=errors[-1]
    def span(values):return (min(values),max(values))
    def temp(ns): return span([r.temp for step in cache if step[0].n in ns for r in step])
    def nominal(n):
        return -median([r.i for s in cache if s[0].n==n for r in s])/cap
    byv=defaultdict(list)
    for v,w,t in fast:byv[v].append(w)
    worst_gap=max((max(g)-min(g)for g in byv.values()))
    worst_volt=[(k,z)for k,z in byv.items()if max(z)-min(z)==worst_gap]
    if verbose:
        print("tied fast voltage",len(fast)-len(byv),worst_gap,worst_volt[:1])
        print("pulse max error",err.index(max(err))+1)
        print("temperature means", fmean(t for v,w,t in fast))
    last=cache[-1][-1];info=(
        path.name,meta.get('Battery serial'),meta.get('Start of Test'),meta.get('Testplan'),len(small),len(fast),
        half[1],slow[1],h,ex,*map(mae,errors),fmean(err),max(err),max(map(abs,err)),mae(err[1:-1]),100*mae(err)/slow[1],sum(e>0 for e in err),
        100*max(checks),100*checks[0],100*checks[1],100*max(checks[2:]),
        *[nominal(m)for m in [16,25,46,74]],*temp([25]),*temp([16,17]),*span([t for v,w,t in fast]),*temp([66,72,73,74]),
        last.v,last.i,ties,t2,sum(e>0 for e in errors[0]),sum(e>0 for e in errors[1]), len(fast)-len(byv), worst_gap,err.index(max(err))+1)
    print(','.join(map(str,info)),flush=True)
    if verbose:
        print('half/slow counters',half,slow)
        print('max absolute',vals[abs_index(err)],'max positive',vals[err.index(max(err))])
        print('Q ranges',*[span([r.q for s in cache if s[0].n==n for r in s])for n in [16,25]])
def abs_index(e): return max(range(len(e)),key=lambda i:abs(e[i]))
if __name__=='__main__':
    print('file,serial,start,plan,n01,n1,Wh_half,Wh_slow,ratio,ext,mae_slow,mae_stair,mae_ratio,mae_ext,bias_ext,max_over,max_abs,interior_mae,normalized_pct,positive,totalerr_pct,halferr_pct,slowerr_pct,pulseerr_pct,C16,C25,C46,C74,T25lo,T25hi,T16lo,T16hi,restlo,resthi,fastlo,fasthi,endV,endI,ties,stairties,slowover,stairover,fast_ties,fast_gap,peak_pulse')
    for p in sys.argv[1:]:
        try:measure(Path(p),len(sys.argv)<=3)
        except Exception:print('ERROR',p);traceback.print_exc()
