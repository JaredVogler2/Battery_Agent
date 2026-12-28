"""Regenerate all sensitivity tables with fractions, rounding only for display."""
from fractions import Fraction as R
from io import StringIO
import csv
from planner import HERE, Game, Meter, Band, observe
from solve import readings, TARGET
from crossings import Population
from inverse import Incompatible
from endpoint import limits
from crosscheck import bad_starts, excluded, all_blocked, can_share
import lithium
from clock_plot import figure

DEMO=Game(140,100,R(4,5),Meter(170,250,R(1,20)),R(3,25),2)
DSTAR=R(57477026,1598425)


def fmt(z):
    return f"{float(z):.8f}"


def tables():
    outputs={}
    def save(name,columns):
        out=StringIO()
        writer=csv.writer(out,lineterminator="\n")
        writer.writerow(columns.split())
        outputs[name+".csv"]=out
        return writer.writerow

    demo=save("clock_check","stage prior_low prior_high final_width start_h "
              "forbidden_from_h lower_included forbidden_to_h upper_included")
    g,d=DEMO,DSTAR
    k,_=g.step(((R(0),d-4),(102-d,R(98))))
    h=g.decide(0,100,2,d).start
    for name,a,b,n in (("first",0,100,2),("low",0,R(6015117,94025),1),
                       ("high",R(3988883,63937),100,1)):
        t=g.decide(a,b,n,d).start
        bad=bad_starts(g,a,b,d,k if n==2 else None)
        if excluded(t,bad) or all_blocked(g,bad) or (n==1 and not can_share(g,h,a,b)):
            raise ArithmeticError("Independent audit failed")
        for l,left,r,right in bad:
            demo([name,a,b,d,t,l,int(left),r,int(right)])
    prior=Band(g.L,g.cap,((g.target,g.mismatch),),((g.target,g.cap-g.mismatch),))
    lo,hi,_=limits(prior,g.target,g.meter,g.eta,2)
    intervals=save("intermediate","prior_lower prior_upper improved_width improved_exact first_start_h")
    intervals([fmt(lo+4),fmt(hi+4),fmt(d),d,h])

    raw=save("lan","r_pp_h L_pp_h marker_pp u_pp feasible lower_pp upper_pp low_closed high_closed")
    for r in (50,100):
        for speed in (20,50,65,100):
            for u in (0,1,2,3,5):
                key=[r,speed,1,u]
                try:
                    sample=Population(readings(r,1),[u]*6,speed)
                except Incompatible:
                    raw(key+[0,"","","",""])
                    continue
                z=sample.limits(TARGET)
                sample.replay(TARGET,(z.low+z.high)/2)
                raw(key+[1,fmt(z.low),fmt(z.high),int(z.closed_low),int(z.closed_high)])

    schedule=save("schedules","case unit u stamp_seconds n prior_low prior_high diameter_lower "
                  "diameter_upper floor first_start_minutes")
    gates=save("thresholds","case unit u floor_exact floor_blind exact_through_s blind_from_s")
    for case,unit,m,(L,Q,T),us in [
            ("wide","pp",Meter(147,153,R(1,60),R(1,4)),(65,100,TARGET),(0,1,3,5)),
            ("lan","pp",Meter(147,153,R(1,60),R(1,4)),(65,100,TARGET),(0,1,3,5)),
            ("zhang","mAh",Meter(".6732",".6868",R(1,60),".010"),(lithium.L,lithium.Q,R("5.5")),
              (0,5,20,32,48))]:
        scale=1000 if unit=="mAh" else 1
        for U in us:
            u=R(U,scale)
            if case=="wide":
                a,b=R(0),R(Q)
            elif case=="lan":
                z=Population(readings(100,1),[u]*6,L).limits(T)
                a,b=z.low,z.high
            else:
                z=lithium.prior(lithium.data(R(".005"),R(".110")),u).limits(T)
                a,b=z.low,z.high
            exact=Game(L,Q,T,m,0,u).limit(a,b)
            blind=Game(L,Q,T,m,None,u).limit(a,b)
            threshold=lambda w:(w-2*u-2*m.error)*1800/L
            gates([case,unit,U,fmt(scale*exact),fmt(scale*blind),fmt(threshold(exact)),fmt(threshold(blind))])
            # In these cases the full prior strictly exceeds the blind floor.
            if not b-a>blind>exact:
                raise ArithmeticError("Review equal-floor clock thresholds")
            for s in (None,0,30,50,60,90):
                game=Game(L,Q,T,m,None if s is None else R(s,3600),u)
                floor=game.limit(a,b)
                for n in (1,2,3,4,5,6):
                    low,policy=game.budget(a,b,n,22)
                    schedule([case,unit,U,"none" if s is None else s,n,fmt(a*scale),fmt(b*scale),
                              fmt(low*scale),fmt(policy.width*scale),fmt(floor*scale),
                              "" if policy.start is None else fmt(policy.start*60)])

    need=save("concavity","fast_error_mAh slow_error_mAh min_u_mAh exact_u_Ah binding_indices")
    supports=save("support","fast_error_mAh slow_error_mAh line intercept_Ah slope_A")
    curves=save("specimens","fast_error_mAh slow_error_mAh index rest_h rate_A observed_Ah "
                "charge_Ah end_h specimen_shift_Ah")
    for x,y in ((0,0),(5,5),(10,10),(20,20),(40,40),(50,50),(51,51),(5,110)):
        samples=lithium.data(R(x,1000),R(y,1000))
        u,why=lithium.needed(samples)
        need([x,y,fmt(1000*u),u,why])
        lines,worlds=lithium.witness(samples,u)
        for i,(c,k) in enumerate(lines):
            supports([x,y,i,c,k])
        for i,(s,(q,shift)) in enumerate(zip(samples,worlds,strict=True)):
            curves([x,y,i,s.hours,s.rate,s.observed,q,s.age(q),shift])
    files={name:value.getvalue() for name,value in outputs.items()}
    files["clock.svg"]=figure(files["thresholds.csv"])
    return files


if __name__=="__main__":
    for name,data in tables().items():
        (HERE/name).write_text(data)
