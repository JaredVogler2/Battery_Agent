"""M11–12. External charge and voltage-crossing inventory tests for Qin et al."""
import argparse
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from pathlib import Path
from zipfile import ZipFile

from sodium_profiles import MASS, WINDOW, read, save, series

NA = D('22.98977')
FARADAY = D('96485.33212')
SALT = 2*(NA+D('12.011'))+4*D('15.999')
HOST = 3*NA+2*D('50.9415')+3*D('30.973762')+12*D('15.999')
# Capacity, efficiency (percentage points), and mass allowances.
ERRORS = (('nominal','0','0','0'),('display','.005','.005','.005'),
          ('stress','.005','.1','.005'))
BANDS = (('early',4,20),('middle',21,50),('late',51,100),('all',4,100))
TARGETS = tuple(range(36000,21000,-1000))  # 0.1 mV units


def budget(dm):
    """Independent conservative maxima for the added Na and ratio correction."""
    p0,h0 = map(lambda x:D(str(x)),MASS[0][:2])
    p1,h1,m = map(lambda x:D(str(x)),MASS[1][:3])
    if dm<0 or min(p0,p1,h0,h1,m)<=dm or (h0-dm)/(p0+dm)<=(h1+dm)/(p1-dm):
        raise ValueError('invalid mass box or uncertain ordering')
    salt = (m+dm)/(p1-dm)*2*FARADAY/(D('3.6')*SALT)
    alpha = ((h1-dm)/(p1+dm))/((h0+dm)/(p0-dm))
    eta = (1-alpha)*3*FARADAY/(D('3.6')*HOST)
    return salt,eta


def charge(q,e,dq,de,upper):
    """Extrema of charge and of charge minus discharge, optimized separately."""
    if dq<0 or de<0 or q<=dq or e<=de:
        raise ValueError('invalid capacity or efficiency')
    sign = 1 if upper else -1
    ratio = D(100)/(e-sign*de)
    return (q+sign*dq)*ratio, q*(ratio-1)+sign*dq*abs(ratio-1)


def ledger(records,dq,de):
    """Minimize treated minus control for each endpoint separately."""
    net = D(0)
    history = {}
    for n,(q0,e0,q1,e1) in enumerate(records,1):
        c0,j0 = charge(q0,e0,dq,de,True)
        c1,j1 = charge(q1,e1,dq,de,False)
        history[n] = dict(prior=net,charge=c1-c0,discharge=q1-q0-2*dq,
                          charged=net+c1-c0,net=net+j1-j0)
        net += j1-j0
    return history


def crossings(curve,dv,targets=TARGETS):
    """First downward crossings, including possible shifts within display bins.

    The nominal estimate interpolates. The intervals allow both bracketing
    samples and half a capacity tick. Return rational mAh per g NVP.
    """
    q,v = curve
    if (dv<0 or len(v)!=len(q) or not q or not targets or
            v[0]<=max(targets)+dv or v[-1]>min(targets)-dv):
        raise ValueError('threshold not bracketed')
    if any(a<b for a,b in zip(targets,targets[1:])):
        raise ValueError('thresholds must descend')
    left = mid = right = 1
    out = []
    for u in targets:
        while v[left]>u+dv:
            left += 1
        while v[mid]>u:
            mid += 1
        while v[right]>u-dv:
            right += 1
        a,b = v[mid-1],v[mid]
        estimate = F(q[mid-1],100)+F((q[mid]-q[mid-1])*(a-u),100*(a-b))
        out.append((F(2*q[left-1]-1,200),estimate,F(2*q[right]+1,200)))
    return out


def spread(control,treated):
    if len(control)!=len(treated) or len(control)<2:
        raise ValueError('need matching voltage sets')
    low,center,high = zip(*[(a-f,b-e,c-d) for (d,e,f),(a,b,c) in zip(control,treated)])
    return max(F(0),max(low)-min(high)),max(center)-min(center),max(high)-min(low)


def dec(value):
    return D(value.numerator)/value.denominator


def scan(records):
    shapes = {}
    for dv in (0,50,200):
        shapes[dv] = {k:tuple(map(dec,spread(*(crossings(r[k]['curve'],dv) for r in records))))
                      for k in WINDOW}
    return shapes


def profile_charges(path):
    """Extract the last capacity before the blank charge/discharge separator.

    Called after the M09 hash, header and branch checks. Avoid retaining a
    second copy of the 378 MB XML member.
    """
    from itertools import islice
    import re
    from sodium_profiles import rows

    match = re.compile(rb'<c r="([A-Z]+)([0-9]+)"[^>]*><v>([^<]*)</v></c>')
    with ZipFile(path) as z:
        cols = [c.encode() for c in list(next(islice(rows(z,21),2,3))[1])[::2]]
        latest = {c:(3,b'0') for c in cols}
        result = {}
        with z.open('xl/worksheets/sheet21.xml') as stream:
            carry = b''
            while latest and (chunk:=stream.read(2**20)):
                block = carry+chunk
                cut = block.rfind(b'</row>')+6
                if cut<6:
                    raise ValueError('unexpected sheet row')
                carry = block[cut:]
                for col,key,value in match.findall(block[:cut]):
                    if col not in latest or (i:=int(key))<=3:
                        continue
                    n,v = latest[col]
                    if i==n+1:
                        latest[col] = (i,value)
                    elif i==n+2 and float(value)==0 and float(v)>0:
                        result[col] = D(str(float(v)))
                        del latest[col]
                    else:
                        raise ValueError('charge separator')
    if len(result)!=200:
        raise ValueError('missing charges')
    return [{i+lag:result[c] for i,c in enumerate(part,1)}
            for part,lag in ((cols[:100],5),(cols[100:],3))]


