"""Proposed paired pilot. All data inputs in mS/cm. No archived rows are pilot data."""
import argparse
import csv
from fractions import Fraction
from math import comb, fsum, isfinite
from statistics import median

from study import CUT, require, verify

BLOCKS = 36
ARMS = ('A', 'B', 'C')


def one_sided(wins, losses):
    """Conditional tail among discordant matched blocks under exchangeability."""
    if min(wins, losses) < 0:
        raise ValueError("Negative pair count")
    d = wins+losses
    return Fraction(sum(comb(d, i) for i in range(wins, d+1)), 2**d)


def cold_rule(n, wins, losses):
    return 5*(wins-losses) >= n and one_sided(wins, losses) <= Fraction(1, 40)


def upper95(low, n):
    """One-sided Clopper-Pearson upper bound for a common independent event risk."""
    if n <= 0 or not 0 <= low <= n:
        raise ValueError('Invalid event count')
    if low == n:
        return 1.0
    if low == 0:
        return 1 - .05**(1/n)
    left, right = 0.0, 1.0
    for _ in range(60):
        p = (left + right) / 2
        cdf = fsum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(low+1))
        if cdf > .05:
            left = p
        else:
            right = p
    return right


def planning(n, p, q):
    """Exact enumeration of the discordance model for *one* cold comparison."""
    if not (n > 0 and min(p, q) >= 0 and p+q <= 1):
        raise ValueError('Invalid model')
    return sum(comb(n, d)*comb(d, w)*p**w*q**(d-w)*(1-p-q)**(n-d)
               for d in range(n+1) for w in range(d+1) if cold_rule(n, w, d-w))


def joint_plan(n, p, q, coincident):
    """Enumerate two shared-B designs. Double ties always have all arms high."""
    copies = 1 if coincident else 2
    if not (n > 0 and min(p, q) >= 0 and copies*(p+q) <= 1):
        raise ValueError('Invalid joint model')
    accepted = [(w, d-w) for d in range(n+1) for w in range(d+1)
                if cold_rule(n, w, d-w)]
    # Coincident outcomes use the A counts for both tests. Disjoint outcomes
    # have separate A-only and C-only categories, each with probabilities p, q.
    both, both_zero = [], []
    for aw, al in accepted:
        for cw, cl in ([(0, 0)] if coincident else accepted):
            ties = n - aw - al - cw - cl
            if ties < 0:
                continue
            ways = (comb(n, aw) * comb(n-aw, al) * comb(n-aw-al, cw)
                    * comb(n-aw-al-cw, cl))
            mass = ways * p**(aw+cw) * q**(al+cl) * (1-copies*(p+q))**ties
            both.append(mass)
            if al+cl == 0:
                both_zero.append(mass)
    return dict(blocks=n, dependence='coincident' if coincident else 'disjoint',
                p_improvement=p, p_harm=q, p_low_B=copies*q,
                chance_both_cold=fsum(both), chance_zero_B=(1-copies*q)**n,
                chance_both_cold_zero_B=fsum(both_zero))


def results():
    plans = [dict(blocks=n, p_improvement=p, p_harm=q, chance_cold_criterion=planning(n, p, q))
             for n in (12, 24, BLOCKS, 48, 60)
             for p, q in ((.5, .05), (.35, .05), (.30, .10), (.25, .05), (.25, .25), (.50, .50))]
    empty = [dict(block=b, arm=a, preparation_id='', qc_ok='', k_minus20_24h='', k20='', k60='')
             for b in range(1, BLOCKS+1) for a in ARMS]
    joint = [joint_plan(BLOCKS, p, q, same) for p, q in
             ((.35, .05), (.30, .10), (.35, .005)) for same in (True, False)]
    return dict(planning=plans, joint=joint, pilot_template=empty)


def score(rows):
    """Return two comparative screens and a separate absolute screen for B."""
    observations, seen = {}, set()
    for r in rows:
        block, arm, prep = int(r['block']), r['arm'].strip(), r['preparation_id'].strip()
        require(1 <= block <= BLOCKS and arm in ARMS and (block, arm) not in observations,
                'Unexpected, missing or duplicate block/arm')
        require(prep and prep not in seen and r['qc_ok'].strip() == '1',
                'Unqualified data or repeated preparation. Review before inference.')
        seen.add(prep)
        raw = [str(r[col]).strip() for col in ('k_minus20_24h', 'k20', 'k60')]
        require(all(isfinite(float(v)) and float(v) > 0 for v in raw),
                'Review censored or invalid measurements')
        # Preserve exact decimal thresholds, e.g. 6.004 / 6.32 = 0.95.
        observations[block, arm] = tuple(Fraction(v) for v in raw)
    require(len(observations) == len(ARMS)*BLOCKS, 'Incomplete pilot')
    counts = {a: sum(observations[b, a][0] < CUT for b in range(1, BLOCKS+1))
              for a in ARMS}
    comparisons = {'B': dict(low=counts['B'], risk=counts['B']/BLOCKS,
                             upper95=upper95(counts['B'], BLOCKS),
                             qualifies=counts['B'] == 0)}
    for ref in ('A', 'C'):
        pairs = [(observations[b, ref], observations[b, 'B']) for b in range(1, BLOCKS+1)]
        wins = sum(r[0] < CUT <= v[0] for r, v in pairs)
        losses = sum(v[0] < CUT <= r[0] for r, v in pairs)
        warm = [median(v[k]/r[k] for r, v in pairs) for k in (1, 2)]
        comparisons[ref] = dict(low=counts[ref], risk=counts[ref]/BLOCKS,
                                improve=wins, worsen=losses, ties=BLOCKS-wins-losses,
                                cold_reduction=(wins-losses)/BLOCKS,
                                one_sided_p=float(one_sided(wins, losses)),
                                median_ratio20=float(warm[0]), median_ratio60=float(warm[1]),
                                qualifies=cold_rule(BLOCKS, wins, losses)
                                and min(warm) >= Fraction(19, 20))
    return comparisons


def passes(summary):
    """All three worksheet screens must pass before any further review."""
    return all(summary[arm]['qualifies'] for arm in ARMS)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--score', help='completed and unblinded CSV in pilot_template.csv format')
    args = parser.parse_args()
    verify(results())
    if args.score:
        with open(args.score, newline='', encoding='utf-8-sig') as handle:
            summary = score(csv.DictReader(handle))
        for label in ('A', 'C'):
            print('B compared with', label, summary[label])
        print('Absolute low-event screen for B', summary['B'])
        print('All three proposed worksheet screens met', passes(summary))
