"""Check printed adversarial alternatives directly, using no pilot imports.

Scaled clock is signed Ah relative to 330 min. Use *decimal output* from
witnesses.csv verbatim rather than regenerating the solver's exact internals.
"""
from fractions import Fraction as F
from math import ceil,floor
from argparse import ArgumentParser

from audit import A,B,LO,HI,d,D,j,T
from files import save,read

u=F(32,1000)
rho=j


def require(test):
    if not test:
        raise ValueError("Adversarial certificate failed")


def historical():
    anchors=[]
    for r in read("../../../physical/zhang"):
        if r["arm"]!="experiment" or r["first_C"]!="1":
            continue
        time=F(r["rest_min"])/120-F(T,7200)
        speed=F(r["second_C"])*F("3.4")
        q=F(r["second_by_difference_Ah"] or r["second_marker_Ah"])
        err=F(".005") if speed>1 else F(".110")
        lo,hi=q-err,q+err
        anchors.append((time+lo/(2*speed),lo-u,time+hi/(2*speed),hi+u))
    require(len(anchors)==6)
    # Pair of lower and upper supports gives exact band compatibility.
    require(all(l-h<=max(0,t-s) for t,l,_,_ in anchors for _,_,s,h in anchors))
    return anchors


def old_bounds(anchors,t):
    low=max([0]+[l-max(0,age-t) for age,l,_,_ in anchors])
    high=min([F("3.4")]+[h+max(0,t-age) for _,_,age,h in anchors])
    return low,high


def check():
    anchors=historical()
    require(old_bounds(anchors,F(0))==(LO-u,HI+d+u))
    horizons={r["budget"]:F(int(r["seconds_num"]),int(r["seconds_den"]))
              for r in read("../horizons") if r["tick_s"]=="1" and r["budget"] in ("50","any")}
    require(B*D<=2*j)
    for budget in ("50","any"):
        # The latest physically visible stop under constant maximal lag.
        s=(horizons[budget]-F(1,1000)-60)/7200
        require(-d<=s<=d-D)
        ranges=[]
        for r in read("../witnesses"):
            if r["budget"]!=budget:
                continue
            v=F(r["low_Ah"])+u
            y=F(r["high_Ah"])-u
            gap=y-v
            require(LO<=v and y<HI+d and gap>d)
            # Last commitment whose earlier result could separate the pair.
            # Any smaller lead stays unreported in both worlds at the horizon.
            g=v+max(0,s)
            a,b=old_bounds(anchors,s)
            require(a<=g<=b and -gap<=s<gap)
            latest=T-7200*(j+A*g-s)
            z=(latest-T)/7200-j-rho
            # Beyond z both worlds need only agree with each other. Their
            # charge gap is <= D at all stops through offset D-gap.
            require(z<D-gap and y+z<LO+D)
            # At D-gap the higher inventory is at most v+D, including clipping.
            require(old_bounds(anchors,D-gap)[0]<=v+D)
            earliest=T-7200*(B*(v+D)-j+gap-D)
            low,high=ceil(earliest),floor(latest)
            require((low,high)==(int(r["earliest_possible_start_s"]),
                                 int(r["latest_possible_start_s"])))
            # Prove each omitted early command reaches the fast stop before
            # D-gap. Each late command stays pending through the cut.
            require((F(T-low+1,7200)+j+D-gap)/B>v+D)
            require((F(T-high-1,7200)+s-j)/A<g)
            ranges.append((low,high,LO+D-y-z,D-gap-z,gap-d))
        if budget=="50":
            require(len(ranges)==51 and all(60<=l<=h for l,h,*_ in ranges))
            require(all(p[0]>q[1] for p,q in zip(ranges,ranges[1:])))
        else:
            require(len(ranges)==1 and ranges[0][0]>ranges[0][1])
        yield dict(budget=budget,pairs=len(ranges),
                   smallest_excess_mAh=float(min(r[4] for r in ranges)*1000),
                   smallest_prefix_slack_mAh=float(min(r[2] for r in ranges)*1000),
                   smallest_bridge_s=float(min(r[3] for r in ranges)*7200))


def run(write=False):
    save("adversary",check(),write)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
