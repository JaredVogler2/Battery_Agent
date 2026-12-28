"""Peak location diagnostics. These do not reconstruct raw absorption."""
from statistics import mean,median
from util import rows,read
from twin import P


def series():
    traces={}
    for r in read('peak_points.csv'):
        traces.setdefault(r['key'],[]).append((int(r['x_px']),float(r['y_px'])))
    return traces


def axis(k):
    # (x, energy) at two ticks
    if k.startswith('Y'):
        return (20.5,6520.),(441.5,6600.)
    if k.startswith('K'):
        return (147.4,6500.),(580.5,6600.)
    raise ValueError('key')


def energy(k,x):
    (a,l),(b,h)=axis(k)
    return l+(h-l)*(x-a)/(b-a)


def markers(data,tol):
    peak=min(v for _,v in data)
    top=[x for x,v in data if v<=peak+tol]
    return median(top),min(top),max(top)


def quadratic(data):
    """Least squares y = p0 + p1 u + p2 u^2, with u centered on average x."""
    x0=mean(x for x,_ in data)
    zs=[x-x0 for x,_ in data]
    z2=mean(t*t for t in zs)
    S11=sum(t*t for t in zs)
    S12=sum(t*(t*t-z2) for t in zs)
    S22=sum((t*t-z2)**2 for t in zs)
    S1y=sum(t*y for t,(_,y) in zip(zs,data))
    S2y=sum((t*t-z2)*y for t,(_,y) in zip(zs,data))
    den=S11*S22-S12*S12
    p2=(S11*S2y-S12*S1y)/den
    p1=(S22*S1y-S12*S2y)/den
    if p2<=0:
        raise ValueError('no apex')
    return x0-p1/(2*p2)


def locations():
    for key,data in series().items():
        for tol in (0.,.5,1.,2.):
            x,l,h=markers(data,tol)
            yield dict(key=key,top_tolerance_px=tol,n=len(data),x=x,top_first=l,top_last=h,
                       top_eV=energy(key,x),quadratic_eV=energy(key,quadratic(data)))


def comparison():
    traces=series()
    for metric in (0.,.5,1.,2.,'fit'):
        def x(k):
            return quadratic(traces[k]) if metric=='fit' else markers(traces[k],metric)[0]
        def en(k):
            return energy(k,x(k))
        yield dict(reading=metric,LRMO_eV=en('Y_LRMO'),W_eV=en('Y_W'),
                   Y_delta=en('Y_W')-en('Y_LRMO'),ref_delta=en('Y_MnIV')-en('Y_MnIII'),
                   K_delta=en('K_W')-en('K_LRMO'),K_pre_delta=en('K_W_pre')-en('K_LRMO_pre'))


def sensitivity():
    t=series()
    size=energy('Y_W',1)-energy('Y_W',0)
    _,l0,h0=markers(t['Y_MnIII'],.5)
    _,l1,h1=markers(t['Y_MnIV'],.5)
    central=next(comparison())['ref_delta']
    for scale,gap in [('top',central),('small',(l1-h0)*size),('large',(h1-l0)*size)]:
        for case,f in [('all_W_host',2*P['W']/P['Mn']),
                       ('half_W_host',P['W']/P['Mn']),
                       ('twin_mean',.015/P['Mn']),('DFT_Mn_only',2/15)]:
            shift=gap*f
            yield dict(slope=scale,case=case,MnIII_fraction=f,reference_step_eV=gap,
                       displacement_eV=-shift,displacement_px=-shift/size,
                       per_spectrum_error_to_reject_at_zero=shift/2,
                       error_to_separate_two_delta_bands=shift/4)


def mapping():
    vals=read('image_contrast.csv')
    for elem in ('Mn','W','O','Ni','Co'):
        for feature in ('contrast','fraction_gt40','fraction_gt70'):
            lookup={(int(r['x_shift']),int(r['y_shift']),r['area']):float(r[feature])
                    for r in vals if r['element']==elem}
            x=lookup[0,0,'core']
            z=lookup[0,0,'outside']
            diff=[v-lookup[i,j,'outside'] for (i,j,k),v in lookup.items() if k=='core']
            yield dict(elem=elem,metric=feature,core=x,outside=z,rim=lookup[0,0,'rim'],
                       core_diff_min=min(diff),core_diff_max=max(diff),
                       outside_share=z/x if x else None)


def outputs():
    return {'peaks.csv':rows(locations()),'comparison.csv':rows(comparison()),
            'sensitivity.csv':rows(sensitivity()),'contrast.csv':rows(mapping())}
