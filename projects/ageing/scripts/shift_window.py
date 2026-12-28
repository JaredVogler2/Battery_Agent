"""Sharp mean voltage bounds with a translated window and uncertain current gain."""
import numpy as np

WIDTHS = (.25,.50,.75)
OFFSETS = (0.,.010,.025,.050)


def extrema(q,w,x,H,gain=.01,voltage=.002):
    """True charge g*q. Skip 0 to H true Ah. Require full scenario coverage."""
    q,w = np.asarray(q,dtype=float),np.asarray(w,dtype=float)
    if (q.ndim!=1 or len(q)<2 or w.shape!=q.shape or not np.isfinite([q,w]).all()
            or q[0]!=0 or np.any(np.diff(q)<=0) or not np.isfinite([x,H,gain,voltage]).all()
            or x<=0 or H<0 or voltage<0 or not 0<=gain<1):
        raise ValueError('invalid work path or uncertainty')
    a,b,r = x/(1+gain),x/(1-gain),H/x
    if (x+H)/(1-gain)>q[-1]:
        return None
    low = (np.inf,0.,0.)
    high = (-np.inf,0.,0.)

    def include(p,u):
        nonlocal low,high
        if len(u):
            values = (np.interp(p+u,q,w)-np.interp(p,q,w))/u
            i,j = int(np.argmin(values)),int(np.argmax(values))
            low = min(low,(float(values[i]),float(p[i]),float(u[i])))
            high = max(high,(float(values[j]),float(p[j]),float(u[j])))

    # On the edges p=f*u, split at every start or end knot.
    for f in ((0.,r) if H else (0.,)):
        widths = [np.array([a,b])]
        for k in (f,f+1):
            if k>0:
                widths.append(q[(q>k*a)&(q<k*b)]/k)
        u = np.concatenate(widths)
        include(f*u,u)
    if H:
        # At fixed u, derivative in p equals (V_end-V_start)/u.
        slopes = np.diff(w)/np.diff(q)
        v0 = slopes[q[:-1]<=r*b]
        v1 = slopes[(q[1:]>=a)&(q[:-1]<=(1+r)*b)]
        if v1.max()>v0.min() and v0.max()>v1.min():
            # Nonmonotone case. Add the other edges and interior crossings.
            for u in (a,b):
                p = np.r_[q[(q>0)&(q<r*u)],q[(q>u)&(q<(r+1)*u)]-u]
                include(p,np.full_like(p,u))
            for p in q[(q>0)&(q<r*b)]:
                end = q[(q>=p+max(a,p/r))&(q<=p+b)]
                include(np.full_like(end,p),end-p)
    def witness(entry,e):
        value,p,u = entry
        g = x/u
        return value+e,g,p*g
    return witness(low,-voltage),witness(high,voltage)


def windows(curve):
    q,w = curve
    for x in WIDTHS:
        nominal = float(np.interp(x,q,w)/x) if q[-1]>=x else ''
        for offset in OFFSETS:
            z = extrema(q,w,x,offset)
            low,high = z or (('','',''),('','',''))
            yield dict(width_Ah=x,offset_mAh=int(1000*offset),nominal_V=nominal,
                       lo_V=low[0],hi_V=high[0],lo_gain=low[1],hi_gain=high[1],
                       lo_skip_Ah=low[2],hi_skip_Ah=high[2])
