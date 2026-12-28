"""Fractionated wash design and controls for F19. Unit basis 1 g C-LRMO.

All generated Ying streams are explicit scenarios, NOT measured traces.
A_liq, B_liq are inferred net additions to solution, not gross turnovers.
"""
from itertools import product
from math import sqrt, inf, isfinite, comb
from fraction_sources import read, serialize, ROOT

M = {'Li':6.94, 'Mn':54.938, 'Ni':58.693, 'Co':58.933, 'W':183.84,
     'O':15.999, 'H':1.008, 'C':12.011}
TM = ('Mn','Ni','Co')
BEFORE, AFTER = ({k:float(v) for k,v in row.items() if k!='stage'}
                 for row in read('../wash_icp.csv') if row['stage'] in ('coated','washed'))
BASIS = sum(M[k]*n for k,n in BEFORE.items())+2*M['O']
N = 1e6/BASIS  # umol/g per formula coefficient
LOSS = {k:(BEFORE[k]-AFTER[k])*N for k in BEFORE}
W = LOSS['W']
L = LOSS['Li']
R = L-2*W
WP = N*AFTER['W']
NTM = N*sum(BEFORE[k] for k in TM)
M_WATER = 2*M['H']+M['O']
M_TUNG = 2*M['Li']+M['W']+4*M['O']
M_CARB = 2*M['Li']+M['C']+3*M['O']
FRESH = (5.,5.,5.)          # mL of water per g starting material
HELD = (.25,.25,.25)       # mL liquor held at separation
TIMES = (5,15,60)         # cumulative minutes of contact
ENERGY = {r['series']:float(r['E_Whkg']) for r in read('../wash_bracket.csv')
          if r['omit_hidden']=='1' and float(r['x_allowance'])==5}


def liquid(amount, v=FRESH, h=HELD):
    """Simulate well-mixed sequential washes with carryover.

    Return measured mM, filtered umol/g, and terminal entrained umol/g.
    """
    if (not v or len(amount)!=len(v) or len(v)!=len(h)
            or not all(isfinite(x) for row in (amount,v,h) for x in row)):
        raise ValueError('length')
    c,output=[],[]
    retained=old=0.
    for n,fresh,held in zip(amount,v,h):
        if fresh<=0 or not 0<=held<fresh+old or n+retained<0:
            raise ValueError('unphysical liquid balance')
        c.append((n+retained)/(fresh+old))
        output.append((fresh+old-held)*c[-1])
        retained,old = held*c[-1],held
    return c,output,retained


def recover(c,v,h):
    """Net increments in umol/g. h[-1] is not needed to infer the final increment."""
    if (not v or len(c)!=len(v) or len(h)<len(v)-1
            or not all(isfinite(x) for row in (c,v,h) for x in row)):
        raise ValueError('length')
    return [v[j]*x+(h[j-1]*(x-c[j-1]) if j else 0.) for j,x in enumerate(c)]


def concentration_intervals(c, eps, floor=0.):
    """Measured = true*(1+error); ideal hard censor gives 0..floor/(1-eps)."""
    if not 0<=eps<1 or not isfinite(floor) or floor<0 or any(x<0 or not isfinite(x) for x in c):
        raise ValueError('calibration')
    return [(0.,floor/(1-eps)) if x<floor else (x/(1+eps), x/(1-eps)) for x in c]


def corners(v,h,dv,dh):
    """Shared uncertain volumes, terminal hold irrelevant to net increments."""
    if (not v or len(v)!=len(h) or min(v)<=dv or min(h)<dh or min(dh,dv)<0
            or not all(isfinite(x) for row in (v,h,[dv,dh]) for x in row)):
        raise ValueError('volumes')
    for s in product((-1,1),repeat=2*len(v)-1):
        u=[x+dv*t for x,t in zip(v,s)]
        f=[x+dh*t for x,t in zip(h,s[len(v):])]
        if any(a+b<=g for a,b,g in zip(u,[0.]+f,f)):
            raise ValueError('no filtrate')
        yield u,f


