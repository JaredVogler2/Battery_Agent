"""Optional Yang workbook and published-figure audits, independent of source labels."""
from balance import integrate


def pouch(sheet):
    rows = list(sheet.values)
    table = [(int(r[24]),float(r[25]),float(r[26])) for r in rows[2:20]]
    assert all(abs(s*.01155-q) < .000006 for n,s,q in table)
    summary = []
    branches = []
    for col, cycle in zip((28,30,32,34),(1,5,10,18)):
        pairs = [(i+1,r[col],r[col+1]) for i,r in enumerate(rows)
                 if i>=3 and r[col] is not None]
        split = [i for i,(_,q,v) in enumerate(pairs) if q==0]
        assert len(split)==2 and split[0]==0
        for label, group in [('discharge',pairs[:split[1]]),('charge',pairs[split[1]:])]:
            ix,q,v = zip(*group)
            assert ix[-1]-ix[0]+1 == len(q)
            row = dict(label=cycle,direction=label,start=ix[0],end=ix[-1])
            if label=='discharge':
                branches.append((q,v))
                row.update(table_cycle=next(n for n,s,_ in table if s==q[-1]),
                           table_q=table[cycle-1][1])
            bad = [i for i in range(1,len(q)) if q[i]<q[i-1]]
            if bad:
                assert bad==[1301] and cycle==18 and label=='charge'
                i=bad[0]
                row.update(reset_row=ix[i],q_before=q[i-1],q_after=q[i])
            else:
                row.update(integrate(q,v))
            summary.append(row)
    return summary,branches,dict(cycle3=table[2][1],cycle10=table[9][1],
        match_881_9=next(n for n,s,_ in table if s==881.9))


def three(sheet):
    import numpy as np
    q,sc,sd,mc,md = np.array([r[:5] for r in sheet.iter_rows(min_row=4,values_only=True)]).T
    assert np.all(np.diff(q)>0)
    vd = sd-md
    out = []
    for tag,mask in [('all', np.ones(len(q),dtype=bool)), ('positive', vd>=0),
                     ('window', (vd>=.4)&(vd<=2.))]:
        active = np.flatnonzero(mask)
        assert active[-1]-active[0]+1==len(active)
        for name,v in [('S_discharge',sd),('Mg_stripping',md),('terminal_out',vd),
                       ('S_charge',sc),('Mg_deposition',mc),('terminal_in',sc-mc)]:
            out.append(dict(scope=tag, signal=name, first=float(q[mask][0]),
                            last=float(q[mask][-1]), **integrate(q[mask],v[mask])))
    return out,dict(negative=int((vd<0).sum()),last_negative=float(q[vd<0][-1]),
                    above2=int((sc-mc>2).sum()),rows=len(q))


def artwork(pdf, branches, scale):
    """Digitize lower branches by color. Use only the curve centers for comparison."""
    import fitz
    import numpy as np
    doc = fitz.open(pdf)
    p = doc[7]
    pix = p.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=fitz.Rect(334,408,512,541))
    image = np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3)
    out = []
    paths = p.get_drawings()
    for label,rgb,index in zip((1,5,10,18),
            ((31,63,15),(0,127,0),(150,190,82),(191,232,168)), (506,512,515,539)):
        # The first two paths are strokes. The others are filled shapes with round ends.
        seg = paths[index]
        endpoint = (seg['items'][-1][-1] if label<10 else seg['items'][0][1])
        assert abs(endpoint.y-537)<.5
        def capacity(x):
            return (x-334.122)*1200/(511.308-334.122)
        limit = capacity(endpoint.x)
        y,x = np.nonzero(np.all(np.abs(image-np.array(rgb))<=6,axis=2))
        v = .5+(530.506-(pix.y+y+.5)/scale)*1.5/(530.506-436.442)
        q = capacity((pix.x+x+.5)/scale)
        mask = (v>.38)&(v<1.82)&(q>=5)&(q<limit)
        keep = []
        # The two directions cross near the origin. Use the upper trace until
        # the nominal crossover, then the lower. Audit the early segment separately.
        crossover = 22 if label==1 else 55
        for i in np.unique(x[mask]):
            z = (x==i)&mask
            h = q[z][0]
            values = v[z]
            sign = 1 if h<crossover else -1
            selected = sign*values
            keep.append((h, float(np.median(values[selected>max(selected)-.03]))))
        u,w = np.array(keep).T
        assert len(u)>200
        full = np.r_[0.,u,limit]
        volts = np.r_[w[0],w,.4]
        middle = np.arange(100.,min(limit,640.),1.)
        compared = np.interp(middle,u,w)
        diffs = [float(np.mean(abs(compared-np.interp(middle,a,b)))) for a,b in branches]
        e = float(np.trapezoid(volts,full))
        part = float(np.trapezoid(np.r_[np.interp(100.,full,volts),volts[full>100]],
                                  np.r_[100.,full[full>100]]))
        out.append(dict(cycle=label,scale=scale,endpoint=limit,points=len(u),
                        max_gap=float(np.max(np.diff(full))),energy=e,mean=e/limit,
                        after100=part,mae_by_column=diffs))
    return out
