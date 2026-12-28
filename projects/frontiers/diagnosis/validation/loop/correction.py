"""Test paired first-order endpoint corrections and empirical compatibility."""
from argparse import ArgumentParser
from collections import defaultdict
from csv import DictReader
from math import log
from statistics import median
from compare import PARENT, read, profiles, label, summary, measure, write_or_check

CASES=((46,22),(53,24))


def endpoints(rows):
    jumps=defaultdict(list)
    with (PARENT/'contrast/landmarks.csv').open() as f:
        for r in DictReader(f):
            if 3.50<=float(r['level'])<=4.00:
                jumps[int(r['cell']),int(r['cycle'])].append(float(r['jump']))
    for cell,n,a,b in profiles(rows):
        if 'DST' not in b['group']:
            continue
        ma=640 if '523' in b['group'] else 720
        jump=jumps[cell,int(a['cycle'])]
        if len(jump)!=11:
            raise ValueError('missing pulse')
        r=median(jump)/(ma*.0065625)
        src=3.9*(a['c3850q']-a['c3950q'])/100
        dst=3.5*(a['p3450q']-a['p3550q'])/100
        high=4*(a['p3950q']-a['p4050q'])/100
        tau=(a['ci900h']-a['ci600h'])/log(1.5)
        c,j=measure(a,b,'c3900')
        d,k=measure(a,b,None,'p3500')
        u,l=measure(a,b,None,'p4000')
        # All coefficients of g are in V h. Correct for nominal gain at the
        # end of charge, and opposite-signed displacements at the two ends.
        terms={'rise':(c,j,4.2*tau,-r*src),
               'fall':(d,k,-4.2*tau,r*dst),
               'loop':(c+d,j+k,0.,r*(dst-src)),
               'part':(d-u,k-l,0.,r*(dst-high))}
        for name,(val,den,mid,edge) in terms.items():
            for method,used in [('plain',den),('taper',den+mid),('both',den+mid+edge)]:
                g=label(n)
                yield dict(cell=cell,cycle=n,protocol=b['group'],g=g,section=name,
                           model=method,R=r,nominal_correction=mid*g,
                           slope_correction=edge*g,difference=val,gain=used,
                           error=val-g*used,estimate=val/used if used>0 else None)


def scores(data):
    groups=defaultdict(list)
    for r in data:
        groups[r['protocol'],r['section'],r['model']].append((r['cell'],r['cycle'],r))
    for (group,section,model),part in groups.items():
        yield dict(protocol=group,section=section,model=model,**summary(part,'estimate'))


def peers(data):
    """How many other absolute errors match or exceed this one? No p-values."""
    for cell,n in CASES:
        for r in data:
            if r['cell']!=cell or r['cycle']!=n:
                continue
            candidates=[p for p in data if p['cell']!=cell and p['section']==r['section']
                        and p['model']==r['model'] and p['g']>=10]
            for grouping in ('dose','all','chem','both'):
                peers=[p for p in candidates
                       if (p['cycle']==n or grouping not in ('dose','both'))
                       and (p['protocol']==r['protocol'] or grouping not in ('chem','both'))]
                magnitudes=[abs(p['error']) for p in peers]
                yield dict(cell=cell,cycle=n,section=r['section'],model=r['model'],
                           error=r['error'],group=grouping,n=len(peers),
                           cells=len({p['cell'] for p in peers}),
                           median_abs=median(magnitudes),max_abs=max(magnitudes),
                           as_large=sum(x>=abs(r['error']) for x in magnitudes))


def verify(write=False):
    out=list(endpoints(read()))
    write_or_check('shifts.csv',out,write)
    write_or_check('corrections.csv',scores(out),write)
    write_or_check('checks.csv',peers(out),write)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