def split(c,v,h,k):
    d = recover(c,v,h)
    return sum(d[:k]),sum(d[k:])


def odds(w,l,k,eps=.05,dv=.02,dh=.05,v=FRESH,h=HELD,w_floor=0.,l_floor=0.):
    """Sharp interval for (early W/early Li)/(late W/late Li).

    Adversarial independent per-fraction concentration recoveries *after*
    removing arbitrary common element gains. Decline if a denominator or
    numerator can be nonpositive anywhere in the measurement box.
    """
    if not 0<k<len(v) or len(w)!=len(v) or len(l)!=len(v):
        raise ValueError('interior split')
    wi = concentration_intervals(w,eps,w_floor)
    li = concentration_intervals(l,eps,l_floor)
    lo,hi=inf,-inf
    for u,f in corners(v,h,dv,dh):
        for sign in (0,1): # max W early for sign 1, min Li early for sign 1
            cw = [pair[sign if i<k else 1-sign] for i,pair in enumerate(wi)]
            cl = [pair[1-sign if i<k else sign] for i,pair in enumerate(li)]
            a,b = split(cw,u,f,k)
            c,d = split(cl,u,f,k)
            if min(a,b,c,d)<=0:
                return None
            o = a*d/(c*b)
            lo,hi=min(lo,o),max(hi,o)
    return lo,hi


def excess(w,l,k=0,eps=.05,gain=.02,dv=.02,dh=.05,v=FRESH,h=HELD,w_floor=0.,l_floor=0.):
    """Exact interval for net late Li - 2W after split k. k=0 gives the total.

    Each element has an additional independent gain common to all its
    fractions. Signs at the transfer boundary must be reversed.
    """
    if not 0<=k<len(v) or not 0<=gain<1 or len(w)!=len(v) or len(l)!=len(v):
        raise ValueError('cut or gain')
    wi = concentration_intervals(w,eps,w_floor)
    li = concentration_intervals(l,eps,l_floor)
    candidates=[]
    for u,f in corners(v,h,dv,dh):
        for sign in (0,1):   # late Li high and W low when sign=1
            cw = [pair[sign if i<k else 1-sign] for i,pair in enumerate(wi)]
            cl = [pair[1-sign if i<k else sign] for i,pair in enumerate(li)]
            b = split(cw,u,f,k)[1]
            d = split(cl,u,f,k)[1]
            candidates.extend(d/(1+x)-2*b/(1+y)
                              for x,y in product((-gain,gain),repeat=2))
    return min(candidates),max(candidates)


def scale_for_tie(ratio):
    """Independent relative errors on FOUR integrated totals, no carry."""
    return abs(sqrt(ratio)-1)/(sqrt(ratio)+1)


def cumulative_timing(temp):
    # Normalize the observed kinetic shape, never the magnitude, for a scenario.
    m = {int(r['nominal_min']):float(r['Li_mM']) for r in read('hartmann_kinetics.csv')
         if int(r['temp_C'])==temp}
    return [m[t]/m[60] for t in TIMES]


def increments(cum,total):
    return [total*(a-b) for a,b in zip(cum,[0.]+list(cum))]


def scenarios():
    for temp in (70,90):
        b = cumulative_timing(temp)
        for model,a in [('front',(.85,.98,1.)), ('moderate',(.55,.75,1.)),
                        ('lockstep',b), ('slow',(.15,.45,1.))]:
            w = increments(a,W)
            r = increments(b,R)
            l = [2*i+j for i,j in zip(w,r)]
            yield str(temp)+'_'+model, w,l
    # Distinct null with different endpoint. Li2WO4-only removal, no R.
    w = increments((.85,.98,1.),W)
    yield 'salt_only',w,[2*x for x in w]


def streams():
    for key,w,l in scenarios():
        cw,fw,hw = liquid(w)
        cl,fl,hl = liquid(l)
        for j,t in enumerate(TIMES):
            yield dict(scenario=key,end_min=t,W_net_umol=w[j],Li_net_umol=l[j],
                       R_net_umol=l[j]-2*w[j],W_mgL=cw[j]*M['W'],Li_mgL=cl[j]*M['Li'],
                       W_in_filtrate_umol=fw[j],Li_in_filtrate_umol=fl[j],
                       W_in_cake_liquor_umol=cw[j]*HELD[j],Li_in_cake_liquor_umol=cl[j]*HELD[j])


