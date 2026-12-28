"""Deterministic table replay, synthetic monotone histories and timing checks."""
from csv import writer,DictReader
from fractions import Fraction as F
from pathlib import Path
from random import Random
from io import StringIO
from argparse import ArgumentParser
from span_lower import cases,check,lower
from span_upper import (a,b,d,D,A,B,j,rho,K,GAPS,u,eta,Q,Packet,certificate,
                        command,first,lead,minima,update)

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]/"physical"/"zhang.csv"
MINUTE = (5340,5400,5340)


def old_data(path=SOURCE):
    """Reconstruct scaled anchors directly from the six audited intervals."""
    with path.open() as f:
        for item in DictReader(f):
            if item["arm"]=="experiment" and item["first_C"]=="1":
                z = F(item["second_by_difference_Ah"] or item["second_marker_Ah"])
                rate = Q*F(item["second_C"])
                spread = F(".005" if rate==Q else ".110")
                yield F(item["rest_min"])/120,1/(2*rate),z-spread,z+spread


def anchors(samples):
    low = [(s+k*l,l-u) for s,k,l,h in samples]
    high = [(s+k*h,h+u) for s,k,l,h in samples]
    check(len(low)==len(high)==6)
    check(max(y-max(0,t-K) for t,y in low)==a-u)
    check(min(y+max(0,K-t) for t,y in high)==b+u)
    check(all(y<=z+max(0,t-s) for t,y in low for s,z in high))
    return low,high


def crossing(prior,reference,slope,start,alpha,shift):
    """Solve q = F_i(start + alpha*q) in scaled time, clipping to anchors.

    Roots commute with min/max because every residual decreases strictly.
    At alpha=0 this is the point value.
    """
    low,high = prior
    def root(t,y,m):
        return (y+shift+m*(start-t))/(1-m*alpha)
    l = max([shift]+[min(y+shift,root(t,y,1)) for t,y in low])
    h = min([Q+shift]+[max(y+shift,root(t,y,1)) for t,y in high])
    line = root(K,reference,slope)
    return min(Q,max(0,min(h,max(l,line))))


def example(case,prior,samples,gaps):
    rng = Random(401342+case)
    reference = a-u+(b-a+2*u)*F(case%23,22)
    slope = F(case//23%3,2)
    def charge(t,alpha=0,shift=0):
        return crossing(prior,reference,slope,t,alpha,shift)
    check(charge(K)==reference)
    for t,alpha,l,h in samples:
        y = max(l,charge(t,alpha,-u))
        shift = y-charge(t+alpha*y)
        check(y<=h and abs(shift)<=u and charge(t,alpha,shift)==y)
    def jitter(m):
        return rng.choice([-m,m,m*F(rng.randrange(-10,11),10)])
    bounds = a,b
    deadline = None
    stages = []
    for i in range(4):
        leads = first(gaps)[0] if i==0 else (lead(i,bounds[1]),)
        origin = F(sum(gaps[:i]),7200)
        reports = []
        for x in leads:
            issued = F(command(x),7200)
            if deadline is not None:
                check(origin+issued-rho>=deadline)
            t = issued+jitter(rho)
            alpha = (A+B+jitter(A-B))/2
            shift = jitter(u)
            q = charge(t,alpha,shift)
            stop = t+alpha*q
            check(abs((K-t)-x)<=j and charge(stop,0,shift)==q)
            packet = Packet(q+jitter(D/2),stop-K+jitter(eta),stop-K+(rho+jitter(rho))/2)
            reports.append(packet)
        bounds,log = update(i,bounds,leads,reports,gaps)
        check(bounds[0]-u<=reference<=bounds[1]+u)
        if i<3:
            deadline = origin+K+log[-1][0]+rho
        stages.append((leads,log,bounds))
        if bounds[1]-bounds[0]<=d:
            break
    check(bounds[1]-bounds[0]<=d)
    return reference,slope,stages


def synthetic(samples):
    prior = anchors(samples)
    yield ("span_s","cases","commands","still_pending","deadline_extensions",
           "extra_reports_used","largest_width_mAh","largest_case","longest_wait_extra_s")
    for gaps in (GAPS,MINUTE):
        commands=pending=extensions=used=0
        largest=(-1,None)
        longest=0
        count=276
        for i in range(count):
            target,slope,stages = example(i,prior,samples,gaps)
            for leads,log,(l,h) in stages:
                commands += len(leads)
                pending += len(leads)-log[-1][1]
                extensions += len(log)-1
                used += log[-1][1]-log[0][1]
                if len(log)>1:
                    longest = max(longest,7200*(log[-1][0]-log[0][0]))
            largest = max(largest,(1000*(h-l+2*u),i))
        yield (sum(gaps),count,commands,pending,extensions,used,*largest,longest)


def policies():
    yield ("span_s","gap1_s","gap2_s","gap3_s","first_s","second_s",
           "lower_margin_mAh","upper_cut_between_first_probes_mAh")
    for gaps in (minima(),GAPS,MINUTE):
        leads,mid,_=first(gaps)
        yield sum(gaps),*gaps,*map(command,leads),1000*certificate(gaps),1000*mid


def branches():
    yield ("batch","first_rank","first_match","x_min_Ah","x_max_Ah","gate_Ah",
           "common_W_Ah","span_floor_min","origin_conflict_min")
    for *cols,price,gap in cases():
        yield *cols,120*price,None if gap is None else 120*gap


def save(name,rows,write):
    temp=StringIO()
    out=writer(temp,lineterminator="\n")
    for row in rows:
        out.writerow([f"{float(z):.10f}" if isinstance(z,F) else z for z in row])
    path=HERE/(name+".csv")
    if write:
        path.write_text(temp.getvalue())
    check(path.read_text()==temp.getvalue())


def replay(write=False):
    save("branches",branches(),write)
    save("policies",policies(),write)
    save("synthetic",synthetic(list(old_data())),write)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    replay(cli.parse_args().write)
    print(f"Span needs at least {float(120*lower()):.6f} min. "
          f"Sufficient {sum(GAPS)//60} min {sum(GAPS)%60} s.")
