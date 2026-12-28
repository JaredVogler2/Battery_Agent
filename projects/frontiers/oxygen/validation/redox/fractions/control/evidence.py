"""Offline challenges from patent and literature tables."""
from sources import read, lines


def numeric(name):
    return {r['id']:{k:float(v) for k,v in r.items() if k!='id' and v!='—'}
            for r in read(name)}


def al_gates():
    d=numeric('nakayama.csv')
    sweeps={'minutes':[24,22,8,23,25],'water':[21,19,8,18,20],
            'temperature':[16,14,8,15,17],'transfer':[9,10,11,12,13,26,27]}
    def standard(x):
        return x['Al_ratio_pct']>98 and x['surface_Li_pct']<=.1 and x['Al_probe_g_L']<=1.3
    def process(x):
        return (10<=x['wash_C']<=40 and 500<=x['powder_g_per_L']<=2000 and 20<=x['min']<=120)
    time=[d['E'+str(i)] for i in sweeps['minutes'] if standard(d['E'+str(i)])]
    best=max(time,key=lambda x:x['q_mAh_g'])['Al_probe_g_L']
    floor=round((best+max(x['Al_probe_g_L'] for x in time if x['Al_probe_g_L']<best))/2,8)
    table=[['sweep','id','L_per_kg','C','min','Al_probe_g_L','surface_Li_pct',
            'q_mAh_g','R_relative','process_range','published_thresholds','plus_floor','Li_le_006']]
    for sweep,idx in sweeps.items():
        for i in idx:
            x=d['E'+str(i)]
            table.append([sweep,'E'+str(i),round(1000/x['powder_g_per_L'],6),x['wash_C'],
                          x['min'],x['Al_probe_g_L'],x['surface_Li_pct'],x['q_mAh_g'],x['R_relative'],
                          int(process(x)),int(standard(x)),int(standard(x) and x['Al_probe_g_L']>=floor),
                          int(x['surface_Li_pct']<=.06)])
    return lines(table)


def al_check():
    m=1.015*6.94+.9*58.693+.05*58.933+.05*26.982+2*15.999
    al=1000*.05*26.982/m  # g/kg
    table=[['id','nominal_feed_Al_g_kg','probe_Al_g_kg','probe_Al_pct_input',
            'adverse_low_probe_pct_input','adverse_low_ratio','min_NiCo_loss_pct_if_equal_removal',
            'max_removal_transfer_pct_if_no_NiCo_loss']]
    d=numeric('nakayama.csv')
    for i in [1,8,11,12,*range(14,26)]:
        x=d[f'E{i}']
        z=.8*x['Al_probe_g_L']
        removed_lo=(z-.8*.005)/al
        ratio_lo=(x['Al_ratio_pct']-.5)/100
        loss=max(0,1-(1-removed_lo)/ratio_lo)
        table.append([f'E{i}',*[round(v,7) for v in (al,z,100*z/al,100*removed_lo,
                       ratio_lo,100*loss,100*(1-ratio_lo)/removed_lo)]])
    return lines(table)


def hong():
    d=numeric('hong.csv')
    # Positive weights indicate the longer time or smaller water dose.
    contrasts={
        'time_at_half_g_g':{'E3':1,'E1':-1},
        'time_at_1_g_g':{'C2':1,'C1':-1},
        'half_minus_1_at_5min':{'E1':1,'C1':-1},
        'half_minus_1_at_30min':{'E3':1,'C2':-1},
        'interaction':{'E3':1,'E1':-1,'C2':-1,'C1':1},
        'interaction_E2_in_place_of_E1':{'E3':1,'E2':-1,'C2':-1,'C1':1},
        'LiOH_second_heat_E1_C3':{'E1':1,'C3':-1},
        'change_time_and_water_coated_E4_C4':{'E4':1,'C4':-1},
    }
    cols=['resid_Li_pct','washed_BET_m2_g','washed_pores_cm3_g','mixing_pct',
          'washed_S_cm','q_mAh_g','retention_pct','conditional_q50_mAh_g']
    errs=[.0005,.05,.005,.005,.0005,.05,.5,None]
    table=[['contrast','variable','delta','print_low','print_high','max_extra_relative_error_same_sign']]
    for name,w in contrasts.items():
        for col,err in zip(cols,errs):
            vals=[]
            for s in (0,-1,1):
                total=0
                for label,v in w.items():
                    x=d[label]
                    y=x[col]+err*s*v if err is not None else (
                        (x['q_mAh_g']+.05*s*v)*(x['retention_pct']+.5*s*v)/100)
                    total+=v*y
                vals.append(round(total,8))
            tolerance=None
            if err is None and vals[1]*vals[2]>0:
                sign=1 if vals[1]>0 else -1
                # Relative nuisance z_i multiplies each q*ret before differencing.
                denom=sum((d[label]['q_mAh_g']-.05*v*sign)*(d[label]['retention_pct']-.5*v*sign)
                          /100 for label,v in w.items())
                tolerance=round(min(abs(vals[1]),abs(vals[2]))/denom,9)
            table.append([name,col,*vals,tolerance])
    return lines(table)


def pH():
    table=[['case','pH_each_error','tit_ratio','tit_lo','tit_hi','ideal_ratio',
            'ideal_lo','ideal_hi','overlap']]
    for err in (0,.05,.1,.15,.2):
        vals=[4.6/2.8,(4.6-.35)/(2.8+.15),(4.6+.35)/(2.8-.15),
              10**.6,10**(.6-2*err),10**(.6+2*err)]
        table.append(['Pritzl_wash1_over_wash2',err,*[round(x,6) for x in vals],
                      int(vals[4]<=vals[2] and vals[1]<=vals[5])])
    return lines(table)


def w_transfer():
    data=numeric('goshima.csv')
    rows=[['table','id','W_elution_only','W_and_B_elution','ratios_and_dose',
           'ratio_and_dose_pass_but_R_ge_reference','R_relative']]
    for label,x in data.items():
        w=x.get('W_eluted_pct',999)<=60
        b=w and x.get('B_eluted_pct',-1)>=80
        gate=b and .10<=x.get('W_added_pct',0)<=.38 and .006<=x.get('B_added_pct',0)<=.17
        rows.append([int(x['table']),label,int(w),int(b),int(gate),
                     int(gate and x['R_relative']>=100),int(x['R_relative'])])
    return lines(rows)


def outputs():
    return {'al_gates.csv':al_gates(),'al_balance.csv':al_check(),'hong_effects.csv':hong(),
            'pH.csv':pH(),'w_transfer.csv':w_transfer()}