def timing():
    for key,w,l in scenarios():
        cw,fw,hw = liquid(w)
        cl,fl,hl = liquid(l)
        for k in (1,2):
            a,b=sum(w[:k]),sum(w[k:])
            c,d=sum(l[:k]),sum(l[k:])
            r = a*d/(b*c)
            for eps,dv,dh in ((.05,.02,.05),(.15,.05,.10)):
                u = odds(cw,cl,k,eps,dv,dh)
                lower,upper = excess(cw,cl,k,eps,.02,dv,dh)
                z = shares(cw,k,eps=eps,dv=dv,dh=dh)
                yield dict(scenario=key,cut_min=TIMES[k-1],recovery_error=eps,
                           fresh_error_mL=dv,hold_error_mL=dh,W_share=a/(a+b),
                           W_share_min=z[0] if z else '',W_share_max=z[1] if z else '',
                           Li_share=c/(c+d),naive_D=sum(fw[:k])/sum(w)-sum(fl[:k])/sum(l),
                           true_D=a/(a+b)-c/(c+d),odds=r,tie_error_integrated=scale_for_tie(r),
                           odds_min=u[0] if u else '',odds_max=u[1] if u else '',
                           sign=('W_early' if u and u[0]>1 else 'Li_early' if u and u[1]<1
                                 else 'uncertain' if u else 'nonpositive_possible'),
                           late_R_umol=d-2*b,R_min=lower,R_max=upper,
                           TM_max_if_Li_per_TM_2=max(0.,lower/2))


def solution():
    for key,w,l in scenarios():
        if key!='70_front':
            continue
        cw,_,_=liquid(w)
        cl,_,_=liquid(l)
        for floor in (0.,.5,10.,50.,100.):   # illustrative as-measured mg/L of each
            for eps in (.05,.15,.30):
                args=dict(eps=eps,w_floor=floor/M['W'],l_floor=floor/M['Li'])
                a,b = excess(cw,cl,0,**args)
                u=odds(cw,cl,2,**args)
                c,d=excess(cw,cl,2,**args)
                yield dict(censor_mgL=floor,error=eps,total_R_min=a,total_R_max=b,
                           late15_R_min=c,late15_R_max=d,odds_min=u[0] if u else '',
                           odds_max=u[1] if u else '')


def inventory():
    """Nominal conditional endpoints, and absolute solid closures."""
    for k in BEFORE:
        a,b=N*BEFORE[k],N*AFTER[k]
        yield dict(element=k,feed_umol=a,product_umol=b,apparent_loss_umol=a-b,
                   mg_removed=(a-b)*M[k]/1000,retained_fraction=b/a,
                   opposing_error_to_hide=(a-b)/(a+b),
                   avg_15mL_mgL=(a-b)*M[k]/15)


def host_screen():
    """Screen nuisance budgets at endpoint assuming nominal Li/W solution values."""
    _,w,l = next(scenarios())
    cw,cl = liquid(w)[0],liquid(l)[0]
    for eps,g,dv,dh in ((0.,0.,0.,0.),(.05,.02,.02,.05),(.15,.02,.05,.10)):
        low=excess(cw,cl,eps=eps,gain=g,dv=dv,dh=dh)[0]
        for tm in (0.,sum(LOSS[k] for k in TM),.005*NTM):
            for carb in (0.,.13,.21,.32):
                extra=low-2*tm-2*(carb/100)*1e6/M_CARB
                yield dict(recovery_error=eps,gain=g,dv=dv,dh=dh,
                           TM_upper_umol=tm,carbonate_upper_wt_pct=carb,
                           R_min=low,margin_umol=extra,
                           W_to_refix_if_salt_umol=max(0.,extra/2),
                           fraction_nominal_W_product=max(0.,extra/2)/WP)


