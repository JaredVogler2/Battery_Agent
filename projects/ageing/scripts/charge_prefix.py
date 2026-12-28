"""Sharp work bounds at fixed delivered Ah under independent sample errors."""
import numpy as np


def envelope(h,current,v,x,a=.024,e=.002):
    """Return minimum and maximum mean V with their 1-based stop intervals.

    h is in hours, discharge current is positive. Hold each right endpoint
    voltage and current constant over its sample interval. Never extrapolate.
    """
    h,current,v = (np.asarray(r,dtype=float) for r in (h,current,v))
    if (h.ndim!=1 or not len(h) or not h.shape==current.shape==v.shape or
            not np.isfinite((h,current,v)).all() or not np.isfinite([x,a,e]).all() or
            min(h)<=0 or min(current)<=a or a<0 or e<0 or x<=0):
        raise ValueError('invalid discharge or uncertainty')
    low,high = h*(current-a),h*(current+a)
    qlo,qhi = np.cumsum(low),np.cumsum(high)
    if qlo[-1]<x:
        return None
    first = int(np.searchsorted(qhi,x))
    last = min(len(h)-1,int(np.searchsorted(qlo,x,side='right')))
    # Each stop k supplies all earlier intervals and part of k.
    # Start those earlier intervals at minimum current. To minimize work
    # allocate remaining charge in increasing voltage order, and reverse
    # the order for the maximum. A fractional last interval has zero floor.
    floor_w = np.r_[0.,np.cumsum(low*v)]
    floor_q = np.r_[0.,qlo]
    order = np.argsort(v[:last+1],kind='stable')
    extra = high-low
    least,greatest = (float('inf'),0),(-float('inf'),0)
    for k in range(first,last+1):
        rem = max(0.,x-floor_q[k])
        indices = order[order<=k]
        caps = extra[indices]
        caps[indices==k] = high[k]
        volts = v[indices]
        def work(c,z):
            cumulative = np.cumsum(c)
            j = min(int(np.searchsorted(cumulative,rem)),len(c)-1)
            tail = rem-(float(cumulative[j-1]) if j else 0.)
            if not -1e-10<=tail<=c[j]+1e-10:
                raise ArithmeticError('infeasible prefix')
            return float(floor_w[k]+np.sum(c[:j]*z[:j])+tail*z[j])
        least = min(least,(work(caps,volts)/x-e,k+1))
        greatest = max(greatest,(work(caps[::-1],volts[::-1])/x+e,k+1))
    return least,greatest,last-first+1


def prefixes(d):
    h,j,v,temp = d
    q,w = np.cumsum(h*j),np.cumsum(h*j*v)
    for x in (.75,1.,1.5):
        limits = envelope(h,j,v,x)
        m,u = '',''
        if q[-1]>=x:
            m = float(np.interp(x,np.r_[0.,q],np.r_[0.,w]))/x
            z = temp[np.searchsorted(q,x)]
            u = float(z) if np.isfinite(z) else ''
        row = dict(x_Ah=x,mean_V=m,at_C=u,lo_V='',hi_V='',lo_stop='',hi_stop='',stops='',
                   mean_C='',lo_C='',hi_C='')
        if limits and np.isfinite(temp).all() and temp.min()>=5 and temp.max()<=50:
            (tlo,_),(thi,_),_ = envelope(h,j,temp,x,e=0.)
            t = float(np.interp(x,np.r_[0.,q],np.r_[0.,np.cumsum(h*j*temp)]))/x
            if not tlo<=t+1e-9 or not t-1e-9<=thi:
                raise ValueError('temperature outside bounds')
            row.update(mean_C=t,lo_C=tlo,hi_C=thi)
        if limits:
            (a,k),(b,l),n = limits
            if not a<=m<=b:
                raise ValueError('mean outside bounds')
            row.update(lo_V=a,hi_V=b,lo_stop=k,hi_stop=l,stops=n)
        yield row
