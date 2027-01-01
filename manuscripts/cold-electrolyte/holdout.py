"""Describe an independent 50 mol% LiFSI validation after the rankings are locked.

Use python3 -B -S holdout.py locked.json paired.csv. Input templates are blank.
A report compares observed directions with a practical margin. It cannot test
independence, authenticate a lock date or establish a population difference.
"""
from argparse import ArgumentParser
import csv
import json
from math import exp, log, prod
from pathlib import Path
from statistics import mean, stdev

from screen import positive

HEADER = ('block', 'A_prep', 'B_prep', 'A_mS_cm', 'B_mS_cm', 'A_status', 'B_status')
CUT = positive('1.25')


def read_plan(text):
    """Reject duplicate keys, including inside nested prediction records."""
    def unique(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError('Duplicate JSON key '+key)
            out[key] = value
        return out

    return json.loads(text, parse_float=str, object_pairs_hook=unique)


def keys(items, label):
    if (not isinstance(items, list) or len(items)<2 or
            any(not isinstance(i,str) or not i.strip() or i.strip()!=i for i in items)
            or len(items)!=len(set(items))):
        raise ValueError('Supply unique nonblank identifiers in '+label)
    return set(items)


def direction(ratio, factor):
    return 'A' if ratio>factor else 'B' if ratio<1/factor else 'within margin'


def score(plan, data):
    if not isinstance(plan.get('protocol_id'),str) or not plan['protocol_id'].strip():
        raise ValueError('Supply the registered protocol ID')
    used = keys(plan['development_preps'],'development_preps')
    planned = keys(plan['evaluation_blocks'],'evaluation_blocks')
    factor = positive(plan['practical_ratio'])
    if factor<=1:
        raise ValueError('practical_ratio must exceed one')
    predictions = {}
    for method in ('D1','D3'):
        estimates = plan[method]
        predictions[method] = positive(estimates['A_mS_cm'])/positive(estimates['B_mS_cm'])
    table = csv.DictReader(data)
    if tuple(table.fieldnames or ())!=HEADER:
        raise ValueError('Use the exact paired template header')
    a, b = [], []
    for r in table:
        if None in r or None in r.values() or r['block'] not in planned:
            raise ValueError('Unexpected, repeated or incomplete block')
        planned.remove(r['block'])
        for arm, series in [('A',a),('B',b)]:
            identifier = r[arm+'_prep']
            if not identifier.strip() or identifier!=identifier.strip() or identifier in used:
                raise ValueError('Missing, reused or development preparation ID')
            if r[arm+'_status']!='qualified':
                raise ValueError('Review invalid, missing or censored endpoints under the protocol')
            used.add(identifier)
            series.append(positive(r[arm+'_mS_cm']))
    if planned:
        raise ValueError('Missing planned blocks')
    pairs = [x/y for x,y in zip(a,b,strict=True)]
    diffs = [log(x.numerator)-log(x.denominator) for x in pairs]
    n = len(pairs)
    result = {
        'protocol_id':plan['protocol_id'], 'blocks':n, 'practical_ratio':float(factor),
        'mean_ln_A_over_B':mean(diffs), 'sd_ln_A_over_B':stdev(diffs),
        'geometric_A_over_B':exp(mean(diffs)),
        'observed_direction':direction(prod(pairs),factor**n),
        'locked_predictions':{
            k:{'A_over_B':float(q),'direction':direction(q,factor)} for k,q in predictions.items()
        },
        'arithmetic_mean_A_mS_cm':float(mean(a)), 'arithmetic_mean_B_mS_cm':float(mean(b)),
        'A_below_1_25':sum(x<CUT for x in a), 'B_below_1_25':sum(x<CUT for x in b),
        'scope':'Descriptive only. Assess uncertainty under the registered protocol.'
    }
    return result


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('lock', type=Path)
    parser.add_argument('pairs', type=Path)
    args = parser.parse_args()
    try:
        plan = read_plan(args.lock.read_text(encoding='utf-8'))
        with args.pairs.open(encoding='utf-8-sig',newline='') as f:
            print(json.dumps(score(plan,f),indent=2,allow_nan=False))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as e:
        parser.error(str(e))