def capture():
    """Maximum undifferentiated loss of W and host allowed by absolute solids.

    Conditional scenario with centered S2 inventories and the 70_front
    dissolved Li lower limit. Opposing errors on all absolute inventories.
    """
    _,_,l = next(scenarios())
    l_floor=excess([0.]*3,liquid(l)[0])[0]
    wh=(BEFORE['W']+AFTER['W'])*N
    th=sum((BEFORE[k]+AFTER[k])*N for k in TM)
    tm=sum(LOSS[k] for k in TM)
    for max_li_per_tm in (0.,2.):
        for pct in (0.,.13,.21):
            carbon=2*(pct/100)*1e6/M_CARB
            gap=l_floor-2*W-max_li_per_tm*tm-carbon
            slope=2*wh+max_li_per_tm*th
            for e in (0.,.00025,.0005,.001,.005):
                yield dict(Li_solution_low=l_floor,Li_per_TM=max_li_per_tm,
                           carbonate_wt_pct=pct,solid_error=e,
                           W_loss_max=W+e*wh,TM_loss_max=tm+e*th,
                           margin=gap-e*slope,error_to_erase=max(0.,gap/slope))


def labels():
    """Dual tracer sensitivity after backgrounds. Illustrative, not instrument limits."""
    for f in (1., 1-cumulative_timing(70)[0], 1-cumulative_timing(70)[1],
              1-cumulative_timing(90)[1]):
        r=f*R
        for p in (.02,.10,.50):
            # Reference oxygen pool is 2 per normalized initial formula.
            yield dict(fraction_R=f,label_atom_excess=p,H_aim_umol=r,
                       H_per_feed_TM_pct=100*r/NTM,
                       matched_water_mg=r*M_WATER/2000,
                       D_signal_umol=p*r,O18_hydration_umol=p*r/2,
                       O18_hydration_atom_ppm=1e6*p*r/(4*N),
                       error_each_max_umol_for_midpoint=p*r/6,
                       O18_error_each_atom_ppm=1e6*p*r/(12*N),
                       independent_O_exchange_pct_to_midpoint=100*r/(8*N),
                       element_loss_mg=(M['Li']-M['H'])*r/1000)


def yield_gate():
    # Ideal salt stripping + proton exchange on excess. Terminal entrainment
    # ignored here. These are comparative thresholds, not estimated yields.
    for key,w,l in scenarios():
        if not key.endswith('_front'):
            continue
        def dry_yield(k):
            a,b=sum(w[:k]),sum(l[:k])
            return 1-(a*M_TUNG+(b-2*a)*(M['Li']-M['H']))/1e6
        yf = dry_yield(3)
        for k,t in enumerate(TIMES,1):
            y=dry_yield(k)
            for extra in (0.,.03):
                if k==3 and extra>0:
                    continue
                # Stress an additional proportional yield penalty on shorter route only.
                active=y*(1-extra)
                yield dict(scenario=key,stop_min=t,ideal_Y=y,extra_cut_loss=extra,
                           W_retained_feed_fraction=1-sum(w[:k])/(N*BEFORE['W']),
                           W_removed_pct_target=100*sum(w[:k])/W,
                           R_released_pct_target=100*(sum(l[:k])-2*sum(w[:k]))/R,
                           E_tie_no_wash_Whkg=ENERGY['C16']/active,
                           E_tie_hour_Whkg=ENERGY['W16']*yf/active)


def empirical():
    for row in read('hartmann.csv'):
        if row['source']=='VI':
            continue
        q={el:5*float(row[el+'_mgL'])/M[el] for el in ('Li',*TM)}
        tm=sum(q[k] for k in TM)
        yield dict(condition=row['variable'],**{k+'_umol':v for k,v in q.items()},
                   TM_umol=tm,TM_to_Li=tm/q['Li'],Li_minus_2TM=q['Li']-2*tm)


