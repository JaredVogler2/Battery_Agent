"""A partial factorial contrast and stoichiometry test of Ying et al., Figs S16–17."""
from source import read
from chemistry import LI, MN, NI, CO, O, F
W=183.84
TUNG=2*LI+W+4*O


def bounds(v,q,u,dy):
    """Integral bracket over nonincreasing Q(V), rectangular observation errors.

    First point is endpoint Q at fixed cutoff. At other knots the voltage
    coordinate may move by dy. A point at v with Q >= l implies Q >= l up
    to v-dy. For Q <= h it implies Q <= h above v+dy.
    """
    if v[0]!=2.2 or any(x>=y for x,y in zip(v,v[1:])) or v[-1]+dy>=4.6:
        raise ValueError('axis')
    lo,hi=q[0]-u[0],q[0]+u[0]
    if any(a<b for a,b in zip(q,q[1:])) or lo<=0:
        raise ValueError('nonmonotone witness')
    lower,upper,est=2.2*lo,2.2*hi,2.2*q[0]
    knots=sorted(set([2.2,4.6]+[min(4.6,max(2.2,k+d)) for k in v[1:] for d in (-dy,dy)]))
    for x,y in zip(knots,knots[1:]):
        mid=(x+y)/2
        left=max([0.]+[s-e for k,s,e in zip(v,q,u) if mid<k-dy])
        right=min([hi]+[s+e for k,s,e in zip(v,q,u) if mid>k+dy])
        if left>right:
            raise ValueError("inconsistent bands")
        lower+=(y-x)*left
        upper+=(y-x)*right
    for a,b,c,d in zip(v,v[1:]+[4.6],q,q[1:]+[0.]):
        est+=(b-a)*(c+d)/2
    return dict(q_mAhg=q[0],q_low=lo,q_high=hi,E_Whkg=est,E_low=lower,E_high=upper)


def measurements(dx=3.,dy_px=1.5,omit=False):
    out={}
    for name in ('B16','C16','W16','B17','D17'):
        x0,x300,y22=(121.,406.,349.) if name.endswith('16') else (139.5,423.5,348.)
        sy=2.4/(y22-128.5)
        sx=300./(x300-x0)
        v,q,u=[],[],[]
        for r in reversed(read('wash_anchors.csv')):
            if not r[name]:
                continue
            y=int(r['y_px'])
            if omit and name=='C16' and 186<=y<=214:
                continue
            # Final visible row stands in for endpoint with explicit horizontal allowance.
            v.append(2.2 if y==346 else 2.2+(y22-y)*sy)
            q.append((float(r[name])-x0)*sx)
            u.append(sx*(dx+(2 if name=="C16" and 186<=y<=214 else 0)))
        out[name]=bounds(v,q,u,dy_px*sy)
    return out


def parts():
    for dx,dy,omit in ((3.,1.5,0),(5.,2.5,0),(3.,1.5,1),(5.,2.5,1)):
        samples=measurements(dx,dy,omit)
        for key,r in samples.items():
            yield dict(x_allowance=dx,y_allowance=dy,omit_hidden=omit,series=key,**r)


def effects():
    for dx,dy,omit in ((3.,1.5,0),(5.,2.5,0),(3.,1.5,1),(5.,2.5,1)):
        s=measurements(dx,dy,omit)
        for group,pos,neg in [('coated',['W16'],['C16']),('plain',['D17'],['B17']),
            ('interaction',['W16','B17'],['C16','D17']),('controls',['B17'],['B16'])]:
            def delta(key,opp=None):
                return sum(s[i][key] for i in pos)-sum(s[i][opp or key] for i in neg)
            yield dict(x_allowance=dx,y_allowance=dy,omit_hidden=omit,series=group,
                dq=delta('q_mAhg'),dq_min=delta('q_low','q_high'),dq_max=delta('q_high','q_low'),
                dE=delta('E_Whkg'),dE_min=delta('E_low','E_high'),dE_max=delta('E_high','E_low'))


def icp():
    return {r['stage']:{k:float(r[k]) for k in ['Li','Mn','Ni','Co','W']} for r in read('wash_icp.csv')}


def stoich():
    c,z=icp()['coated'],icp()['washed']
    for assumption,keys in [('Mn',['Mn']),('Co',['Co']),('Ni',['Ni']),('sum',['Mn','Co','Ni'])]:
        r=sum(c[k] for k in keys)/sum(z[k] for k in keys)
        li,w=c['Li']-r*z['Li'],c['W']-r*z['W']
        yield dict(conserved=assumption,r_Mn=r,Li_removed=li,W_removed=w,
            Li_per_W=li/w,unassigned_Li=li-2*w,
            r_for_salt_only=(c['Li']-2*c['W'])/(z['Li']-2*z['W']),
            normalized_relative_error_at_tie=(li-2*w)/(c['Li']+2*c['W']+r*(z['Li']+2*z['W'])))


def passive():
    # Null: fixed total delivered charge per initial batch. Remove only passive mass.
    c,z=icp()['coated'],icp()['washed']
    dW=c['W']-z['W']
    metal_mass=sum(c[k]*m for k,m in [('Li',LI),('Mn',MN),('Co',CO),('Ni',NI),('W',W)])
    for dx in (3.,5.):
        cells=measurements(dx)
        for kind,qa,qb in [('center','q_mAhg','q_mAhg'),('adverse','q_high','q_low')]:
            a=cells['C16'][qa]
            b=cells['W16'][qb]
            for oxygen in (0.,2.):
                m=metal_mass+oxygen*O
                # Additional sensitivity even if every Li removed creates a new empty site.
                frac=dW*TUNG/m
                extra=(c['Li']-z['Li'])*F/(m*(1-frac))
                yield dict(x_allowance=dx,bound=kind,assumed_O=oxygen,unwashed_mass=m,
                    qbefore=a,qafter=b,charge_conserving_mass_loss_min=1-a/b,
                    Li2WO4_mass_fraction=frac,max_q_if_only_salt=a/(1-frac),
                    extra_q_if_one_per_Li=extra,
                    residual_if_both=b-a/(1-frac)-extra)


