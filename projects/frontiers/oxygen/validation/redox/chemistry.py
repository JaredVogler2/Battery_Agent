"""Electron, mass and lithium balance screens. Inputs and assumptions in README.md."""
from itertools import product
from source import read

LI,MN,NI,CO,O=6.94,54.938,58.693,58.933,15.999
THIO=76.12
SPINEL=LI+2*MN+4*O
LITHIA=2*LI+MN+3*O
F=26801.48  # mAh/mol electrons
TM=.54*MN+.13*NI+.13*CO
PARENT=1.2*LI+TM+2*O


def electrons(metrics):
    # Counterfactuals, computed independently for charge and discharge.
    first={int(r['precursor_pct']):r for r in metrics if r['source']=='S18'}
    for branch,limit,blank in [('charge',1,45.1),('discharge',2,7.2)]:
        q=[float(first[i][branch+'_mAhg']) for i in range(4)]
        for dose,Y,f0 in product((1,2,3),(.9,1.,1.02),(.018,.023,.028)):
            per_sp=F*limit/SPINEL
            h=q[0]/(1-f0)
            f=.102 if dose==2 else (0. if h>per_sp else 1.)
            ceiling=h*(1-f)+per_sp*f
            sulfur=F*8*(dose/100)/(Y*THIO)
            residual=q[dose]-ceiling-sulfur
            yield dict(branch=branch,dose_pct=dose,yield_g_g=Y,bare_spin_frac=f0,
                treated_spin_frac_used=f,q_mAhg=q[dose],host_max_mAhg=h*(1-f),
                spin_max_mAhg=per_sp*f,S_max_mAhg=sulfur,shortfall_mAhg=residual,
                LIC_stress_shortfall_mAhg=residual-blank*(40/60),
                Y_max_to_close_without_LIC=(sulfur*Y/(q[dose]-ceiling) if q[dose]>ceiling else None))


def lithium(metrics):
    first={int(r['precursor_pct']):r for r in metrics if r['source']=='S18'}
    def gap(i):
        return float(first[i]['charge_mAhg'])-float(first[i]['discharge_mAhg'])
    sulfur=.02/THIO
    for Y,f0,f2 in product((.9,1.,1.02),(.018,.023,.028),(.08,.102,.12)):
        new=(f2*Y-f0)/SPINEL
        excess=3*new-2*sulfur
        saved=gap(0)-Y*gap(2)
        yield dict(yield_g_g=Y,f0=f0,f2=f2,spinel_increment_mmol=1000*new,
            Li2MnO3_needed_mg=2000*new*LITHIA,
            Li_release_mmol=3000*new,S_max_mmol=1000*sulfur,
            Li_after_S_mmol=1000*excess,Li_after_S_mg=1000*excess*LI,
            Li_after_S_mAh=excess*F,Li_after_S_C_mmol=1000*(excess-2*sulfur),
            parent_Li2MnO3_Mn_fraction_max=(2*sulfur/new-1)/2,
            Y_max_for_S_only=(f0+2*sulfur*SPINEL/3)/f2,
            f2_max_for_S_only=(f0+2*sulfur*SPINEL/3)/Y,
            feed_fraction_for_S_only=1.5*new*THIO,
            gap_saved_mAh=saved,extra_unavailable_Li_at_tie_mg=1000*saved*LI/F,
            fraction_after_S_at_tie=saved/(F*excess) if excess>0 else None)


def prior_values(L,Ostar,q,ce):
    m=LI*L+TM+O*Ostar
    out=q*m/F
    charge=out*100/ce
    return dict(mass_g_mol=m,charge_mAhg=q*100/ce,discharge_e=out,
                charge_e=charge,gap_e=charge-out,Li_end_one_for_one=L-(charge-out))


def prior():
    for r in read("sulfate_inputs.csv"):
        p=prior_values(*[float(r[k]) for k in ('Li','O_difference','discharge_mAhg','ICE_pct')])
        yield dict(**r,I635_over_I605=float(r['I635'])/float(r['I605']),**p)


