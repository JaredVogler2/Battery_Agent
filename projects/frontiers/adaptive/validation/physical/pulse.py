"""Exact first-meeting tests on a family of constant-current pulse schedules.

All schedules start at zero, charge amounts are Ah, current A and times hours.
Includes every pulse and interpolates the terminal partial pulse.
"""
from dataclasses import dataclass
from math import ceil
from fractions import Fraction as R
from itertools import permutations
import csv

from physical import HERE, SLOW, rows


@dataclass(frozen=True)
class Schedule:
    size: R
    pause: R
    pct: R

    def __post_init__(self):
        if self.size <= 0 or self.pause < 0 or self.pct < 0:
            raise ValueError('Invalid pulse schedule')

    def rests(self, q):
        if q < 0:
            raise ValueError('Negative charge')
        return max(0, ceil(q/self.size) - 1) if self.pause else 0

    def reach(self, q):
        return q/SLOW + self.pause*self.rests(q)

    def demand(self, t):
        if t < 0:
            raise ValueError('Negative time')
        n, u = divmod(t, self.size/SLOW+self.pause)
        return n*self.size + min(self.size, SLOW*u)


def load():
    return [Schedule(R(1), R(0), R(100))] + [
        Schedule(R(a['step_Ah']), R(a['pause_min'])/60, R(a['percent_of_continuous']))
        for a in rows('knap.csv')]


def bands(data, ref, error):
    if ref <= 0 or error < 0:
        raise ValueError('Bad reference capacity or error')
    # Uninterrupted control is fixed by choice of normalizer.
    return [(max(0, (d.pct-error)*ref/100), (d.pct+error)*ref/100)
            if d.pause else (ref, ref) for d in data]