def sensitivity():
    c,z=icp()['coated'],icp()['washed']
    weights=dict(Li=LI,Mn=MN,Ni=NI,Co=CO,W=W)
    def nominal(row):
        return 2*O+sum(row[k]*v for k,v in weights.items())
    m=nominal(c)
    w=nominal(z)
    salt=(c['W']-z['W'])*TUNG
    for dx in (3.,5.):
        cells=measurements(dx)
        for label,k1,k2 in [('point','q_mAhg','q_mAhg'),('adverse','q_high','q_low')]:
            a,b=cells['C16'][k1],cells['W16'][k2]
            # Any extra inert mass initially present and completely removed.
            h=(m-salt)*b/a-m
            for model,extra in [('dry',0.),('ten_waters_per_lost_W',10*(c['W']-z['W'])*18.015),
                ('2wt_pct_inert',m*.02/.98),('5wt_pct_inert',m*.05/.95),
                ('10wt_pct_inert',m*.1/.9)]:
                f=(m-salt)/(m+extra)
                yield dict(dx=dx,case=label,model=model,
                    removal_fraction=1-f,remaining_gain_mAh_per_g_input=f*b-a,
                    extra_inert_wt_pct_at_tie=100*h/(m+h),
                    water_per_removed_W_at_tie=h/(18.015*(c['W']-z['W'])),
                    Mn_retention_at_tie_composition_model=a*(m+extra)/(b*w),
                    opposing_Q_scale_error_at_tie=(f*b-a)/(f*b+a))


def assay():
    c,z=icp()['coated'],icp()['washed']
    # Residual is increasing in Lc and Wz, decreasing in Lz and Wc.
    for eps in (0.,.001,.0025,.005,.01,.02):
        for r in (.98,1.,1.015):
            li=c['Li']-r*z['Li']
            w=c['W']-r*z['W']
            low=li-2*w-eps*(c['Li']+2*c['W']+r*(z['Li']+2*z['W']))
            low_round=low-(1+r)*(.0005+2*.00005)
            yield dict(relative_error=eps,r_Mn=r,minimum_unassigned_Li=low,
                  minimum_including_rounding=low_round,
                  lower_mass_mg_Li_per_nominal_g=1000*low_round*LI/(2*O+c['Li']*LI+
                       c['Ni']*NI+c['Co']*CO+c['Mn']*MN+c['W']*W))


def corroborate(folder):
    """Direct colored-line support independent of capacity fits. Exclude covered orange."""
    import fitz
    import numpy as np
    from source import YSI
    with fitz.open(folder/YSI) as pdf:
        text=' '.join(pdf[31].get_text().split())
        for r in read('wash_icp.csv'):
            if ' '.join(r[k] for k in ['Li','Mn','Co','Ni','W']) not in text:
                raise ValueError('Table S2 mismatch')
        for page,which in [(16,{'B16':'blue','C16':'orange','W16':'red'}),
                           (17,{'B17':'red','D17':'blue'})]:
            pic=pdf[page].get_pixmap(matrix=fitz.Matrix(2.3,2.3),clip=fitz.Rect(15,0,575,600))
            x=np.frombuffer(pic.samples,np.uint8).reshape(pic.height,pic.width,3).astype(float)
            red,green,blue=x.transpose(2,0,1)
            masks=dict(blue=blue-red>50,orange=(red-blue>60)&(green-blue>43),
                       red=(red-green>50)&(red-blue>60)&(green-blue<43))
            for name,color in which.items():
                support=[]
                for anchor in read('wash_anchors.csv'):
                    y=int(anchor['y_px'])
                    if (not anchor[name]) or (name=='C16' and 186<=y<=214):
                        continue
                    k=round(2*float(anchor[name]))
                    support.append(np.any(masks[color][2*y-2:2*y+3,k-6:k+7]))
                # Independent endpoints from the last colored rows, no anchor input.
                end=[]
                for y in range(687,694):
                    pts=np.flatnonzero(masks[color][y,400:620])+400
                    if len(pts):
                        end.append(float(np.median(pts))/2)
                center=float(np.median(end))
                x0,x300=(121.,406.) if page==16 else (139.5,423.5)
                q=(center-x0)*300/(x300-x0)
                target=measurements()[name]['q_mAhg']
                if abs(q-target)>2. or sum(support)<len(support)-2:
                    raise ValueError(f"source check {name}")
                yield dict(series=name,color=color,tested=len(support),supported=int(sum(support)),
                    last_rows=len(end),x_center=center,q_endpoint_mAhg=q,q_difference_mAhg=q-target)


def solution():
    c,z=icp()['coated'],icp()['washed']
    m=2*O+c['Li']*LI+c['Mn']*MN+c['Co']*CO+c['Ni']*NI+c['W']*W
    w=(c['W']-z['W'])/m
    li=(c['Li']-z['Li'])/m
    yield dict(mass_basis_g_mol=m,W_mg_g=w*W*1000,Li_mg_g=li*LI*1000,
        Li_in_Li2WO4_mg_g=2000*w*LI,other_Li_mg_g=1000*(li-2*w)*LI,
        Li2WO4_mg_g=1000*w*TUNG,all_Li_e_equivalent_mAhg=li*F)