def graphite():
    q={(r['series'],int(r['cycle'])):float(r['q_mAhg']) for r in read('hartmann_graphite.csv')}
    for other in ('none','received','thin'):
        for old,new in ((14,18),(14,20),(8,18),(8,20),(14,100),(18,100)):
            a,b,c,d = q['post',old],q['post',new],q[other,old],q[other,new]
            ratio=b*c/(a*d)
            # (b-E)(c-E) -(a+E)(d+E) is affine in E.
            for err in (1.,7.,10.):
                yield dict(reference=other,initial_cycle=old,return_cycle=new,
                           error_mAhg=err,post_change_mAhg=b-a,reference_change_mAhg=d-c,
                           swing_mAhg=(b-a)-(d-c),ratio=ratio,
                           ratio_min=(b-err)*(c-err)/((a+err)*(d+err)),
                           ratio_max=(b+err)*(c+err)/((a-err)*(d-err)),
                           absolute_err_to_tie=abs(b*c-a*d)/(a+b+c+d),
                           relative_err_to_tie=scale_for_tie(ratio),
                           YV_ratio_for_first_tie=c/a,YV_ratio_for_return_tie=d/b)


P0 = .0759
P1 = .95
DIEHL = read('diehl.csv')
D0,D1 = (float(row['reported_pm_pct'])/100 for row in DIEHL[:2])
DREAD = max(float(row['reported_pm_pct'])/100 for row in DIEHL if row['component']=='electrolyte')


def li_bounds(inlet,carry,mobile,p,dp=DREAD,d0=D0,d1=D1,dI=.01,dC=.10,dM=.05):
    """Estimate Li origin, including unknown transfer between old and new pools.

    Inlet I (tagged Li). Prior carry C (old Li). Terminal mobile M (both).
    Total atoms in umol, p is the measured Li-6 atom fraction. Relative
    errors on amounts are box radii around these readings. End-member
    abundances and final atom fraction get absolute errors.
    Negative outer limits on net removal/uptake are deliberately retained.
    """
    if not (0<=P0-d0<=P0+d0<P1-d1<=P1+d1<=1 and 0<=p<=1 and dp>=0):
        raise ValueError('labels')
    if (min(inlet,carry,mobile,dI,dC,dM)<0 or max(dI,dC,dM)>=1
            or not all(isfinite(x) for x in (inlet,carry,mobile,dp,dI,dC,dM))):
        raise ValueError('mass')
    # Source fractions in [0,1]. Intersect the unconstrained fraction
    # interval with the simplex. Do not enforce uptake <= inlet separately.
    lo = max(0., (P1-d1-(p+dp))/(P1-d1-(P0-d0)))
    hi = min(1., (P1+d1-(p-dp))/(P1+d1-(P0+d0)))
    if lo>hi:
        raise ValueError('inconsistent isotope model')
    C=(carry*(1-dC),carry*(1+dC))
    I=(inlet*(1-dI),inlet*(1+dI))
    E=(mobile*(1-dM),mobile*(1+dM))
    return dict(net_low=E[0]-I[1]-C[1],net_high=E[1]-I[0]-C[0],
                old_low=lo*E[0]-C[1],old_high=hi*E[1]-C[0],
                uptake_low=I[0]-(1-lo)*E[1],uptake_high=I[1]-(1-hi)*E[0])


def pulse_gap(I,c,base,r,dp=DREAD,d0=D0,d1=D1):
    """Worst-case difference in readout under two fixed physical hypotheses.

    End-member and readout uncertainties are independent in competing
    worlds. This direct design test treats inlet and carry amounts as exact.
    """
    a=c+base
    return ((P1-P0)*r - d0*(2*a+r)-d1*(2*I-r))/(a+I)-2*dp


def upper_dose(c,base,r,dp=DREAD,d0=D0,d1=D1):
    """Supremum amount of tagged Li with strictly separated readout bands."""
    a=c+base
    return ((P1-P0)*r-d0*(2*a+r)+d1*r-2*dp*a)/(2*(d1+dp))