def rounding():
    # Positive monotone factors and affine functions of L and O at fixed q, CE.
    def corners(r):
        center=[float(r[k]) for k in ('Li','O_difference','discharge_mAhg','ICE_pct')]
        for sign in product((-1,1),repeat=4):
            v=[x+a*b for x,a,b in zip(center,sign,(.0005,.0005,.05,.05))]
            yield dict(Li=v[0],**prior_values(*v))
    series=list(prior())
    for a,b in [(series[i],series[j]) for i,j in ((0,1),(0,2),(0,3),(2,3))]:
        def margins(s,t):
            return dict(discharge_e=t['discharge_e']-s['discharge_e'],
                charge_e=t['charge_e']-s['charge_e'],
                post_Li_same_gamma_one=t['Li_end_one_for_one']-s['Li_end_one_for_one'],
                min_post_Li=t['Li_end_one_for_one']-float(s['Li']),
                max_post_Li=float(t['Li'])-s['Li_end_one_for_one'])
        edges=[margins(s,t) for s,t in product(corners(a),corners(b))]
        for k,m in margins(a,b).items():
            yield dict(reference=a['cell'],compared=b['cell'],quantity=k,
                nominal=m,rounding_min=min(r[k] for r in edges),rounding_max=max(r[k] for r in edges))


def deliverable():
    for r in prior():
        for irreversible in (0.,.05,.1,.15):
            # Capacity-only ceiling if 100% of positive first charge transfers lithium.
            q=max(0.,min(r['discharge_e'],r['charge_e']-irreversible))
            yield dict(cell=r['cell'],negative_sink_per_0p8TM=irreversible,
                       ceiling_e=q,ceiling_mAhg=q*F/r['mass_g_mol'])


def alternative():
    z,d2,d3,d4=list(prior())
    # What D4 mass per 0.8 TM or Li would tie D3 / Z? Fixed other quantities.
    required=F*d3['discharge_e']/float(d4['discharge_mAhg'])
    yield dict(D4_mass_to_tie_D3_discharge=required,
               D4_relative_increase_pct=100*(required/d4['mass_g_mol']-1),
               D4_added_O_equiv=(required-d4['mass_g_mol'])/O,
               D4_extra_Li_to_tie_Z_best_case=z['Li_end_one_for_one']-float(d4['Li']),
               D4_charge_transfer_fraction_min=d4['discharge_e']/d4['charge_e'],
               D3_charge_transfer_fraction_min=d3['discharge_e']/d3['charge_e'])


def depth():
    # Ying et al., charged, Fig. 2B and text. Ratio to lattice oxygen.
    for nm,a,b in [(30,.16,.30),(60,.19,.32)]:
        yield dict(depth_nm=nm,ratio_LRMO=a,ratio_W_spinel=b,
                   two_fraction_LRMO=a/(1+a),two_fraction_W_spinel=b/(1+b),
                   gap_pp=100*(b/(1+b)-a/(1+a)))


def discriminator(metrics,interactions):
    def q(s,d):
        r=next(x for x in metrics if x['source']==s and int(x['precursor_pct'])==d)
        return float(r['discharge_mAhg'])
    pw=next(float(r['dq']) for r in interactions if r['series']=='coated')
    for label,change in [('Jin_1',q('S18',1)-q('S18',0)),('Jin_2',q('S18',2)-q('S18',0)),
                         ('Jin_operando_2',q('S27',2)-q('S27',0)),('Ying_W_wash',pw)]:
        e=change/F
        yield dict(series=label,additional_mAhg=change,mmol_e_per_g=1000*e,
            e_per_nominal_parent=e*PARENT,if_Mn_only_valence_change=e*PARENT/.54,
            if_only_oxygen_mmol_O2_equiv_per_g=1000*e/4,
            if_half_oxygen_mmol_e_per_g=500*e,
            if_half_oxygen_mmol_O2_equiv_per_g=1000*e/8)
