"""Worst-case exposure separation with multiple programmed rates."""
from math import sqrt
from statistics import median

from comparison import dynamic, read, grouped, run, table, truth, CONTRASTS
from rate_source import AMPS


def fit_budget(corrected):
    """Smallest fractional variation around an unknown positive common capacity."""
    a, b = min(corrected), max(corrected)
    if a <= 0:
        raise ValueError('requires positive effective depletion')
    return (b-a)/(b+a)


def separation(rates, low, high):
    """Capacity tolerance at which two backgrounds first have a common observation."""
    a, b = min(rates), max(rates)
    if not 0 <= low < high or a <= 0:
        raise ValueError('invalid hypothesis')
    span = sqrt(((a+high)/(a+low))/((b+high)/(b+low)))
    return (span-1)/(span+1)


def common_record(rates, low, high):
    """An indistinguishable observation at contact, with one capacity per hypothesis."""
    factors = [(k+high)/(k+low) for k in rates]
    rho = separation(rates, low, high)
    ratio = sqrt(max(factors)*min(factors))
    evidence = [(1-rho)*max(1/(k+low), ratio/(k+high)) for k in rates]
    return rho, ratio, evidence


def trial(series, cell, episode, d, j, adds, actual, other):
    # Conditioning on observed terminal rates does not impose waveform dynamics.
    k = [q/x+y for q, x, y in zip(d, j, adds)]
    def fit(g):
        return fit_budget([(s+g)*x for s, x in zip(k, j)])
    t, a = fit(actual), fit(other)
    lo, hi = sorted((actual, other))
    rho = separation(k, lo, hi)
    return dict(series=series, cell=cell, episode=episode, actual=actual, other=other,
                minimum=min(k), maximum=max(k), contact=rho,
                actual_cost=t, alternative_cost=a, margin=a-t,
                robust=int(t < rho), favors_truth=int(t < a))


def sweeps():
    for key, rows in grouped(read('intervention/rates.csv'), ('cell', 'pos', 'cycle')):
        if len(rows) != 6:
            continue
        assert tuple(float(r['A']) for r in rows) == AMPS
        for positions in ('12', '16', '123', '456', '123456'):
            def values(k):
                return [float(rows[int(n)-1][k]) for n in positions]
            yield trial('rates_'+positions, key['cell'], key['pos']+'.'+key['cycle'],
                        values('D'), values('J'), [0.]*len(positions), 0., 10.)


def shunts():
    records = dynamic()['3']
    # 600, 300 and 200 ohms are 5/3, 10/3 and 5 mS.
    for label, plans in [('step_50', CONTRASTS[50]), ('step_10', CONTRASTS[10]),
                         ('step_three', ((9, 10, 16), (10, 16, 18))),
                         ('step_outer', ((9, 16), (10, 18)))]:
        low, high = [truth(z[0]) for z in plans]
        for cell in sorted({c for c, _ in records}):
            for p, seq in enumerate(plans):
                x = [records[cell, n] for n in seq]
                g = truth(seq[0])
                yield trial(label, cell, p, [r.D for r in x], [r.J for r in x],
                            [truth(n)-g for n in seq], g, low if g else high)


def report():
    data = [*sweeps(), *shunts()]
    summary = []
    for key, rows in grouped(data, ('series',)):
        minimum = max(r['actual_cost'] for r in rows)
        summary.append(dict(**key, n=len(rows), median_contact=median(r['contact'] for r in rows),
                            median_required=median(r['actual_cost'] for r in rows),
                            universal=minimum, robust=sum(r['robust'] for r in rows),
                            smaller=sum(r['favors_truth'] for r in rows),
                            exclude=sum(r['alternative_cost'] > minimum for r in rows)))
    return dict(span=table(data), span_scores=table(summary))


if __name__ == '__main__':
    run(report())