def pulses():
    for key,w,l in scenarios():
        if not key.endswith('_front'):
            continue
        cl,fl,hl=liquid(l)
        c=cl[1]*HELD[1]    # retained after stage 2
        base=2*w[-1]
        r=l[-1]-base
        for scale in (1,2):
            err=dict(dp=scale*DREAD,d0=scale*D0,d1=scale*D1)
            for dose in (10,15,25,50,100,200):
                I=FRESH[-1]*dose
                Mout=I+c+base
                for model,b,u in [('suppressed',base,0.),('replaced',base+r,r)]:
                    p=(P0*(c+b)+P1*(I-u))/Mout
                    yield dict(scenario=key,model=model,error_scale=scale,Li_in_mM=dose,
                               I_umol=I,carry_umol=c,mobile_umol=Mout,p6=p,
                               old_net_umol=b,uptake_umol=u,net_umol=b-u,
                               min_readout_gap=pulse_gap(I,c,base,r,**err),
                               max_dose_mM=upper_dose(c,base,r,**err)/FRESH[-1],
                               **li_bounds(I,c,Mout,p,**err))


def shares(w,k,v=FRESH,h=HELD,eps=.05,dv=.02,dh=.05):
    """Sharp lower/upper fraction of net W that is early for a positive split."""
    if not 0<k<len(v) or len(w)!=len(v):
        raise ValueError("interior split")
    box=concentration_intervals(w,eps)
    out=[]
    for u,f in corners(v,h,dv,dh):
        for sign in (0,1):
            a,b=split([z[sign if i<k else 1-sign] for i,z in enumerate(box)],u,f,k)
            if min(a,b)<=0:
                return None
            out.append(a/(a+b))
    return min(out),max(out)


def conductivity():
    """Exact aliases for a two-solute, linear conductivity proxy.

    Coefficient alpha is the response of 1 mole of Li2WO4 relative to
    1 mole of a LiOH-like solute. No physical conductivity is assigned.
    """
    _,w,l = next(scenarios())
    delta=(-25.,10.,15.)
    for alpha in (.5,1.,2.):
        for label,scale in [('original',0.),('alias',1.)]:
            x=[a+scale*t for a,t in zip(w,delta)]
            y=[b-2*a-scale*alpha*t for a,b,t in zip(w,l,delta)]
            z=[2*a+b for a,b in zip(x,y)]
            cw,cr,cl=(liquid(j)[0] for j in (x,y,z))
            for k,t in enumerate(TIMES):
                share=sum(x[:k+1])/sum(x)
                yield dict(alpha=alpha,model=label,end_min=t,W_net=x[k],R_net=y[k],Li_net=z[k],
                           W_share=share,D=share-sum(z[:k+1])/sum(z),
                           normalized_signal=alpha*cw[k]+cr[k])


def paired():
    """Illustrative paired control upper budgets at the 15 minute cutoff."""
    for row in timing():
        if row['cut_min']!=15 or not row['scenario'].endswith('_front'):
            continue
        for tm,other in [(0.,0.),(5.,10.)]:
            upper=row['R_min']-2*tm-other
            for sham in (0.,15.,35.):
                yield dict(scenario=row['scenario'],recovery_error=row['recovery_error'],
                           TM_upper=tm,additional_Li_upper=other,sham_upper=sham,
                           sham_tie=upper,margin=upper-sham)


def win_prob(n,p,at_least):
    return sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(at_least,n+1))


def trial():
    for probability in (.5,.7,.8,.9,.95):
        for threshold in (9,10,11):
            yield dict(lots=12,required_wins=threshold,p_win=probability,
                       probability_pass=win_prob(12,probability,threshold))


GENERATORS = {'streams':streams, 'separation':timing, 'detection':solution,
              'inventory':inventory, 'alternatives':host_screen, 'tracers':labels,
              'decision':yield_gate, 'metals':empirical, 'history':graphite, 'pulse':pulses,
              'capture':capture,'conductivity':conductivity,
              'paired':paired,'trial':trial}

if __name__ == '__main__':
    for name, fn in GENERATORS.items():
        (ROOT/(name+'.csv')).write_text(serialize(fn()))
