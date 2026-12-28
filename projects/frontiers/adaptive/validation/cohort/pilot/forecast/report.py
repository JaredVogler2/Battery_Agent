"""Compute the finite history benchmarks and exact boundary certificates."""
import argparse
from fractions import Fraction as F

from archive import curves, save, M, T, jitter
from prefix import MODES, pairs, compatible, noise_required, horizon

NOISE = ((0,0),(0,50),(5,0),(10,0),(10,40),(15,0),(20,0),(20,5),(20,10),
         (20,30),(24,0),(25,0),(30,0),(40,0),(50,0),(100,0))
WARNINGS = (5460,3600,1800,1200,600)
TARGET = 60*T


def seconds(t):
    return '' if t is None else f'{t/T:.8f}'


def limit(pairs_, warning, b, goal):
    """Infimum independent noise that defeats the target, at fixed b."""
    return min(((noise_required(*p.extrema(warning),b),p)
                for p in pairs_ if p.error>goal),key=lambda q:q[0])


def compute(data):
    radii = [['clock','warning_s','independent_mV','fixed_mV','overlapping_pairs',
              'minimax_error_s','i','j','min_i_minus_j_mV','max_i_minus_j_mV']]
    frontier = [['clock','independent_mV','fixed_mV','supremum_warning_s',
                 'exact_s','attained','binding_i','binding_j','earliest_cutoff_s',
                 'separation_s','exact_separation_s']]
    critical = [['clock','warning_s','fixed_mV','first_failing_noise_mV','exact_mV',
                 'i','j','half_spread_s','min_i_minus_j_mV','max_i_minus_j_mV']]
    cert = [['clock','i','j','deadline_s','half_spread_s','min_i_minus_j_mV_exact',
             'max_i_minus_j_mV_exact','pointwise_required_mV_exact']]
    for mode in MODES:
        ps = list(pairs(data,mode))
        for warning in WARNINGS:
            ranges = [(p,*p.extrema(warning*T)) for p in ps]
            if warning == 5460:
                for p,l,h in ranges:
                    cert.append([mode,*p.ids,seconds(p.early-warning*T),seconds(p.error),
                                 F(l,M),F(h,M),noise_required(l,h,0)/M])
            for e,b in NOISE:
                overlap = [(p,l,h) for p,l,h in ranges if compatible(l,h,e,b)]
                r = [mode,warning,e/M,b/M,len(overlap)]
                if not overlap:
                    r.extend([seconds(0),'','','',''])
                else:
                    p,l,h = max(overlap,key=lambda row:row[0].error)
                    r.extend([seconds(p.error),*p.ids,f'{l/M:.8f}',f'{h/M:.8f}'])
                radii.append(r)
            for b in (0,1,3,4,5,10,20,30,50):
                err,p = limit(ps,warning*T,b,TARGET)
                l,h = p.extrema(warning*T)
                critical.append([mode,warning,b/M,f'{float(err/M):.8f}',err/M,*p.ids,
                                 seconds(p.error),f'{l/M:.8f}',f'{h/M:.8f}'])
        for e,b in NOISE:
            cap,closed,p = horizon(ps,e,b,TARGET)
            r = [mode,e/M,b/M,seconds(cap),cap/T if cap is not None else '',int(closed)]
            if p is None:
                r.extend(['']*5)
            else:
                edge = p.split(e,b)
                r.extend([*p.ids,seconds(p.early)])
                r.extend([seconds(edge.time),edge.time/T] if edge else ['',''])
            frontier.append(r)
    return {'radii':radii,'boundary':frontier,'critical':critical,'pairs':cert}


def run(write=False):
    data=curves()
    save('jitter',jitter(data),write)
    for name,rows in compute(data).items():
        save(name,rows,write)
        print(name,len(rows)-1)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