def with_endpoints(hist,data,charges,dq):
    """Use the CE balance through n=6, then direct profile endpoints."""
    output = {n:hist[n] for n in range(1,7)}
    net = hist[6]['net']
    for n in range(7,104):
        c = charges[1][n]-charges[0][n]-2*dq
        d = data[n-1][2]-data[n-1][0]
        output[n] = dict(prior=net,charge=c,discharge=d-2*dq,charged=net+c,net=net+c-d-2*dq)
        net = output[n]['net']
    return output


def cross_check(data,charges):
    accuracy = []
    for j,arm in enumerate(('control','oxalate')):
        residuals = []
        for n in range(7,104):
            q,e = data[n-1][2*j:2*j+2]
            residuals.append(charges[j][n]-100*q/e)
        accuracy.append(dict(arm=arm,matched=len(residuals),max_abs_gap=max(map(abs,residuals)),
                             cumulative_gap=sum(residuals)))
    first = []
    for scenario,qs,es,ms in ERRORS:
        p,_ = budget(D(ms))
        q,e = data[0][2:]
        c = charge(q,e,D(qs),D(es),False)[0]
        unit = FARADAY/(D('3.6')*HOST)
        first.append(dict(scenario=scenario,charge_lower=c,salt_upper=p,
                          apparent_electrons_per_formula=(c-p)/unit,
                          two_e_excess=c-p-2*unit,three_e_excess=c-p-3*unit))
    return accuracy,first


def summarize(data,shapes,charges):
    table,windows,joint = [],[],[]
    for dv,spans in shapes.items():
        for band,a,b in BANDS:
            ks = range(a,b+1)
            windows.append(dict(mV=dv/10,band=band,count=len(ks),
                min_estimate=min(spans[k][1] for k in ks),max_estimate=max(spans[k][1] for k in ks),
                min_lower=min(spans[k][0] for k in ks),max_lower=max(spans[k][0] for k in ks),
                max_upper=max(spans[k][2] for k in ks),
                translation_rejections=sum(spans[k][0]>0 for k in ks)))
    for scenario,qs,es,ms in (*ERRORS,('profiles','0','0','0'),('profiles_stress','.005','.1','.005')):
        p,eta = budget(D(ms))
        hist = ledger(data,D(qs),D(es))
        if scenario.startswith('profiles'):
            hist = with_endpoints(hist,data,charges,D(qs))
        for band,a,b in (('startup',-2,0),('initial_six',-2,3),*BANDS,('through_103',-2,100)):
            ids = range(a+3,b+4)
            table.append(dict(scenario=scenario,band=band,first_cycle=a+3,last_cycle=b+3,
                P_max=p,first_delta_charge=hist[a+3]['charge'],
                max_delta_discharge_lower=max(hist[n]['discharge'] for n in ids),
                min_charged_lower=min(hist[n]['charged'] for n in ids),
                max_charged_lower=max(hist[n]['charged'] for n in ids),
                charged_above_P=sum(hist[n]['charged']>p for n in ids),
                end_charged_lower=hist[b+3]['charged'],
                end_net_lower=hist[b+3]['net'],max_net_lower=max(hist[n]['net'] for n in ids)))
        for dv,spans in shapes.items():
            for band,a,b in BANDS:
                gaps = {k:hist[k+3]['prior']+spans[k][0]-p-eta for k in range(a,b+1)}
                # Extra allowance per direct charge or discharge endpoint in
                # the ledger only, holding startup and the crossing test fixed.
                bias = ''
                limiting = ''
                if scenario.startswith('profiles'):
                    bias,limiting = min((gap/(4*(k-4)),k) for k,gap in gaps.items() if k>4)
                joint.append(dict(scenario=scenario,mV=dv/10,band=band,count=len(gaps),
                    additional_endpoint_allowance=bias,limiting_k=limiting,
                    P_max=p,ratio_allowance=eta,min_shortfall=min(gaps.values()),
                    max_shortfall=max(gaps.values()),peak_k=max(gaps,key=gaps.get),
                    joint_rejections=sum(x>0 for x in gaps.values()),
                    shape_alone_rejections=sum(spans[k][0]>p+eta for k in gaps)))
    return table,windows,joint


def run(path,write=False):
    audits,records,_ = read(path)
    if [r['e_minus_f'] for r in audits]!=[5,3]:
        raise ValueError('unexpected alignment')
    with ZipFile(path) as z:
        columns = [series(z,20,*cols) for cols in ('AB','AC','DE','DF')]
    data = [tuple(D(str(col[n])) for col in columns) for n in range(1,104)]
    if any(data[k+2][2*j]!=D(str(records[j][k]['q'])) for j in (0,1) for k in WINDOW):
        raise ValueError('unmatched discharge')
    with localcontext() as ctx:
        ctx.prec = 40
        charges = profile_charges(path)
        outputs = (*summarize(data,scan(records),charges),*cross_check(data,charges))
        for name,rows in zip(('charge','shape','joint','crosscheck','redox'),outputs,strict=True):
            formatted = [{k:f'{v:.8f}' if isinstance(v,D) else v for k,v in row.items()} for row in rows]
            save('inventory_'+name,formatted,write)
    print('Verified 103 paired cycle balances and 97 profile pairs at 15 voltage levels.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
