"""Exact separation tests conditional on stated error models."""
from statistics import median

from comparison import read, run, table, paired, dynamic, grouped


def ratio_tolerance(k, low, high, d, branch_error=0.):
    """Strict tolerance for independent multiplicative ratio distortion.

    Negative or zero means contact or overlap before ratio error.
    """
    if not (k > 0 and 0 <= low < high and d > 0 and 0 <= branch_error < 1):
        raise ValueError('invalid pair')
    a = 1 + d*(1-branch_error)/(k+low)
    b = 1 + d*(1+branch_error)/(k+high)
    return (a-b)/(a+b)


def contact(gap, epsilon, k):
    """Smallest increment boundary for testing 0 vs gap, exact increment."""
    if not (0 <= epsilon < 1 and gap > 0 and k > 0):
        raise ValueError('invalid tolerance')
    divisor = gap-epsilon*(2*k+gap)
    return 2*epsilon*k*(k+gap)/divisor if divisor > 0 else float('inf')


def allowed(a, b, d, g, mismatch, increment_error=0.):
    """Effective-charge model. Existence under independent closed error intervals."""
    return abs(b.D-a.D+d*b.J-g*(a.J-b.J)) <= mismatch+increment_error*b.J


def audit():
    records = dynamic()['3']
    k = 720/3.7
    for label, rows in grouped(list(paired(records, '3')), ('d',)):
        d = label['d']
        low, high = sorted({r['truth'] for r in rows})
        universal = max(abs(r['mismatch']) for r in rows)
        for r in rows:
            c = r['cell']
            a, b = records[c, r['first']], records[c, r['second']]
            g = r['truth']
            other = low if g == high else high
            trained = max(abs(v['mismatch']) for v in rows if v['cell'] != c)
            fits = allowed(a, b, d, g, trained)
            alt = allowed(a, b, d, other, trained)
            ratio = (a.H/b.H)/(1+d/(k+g))-1
            yield dict(cell=c, d=d, truth=g, other=other,
                       universal=universal, fit_other=int(allowed(a, b, d, other, universal)),
                       trained=trained, retained=int(fits), other_retained=int(alt),
                       ratio_error=ratio, limit=ratio_tolerance(k, low, high, d),
                       limit_05=ratio_tolerance(k, low, high, d, .05),
                       ceiling=(high-low)/(2*k+low+high))


def report():
    detail = list(audit())
    groups = []
    for key, rows in grouped(detail, ('d',)):
        p = rows[0]
        groups.append(dict(**key, n=len(rows), absolute_budget=p['universal'],
                           opposite=sum(r['fit_other'] for r in rows),
                           correct_only=sum(r['retained']*(1-r['other_retained']) for r in rows),
                           wrong_only=sum((1-r['retained'])*r['other_retained'] for r in rows),
                           both=sum(r['retained']*r['other_retained'] for r in rows),
                           neither=sum((1-r['retained'])*(1-r['other_retained']) for r in rows),
                           median_abs_ratio=median(abs(r['ratio_error']) for r in rows),
                           worst_abs_ratio=max(abs(r['ratio_error']) for r in rows),
                           above_limit=sum(abs(r['ratio_error']) >= p['limit'] for r in rows),
                           limit=p['limit'], limit_05=p['limit_05'], ceiling=p['ceiling']))
    return dict(budgets=table(detail), budget_scores=table(groups))


if __name__ == '__main__':
    run(report())
