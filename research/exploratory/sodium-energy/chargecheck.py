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


