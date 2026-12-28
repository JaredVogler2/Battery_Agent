"""Two explicit synthetic worlds on top of the six Zhang marker intervals.

This is a mathematical stress test in current and time units. It is not a
reanalysis of raw logs and does not predict a real Li-S cell trajectory.
"""
from fractions import Fraction as R
from io import StringIO
import csv
from batches import HERE, plan, fixed_width, Trial, observe
from evaluate import scenarios, lithium, fmt


def setup():
    g,a,b=next((g,a,b) for name,s,g,a,b,_,_ in scenarios() if name=="zhang" and s==30)
    data=lithium.data(R(".005"),R(".110"))
    band=lithium.prior(data,g.mismatch)
    w=fixed_width(g,a,b,6)
    low,high=a+g.mismatch,a+w-g.mismatch
    return g,a,b,w,data,band,low,high


def overlap(x, a, b):
    return min(b,max(a,x))


def sample(band,g,low,high,world,t,rate=None):
    """Specimen level at t, or charge to stop for a given start t and rate."""
    if world not in (0,1):
        raise ValueError("Use one of the two worlds")
    factor=1 if rate is None else 1-g.L/rate
    if factor<=0:
        raise ValueError("Slow test")
    # On a positive-part rising line, substitution t -> t+q/r followed
    # by solving for q preserves min and max because all slopes are < r.
    level=low if world==0 else high
    raw=overlap((level+g.L*(t-g.target))/factor,low,high)
    roof=min([g.cap]+[max(v,(v+g.L*(t-s))/factor) for s,v in band.roofs])
    floor=max([R(0)]+[min(v,(v+g.L*(t-s))/factor) for s,v in band.floors])
    return overlap(raw,floor,roof)


def series():
    g,a,b,w,data,band,low,high=setup()
    m=g.meter
    def q(i,t,r=None):
        return sample(band,g,low,high,i,t,r)

    def ref(i,t):
        v=band.limits(t)
        return overlap(q(i,t)+(2*i-1)*g.mismatch,v.low,v.high)

    records=[]
    def append(stage,i,j,h,true,r,charge,report):
        end=true+charge/r
        value=ref(i,end)
        if (abs(value-charge)>g.mismatch or
                (stage!="old" and (q(i,end)!=charge or
                 not m.slow<=r<=m.fast or abs(h-true)>m.drift or
                 abs(charge-report)>m.error))):
            raise ArithmeticError("Witness disagreement at stop")
        records.append((stage,i,j,h,true,r,charge,report,end,value,ref(i,g.target)))
        return end

    for i in (0,1):
        if ref(i,g.target)!=a+i*w:
            raise ArithmeticError("Wrong target")
        for j,point in enumerate(data,1):
            c=overlap(q(i,point.hours,point.rate),point.low,point.high)
            # Each old specimen uses its own shifted and clipped reference.
            append("old",i,j,point.hours,point.hours,point.rate,c,point.observed)

    def common(starts,stage):
        updated=band
        for j,h in enumerate(starts,1):
            early=h-m.drift
            c2=q(1,early,m.fast)
            end=early+c2/m.fast
            c1=q(0,end)
            low_h=end-c1/m.fast
            report=(c1+c2)/2
            for i,origin,charge in [(0,low_h,c1),(1,early,c2)]:
                if append(stage,i,j,h,origin,m.fast,charge,report)!=end:
                    raise ArithmeticError("End ages differ")
            updated=observe(updated,Trial(h,m),report,g.mismatch,end,g.eta)
        return updated

    fixed=plan(g,a,b,(6,),w)
    final=common(fixed.starts,"fixed").limits(g.target)
    if final.low!=a or final.high!=a+w:
        raise ArithmeticError("Did not attain fixed width")
    goal=R(".107")
    first=plan(g,a,b,(3,3),goal)
    mid=common(first.starts,"first")
    v=mid.limits(g.target)
    follow=plan(g,v.low,v.high,(3,),goal)
    if not follow.passes:
        raise ArithmeticError("Need additional feedback")
    posts=[v]
    for i in (0,1):
        branch=mid
        for j,h in enumerate(follow.starts,1):
            rate=R(".68")
            charge=q(i,h,rate)
            end=append("second",i,j,h,h,rate,charge,charge)
            branch=observe(branch,Trial(h,m),charge,g.mismatch,end,g.eta)
        post=branch.limits(g.target)
        if not post.low<=a+i*w<=post.high or post.high-post.low>goal:
            raise ArithmeticError("Final interval violated")
        posts.append(post)
    return records,posts


def outputs():
    records,posts=series()
    out=StringIO()
    writer=csv.writer(out,lineterminator="\n")
    writer.writerow("run world cell nominal_min actual_min current_A true_mAh reading_mAh "
                    "end_min reference_end_mAh reference_target_mAh".split())
    for stage,i,j,h,start,r,c,z,t,v,y in records:
        writer.writerow([stage,i,j]+[fmt(x) for x in (60*h,60*start,r,1000*c,1000*z,60*t,1000*v,1000*y)])
    return out.getvalue(),posts


if __name__=="__main__":
    import sys
    data,posts=outputs()
    if "--write" in sys.argv:
        (HERE/"replay.csv").write_text(data)
    elif (HERE/"replay.csv").read_text()!=data:
        raise ValueError("Mismatched replay")
    for v in posts:
        print("mAh",*[fmt(1000*x) for x in (v.low,v.high,v.high-v.low)])