def candidates(data, limits, j):
    """Check pulse boundaries as singletons, also the open intervals."""
    low, high = limits[j]
    cuts = {low, high} | {a for a, _ in limits if low <= a <= high}
    for size in {d.size for d in data}:
        cuts.update(n*size for n in range(ceil(low/size), high//size+1))
    cuts = sorted(cuts)
    for k, z in enumerate(cuts):
        yield z
        if k+1 < len(cuts):
            yield (z+cuts[k+1])/2


def witness(data, ref, error):
    """Exact decision for a nondecreasing common clock with no speed prior.

    Return (time, amount) cone anchors. For equal on-currents the same
    comparisons serve an elapsed clock and a cumulative-rest clock.
    """
    limits = bands(data, ref, error)
    anchors = []
    for j, d in enumerate(data):
        for z in candidates(data, limits, j):
            t = d.reach(z)
            if all(z >= a or s.reach(z) > t for s, (a, _) in zip(data, limits)):
                anchors.append((t, z))
                break
        else:
            return None
    return anchors


def first_charge(d, anchors):
    """Independent forward solver for the minimum of capped cones.

    Each term is flat to its anchor and then rises at the on-current.
    A term can stop a trial only if it is reached while still flat.
    """
    return min(z for t, z in anchors if d.reach(z) <= t)


def spread(data, ref):
    """Minimum uniform inventory range across pulse sizes at the same time.

    Allow a separate nondecreasing function for each size, fixed across
    pauses. Apply the continuous-discharge reference to every size.
    """
    sizes = sorted({u.size for u in data if u.pause})
    expanded = [u for u in data if u.pause] + [Schedule(b, R(0), R(100)) for b in sizes]
    stops = [(u, u.reach(q), q) for u in expanded for q in [ref*u.pct/100]]
    floor = R(0)
    strict = False
    for (i, ti, qi), (j, tj, qj) in permutations(stops, 2):
        deficit = i.demand(min(ti, tj)) - qj
        if i.size == j.size:
            if deficit > 0 or (deficit == 0 and tj < ti):
                raise ValueError('One pulse size alone rules out the time model')
        elif deficit >= floor:
            strict = (strict and deficit == floor) or tj < ti
            floor = deficit
    return floor, strict, stops


def size_anchors(size, floor, stops):
    return [(t, q + (floor if j.size != size else 0)) for j, t, q in stops]


def opposing(data, ref):
    for a, b in permutations(data, 2):
        if a.pct >= b.pct:
            continue
        q = ref*a.pct/100
        lead = a.reach(q)-b.reach(q)
        if lead >= 0:
            yield dict(A_step_Ah=a.size, A_pause_min=a.pause*60, B_step_Ah=b.size,
                       B_pause_min=b.pause*60, A_pct=a.pct, B_pct=b.pct,
                       gap_pp=b.pct-a.pct, B_lead_to_A_min=lead*60,
                       B_stop_before_A_min=60*(a.reach(q)-b.reach(ref*b.pct/100)))


def stress(data, error, drift, step, clock, current):
    """Conservative bounds for the two salient pulse protocols.

    Allow independent fractional deviations from a common unknown reference
    2.00 to 2.10 Ah, and independent errors per step, pause and on-current.
    """
    a = next(d for d in data if d.size == R('0.2') and d.pause == 1)
    b = next(d for d in data if d.size == R('0.05') and d.pause == R(1, 6))
    # Charge gap is simultaneous, so use the same unknown nominal denominator
    # before introducing opposing independent reference errors.
    gap = (b.pct-error)*(1-drift) - (a.pct+error)*(1+drift)
    qmin = R(2)*(a.pct-error)*(1-drift)/100
    qmax = R('2.1')*(a.pct+error)*(1+drift)/100
    min_rests = max(0, ceil(qmin/(a.size*(1+step)))-1)
    max_rests = max(0, ceil(qmax/(b.size*(1-step)))-1)
    ontime = qmax/SLOW*(1/(1-current) - 1/(1+current))
    lead = min_rests*(60-clock) - max_rests*(10+clock) - 60*ontime
    return dict(marker_pp=error, baseline_each_pct=100*drift, pulse_each_pct=100*step,
                pause_each_min=clock, on_current_each_pct=100*current,
                gap_floor_pp=gap, minimum_A_pauses=min_rests,
                maximum_B_pauses_to_A=max_rests, B_lead_floor_min=lead,
                pair_rules_out_common_clock=gap > 0 and lead >= 0)


def reference_cells(data, error, low, high):
    """Exact partition by coincidences of charge bounds with pulse edges."""
    cuts = {low, high}
    for size in {d.size for d in data if d.pause}:
        for pair in bands(data, R(1), error):
            for x in pair:
                if x:
                    cuts.update(n*size/x for n in range(ceil(low*x/size), high*x//size+1))
    cuts = sorted(cuts)
    for n, r in enumerate(cuts):
        yield r, r, r
        if n + 1 < len(cuts):
            yield r, cuts[n+1], (r+cuts[n+1])/2


def tables():
    data = load()
    ref = R('2.05')
    cases, bounds, ranges = [], [], []
    for baseline in (R('2.00'), ref, R('2.10')):
        floor, strict, stops = spread(data, baseline)
        if strict:
            raise ValueError('Bound is an infimum only')
        for d, t, q in stops:
            anchors = size_anchors(d.size, floor, stops)
            readout = first_charge(d, anchors)
            assert q == readout
            ranges.append(dict(reference_Ah=baseline, step_Ah=d.size, pause_min=d.pause*60,
                               anchor_min=t*60, anchor_Ah=q, range_Ah=floor,
                               range_pp=100*floor/baseline, replay_Ah=readout))
        a, b = (next(d for d in data if d.size == size and d.pause*60 == m)
                for size, m in ((R('.2'), 60), (R('.05'), 10)))
        e = (b.pct-a.pct)/2
        anchors = witness(data, baseline, e)
        if anchors is None or witness(data, baseline, e-R('.00001')) is not None:
            raise ValueError('No sharp witness at pair bound')
        for d, (t, z), (l, u) in zip(data, anchors, bands(data, baseline, e), strict=True):
            actual = first_charge(d, anchors)
            assert l <= actual <= u
            measured = d.pct*baseline/100
            cases.append(dict(reference_Ah=baseline, step_Ah=d.size if d.pause else '',
                              pause_min=d.pause*60, marker_pct=d.pct,
                              nominal_Ah=measured, nominal_rests=d.rests(measured),
                              nominal_stop_min=d.reach(measured)*60, error_pp=e,
                              witness_anchor_min=t*60, witness_anchor_Ah=z,
                              first_stop_Ah=actual, first_stop_min=d.reach(actual)*60,
                              correction_pp=(actual-measured)*100/baseline))
    for error in (0, 1):
        for drift in ('0', '.005', '.01', '.015'):
            for inc, clock in ((R(0), R(0)), (R('.01'), R(1))):
                bounds.append(stress(data, R(error), R(drift), inc, clock, inc))
    cells = []
    for a, b, mid in reference_cells(data, e, R(2), R('2.10')):
        # Open intervals and their endpoints have separately constant
        # results, as comparisons cancel the common active-discharge time.
        anchors = witness(data, mid, e)
        if anchors is None:
            raise ValueError('Common-clock compatibility failed at a reference')
        assert all(l <= first_charge(d, anchors) <= u
                   for d, (l, u) in zip(data, bands(data, mid, e)))
        cells.append(dict(region='point' if a == b else 'open', low_Ah=str(a), high_Ah=str(b),
                          tested_Ah=str(mid), error_pp=e, fits=True))
    return dict(reference_cells=cells, pulses=cases, pulse_ranges=ranges, pulse_pairs=list(opposing(data, ref)), pulse_stress=bounds)


def generate(outdir):
    for name, records in tables().items():
        with (outdir / (name + '.csv')).open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator='\n')
            w.writeheader()
            for row in records:
                w.writerow({k: f'{float(v):.7f}' if isinstance(v, R) else v for k, v in row.items()})


if __name__ == '__main__':
    generate(HERE)
