"""Compare the projection and policy formulas using independent inputs."""
from fractions import Fraction as R
from random import Random
import argparse
import csv
import sys
from io import StringIO

from audit import HERE, Trial, optimum, check_actions

sys.path.insert(0,str(HERE.parent))
from elapsed import Pair, plan
from solve import readings, TARGET
from crossings import Population
import lithium


def examples():
    yield "wide",Trial(0,100,100,147,153,65,TARGET,0,1)
    lan=Population(readings(100,1),[1]*6,65).limits(TARGET)
    zhang=lithium.prior(lithium.data(".005",".110"),".032").limits("5.5")
    for lag_seconds in (0,60,1800):
        lag=R(lag_seconds,3600)
        yield "lan",Trial(lan.low,lan.high,100,147,153,65,TARGET,lag,1)
        yield "zhang_Ah",Trial(zhang.low,zhang.high,"3.4",".6732",".6868",".5","5.5",lag,".032")
    yield "hidden_pilot",Trial(0,100,100,10,20,1,100)
    yield "hidden_pilot_short",Trial(0,100,100,10,20,1,10)
    yield "hidden_pilot_late",Trial(0,100,100,10,20,1,100,20)
    yield "pilot_known",Trial(0,1,1,10,10,1,2)
    yield "threshold",Trial(0,1,1,4,4,1,2)
    yield "half",Trial(0,1,1,2,2,1,1)
    yield "near_speed",Trial(0,1,1,"1.001","1.01",1,1)
    yield "fixed",Trial(16,88,100,4,20,1,50,11)
    yield "large_cap",Trial(19,65,500,10,20,1,"33.5",".6","7.5")
    yield "huge_delay",Trial(5,200,200,100,150,50,2,5,8)
    yield "mismatch_only",Trial(12,20,25,5,9,4,4,1,4)
    yield "zero_prior",Trial(15,15,20,5,9,4,4)
    yield "zero_target",Trial(0,0,20,5,9,4,0)
    yield "narrow",Trial(37,40,41,5,30,4,8,1,1)


def random_cases(n=650):
    rng=Random(4211)
    for i in range(n):
        A=R(rng.randrange(1,20),20)
        B=R(rng.randrange(1,int(A*20)+1),20)
        a,b=rng.randrange(0,60),rng.randrange(60,101)
        u=R(rng.randrange(17),2) if i%3 else 0
        yield Trial(a,b,b+rng.randrange(20),1/A,1/B,1,A*b+rng.randrange(30),
                    R(rng.randrange(200),10),u)


def compare(t):
    w,x,f=optimum(t)
    p=plan(Pair(t.slope,t.target,t.cap,t.low,t.high,t.rate_min,t.rate_max,t.spread,t.lag))
    if p.width!=w:
        raise ArithmeticError(f"Projection {w} differs from formula {p} for {t}")
    check_actions(t,p.width,p.x,p.fallback,p.mode=="fixed")
    return w,x,f,p


def results():
    out=StringIO()
    writer=csv.writer(out,lineterminator="\n")
    writer.writerow("example prior_lo prior_hi Q r_min r_max L T lag u independent_width "
                    "independent_x independent_f formula_width formula_x formula_f mode".split())
    for name,t in examples():
        w,x,f,p=compare(t)
        writer.writerow((name,*vars(t).values(),w,x,f,p.width,p.x,p.fallback,p.mode))
    return out.getvalue()


def verify(write=False):
    path=HERE/"comparison.csv"
    text=results()
    if write:
        path.write_text(text)
    elif path.read_text()!=text:
        raise ValueError("Table changed")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--random",type=int,default=0)
    args=parser.parse_args()
    verify(args.write)
    for trial in random_cases(args.random):
        compare(trial)
    print(f"{sum(1 for _ in examples())} fixtures plus {args.random} random projections verified.")
