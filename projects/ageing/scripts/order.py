"""A45. A sufficient joint certificate for Wh preceding Ah at fixed endpoints."""
from dataclasses import dataclass
import sys

from cycling_energy import artifact
from voltage import table
from voltage_windows import grouping

T = .8
PAD = 1e-7  # Ah, Wh or V. Expand inputs beyond rounding in the exported audit.


@dataclass(frozen=True)
class Box:
    qlo: float
    qhi: float
    wlo: float
    whi: float
    vlow: float
    vhigh_min: float
    vlow_max: float
    w_high_current_low_v: float


def bounds(r,a=.024,e=.002):
    q,w,h,z,v = (float(r[k]) for k in ('right_Ah','right_Wh','duration_s','right_Vh','last_V'))
    if a<0 or a>=-float(r['max_A']) or not 0<=e<v:
        raise ValueError('invalid meter box')
    dq = a*h/3600
    # Cover the effect of rounded and outward-padded charge coordinates
    # in the linear work bounds as well as rounding of the work itself.
    guard = (2+float(r['max_V'])+e)*PAD
    return Box(q-dq-PAD,q+dq+PAD,w-a*z-e*(q-dq)-guard,w+a*z+e*(q+dq)+guard,
               v-e-PAD,v+e-PAD,float(r['max_V'])-e+PAD,w+a*z-e*(q+dq)-guard)


def first(flags):
    return next((i for i in range(len(flags)-1) if flags[i] and flags[i+1]),None)


def conditional(base,series,j):
    """Upper bounds on W_i - T W_0 through j+1 if Q_j and Q_(j+1) are below T Q_0."""
    lo = max(base.qlo,series[j].qlo/T,series[j+1].qlo/T)
    hi = base.qhi
    if lo>hi+PAD:
        return None
    lo = min(lo,hi)

    def threshold(q):
        return T*(base.wlo+base.vlow*(q-base.qlo))

    def capped(x):
        pts = (lo,hi,min(hi,max(lo,x.qhi/T)))
        return max(x.whi-x.vhigh_min*max(0.,x.qhi-T*q)-threshold(q) for q in pts)

    # When high baseline charge is necessary, work down from maximum current
    # at minimum voltage. Both baseline work bounds increase with charge.
    stronger = max(threshold(lo),T*(base.w_high_current_low_v-base.vlow_max*(hi-lo)))
    return [s.whi-stronger for s in series[:j]]+[capped(series[j]),capped(series[j+1])]


def evaluate(base,series):
    earliest = first([x.qlo<=T*base.qhi+PAD for x in series])
    latest = first([x.whi<T*base.wlo-PAD for x in series])
    forced = first([x.qhi<T*base.qlo-PAD for x in series])
    for j in range(len(series)-1):
        upper = conditional(base,series,j)
        if upper is None:
            continue
        pair_margin = -max(upper[-2:])
        upper = upper[:-1]  # strict lead requires pair start before j
        lead = first([u< -PAD for u in upper])
        slack = max((min(-a,-b) for a,b in zip(upper,upper[1:])),default=None)
        yield dict(candidate=j,prior_pair=lead,best_Wh=slack,pair_Wh=pair_margin,earliest=earliest,
                   latest=latest,forced=forced)


def analysis():
    audit = {r['record']:bounds(r) for r in table('duque_audit')}
    for keys,cells in grouping(table('duque_comparisons')):
        if keys['endpoint']!='right':
            continue
        for name,rows in cells.items():
            base = audit[rows[0]['baseline']]
            series = [audit[r['record']] for r in rows]
            def label(i):
                return rows[i]['cycle'] if i is not None else ''
            results = list(evaluate(base,series))
            if not results:
                raise ValueError('no possible event')
            left,right,end = (results[0][k] for k in ('earliest','latest','forced'))
            both = end is not None and right is not None
            direct = both and left is not None and right<left
            joint = both and all(r['prior_pair'] is not None for r in results)
            no_later = both and all(r['pair_Wh']>PAD for r in results)
            for r in results:
                yield dict(cohort=keys['cohort'],cell=name,base_cycle=rows[0]['base_cycle'],
                           Ah_earliest_bound=label(left),Ah_latest_bound=label(end),
                           Wh_latest_bound=label(right),Ah_candidate=label(r['candidate']),
                           Wh_forced_by=label(r['prior_pair']),best_margin_Wh=r['best_Wh'],
                           pair_margin_Wh=r['pair_Wh'],no_later=no_later,both_forced=both,separate=direct,joint=joint)



def witness_cases():
    """Test explicit, piecewise constant, shared-current counterexamples."""
    audit = {r['record']:r for r in table('duque_audit')}
    for keys,cells in grouping(table('duque_comparisons')):
        if keys['endpoint']!='right':
            continue
        for name,rows in cells.items():
            base = audit[rows[0]['baseline']]
            raw = [audit[r['record']] for r in rows]
            b,s = bounds(base),[bounds(r) for r in raw]
            for result in evaluate(b,s):
                if result['prior_pair'] is not None:
                    continue
                j = result['candidate']
                q = max(b.qlo,s[j].qlo/T,s[j+1].qlo/T)+1e-5
                shift = round((q-float(base['right_Ah']))*3600/float(base['duration_s']),9)
                if abs(shift)>.024:
                    continue

                def adjusted(r,delta,v):
                    q = float(r['right_Ah'])+delta*float(r['duration_s'])/3600
                    w = float(r['right_Wh'])+delta*float(r['right_Vh'])+v*q
                    return q,w

                ref = adjusted(base,shift,-.002)
                changed = [adjusted(r,-.024 if i in (j,j+1) else .024,.002)
                           for i,r in enumerate(raw)]
                qgap,wgap = ([x[k]-T*ref[k] for x in changed] for k in (0,1))
                charge,energy = (first([v<0 for v in g]) for g in (qgap,wgap))
                if (charge!=j or energy is None or energy<j or
                        min(map(abs,qgap+wgap))<PAD):
                    continue
                yield dict(cohort=keys['cohort'],cell=name,base_cycle=rows[0]['base_cycle'],
                           base_delta_A=shift,minus_start=rows[j]['cycle'],minus_end=rows[j+1]['cycle'],
                           Ah_first_pair=rows[charge]['cycle'],Wh_first_pair=rows[energy]['cycle'],
                           min_abs_Ah=min(map(abs,qgap)),min_abs_Wh=min(map(abs,wgap)))
                break


def run(write=False):
    artifact('witness',list(witness_cases()),write,'duque')
    artifact('order',list(analysis()),write,'duque')


if __name__=='__main__':
    run('--write' in sys.argv)
