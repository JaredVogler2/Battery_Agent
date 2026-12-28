"""A42–43. Audit Duque v2.0 1C traces and compare delivered-charge windows.

The elapsed Time vector defines integration intervals. Calendar stamps identify
visits and check the elapsed clock. They can be rounded to whole minutes.
"""
import argparse
from collections import defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import re

import numpy as np
from scipy.io import loadmat

from cycling_energy import artifact
from duque_source import MANIFEST, fetch
from voltage_windows import observations

METHODS = ('right', 'trapezoid')
CASES = {650457: 'CC', 650458: 'CC', 652628: 'BOOST', 646540: 'BOOST',
         650456: 'RESTPulse', 652629: 'NEGPulse', 652689: 'NEGPulse',
         880398: 'BCNP1s', 880401: 'CC2'}


def stamp(text):
    text = text.strip()
    if '-' in text:
        return datetime.strptime(text, '%Y-%m-%d %I:%M:%S %p')
    if text.endswith('M'):
        return datetime.strptime(text, '%m/%d/%Y %I:%M:%S %p')
    return datetime.strptime(text, '%m/%d/%Y %H:%M:%S.%f')


def clocks(labels, elapsed, filename_time):
    times = [stamp(x) for x in labels]
    first = times[0]
    wall = np.array([(t-first).total_seconds() for t in times])
    offset = (first-filename_time).total_seconds()
    if not 0 <= offset < 60 or np.any(np.diff(wall) < 0):
        raise ValueError(f'Calendar stamp mismatch at {first}')
    return dict(start=first.isoformat(), end=times[-1].isoformat(),
                filename_delta_s=offset, wall_repeats=int(np.sum(np.diff(wall) == 0)),
                wall_max_error_s=float(np.max(np.abs(wall-elapsed))),
                minute_only=all(t.second == t.microsecond == 0 for t in times))


def integrate(t, current, voltage, method):
    """Start at the first measured sample. Positive totals mean discharge."""
    dt = np.diff(t) / 3600

    def cumulative(x):
        level = x[1:] if method == 'right' else (x[1:] + x[:-1]) / 2
        return np.r_[0., np.cumsum(-dt * level)].tolist()

    return list(zip(cumulative(current), cumulative(current * voltage), voltage.tolist()))


def read(path, entry):
    archive = int(entry['archive'])
    case = CASES[archive]
    folder = int(path.parent.name.removeprefix('Cycle '))
    match = re.fullmatch(r'(.{14})_(\w+)_protocol_OneC_1C_dchg_IN21700_30T_cycle_#(\d+)', path.stem)
    if not match or match[2] != case:
        raise ValueError(f'Unexpected discharge label {path}')
    cycle = int(match[3])
    data = loadmat(path, simplify_cells=True)['meas']
    if (data['description'] != f'One C (1C) Discharge at cycle {cycle}'
            or not 1 <= cycle-folder <= 4):
        raise ValueError(f'Cycle identity mismatch {path}')
    keys = ('Time', 'Current', 'Voltage', 'Power', 'Ah', 'Wh', 'Battery_temp_DegC')
    t, current, v, power, ah, wh, temp = fields = [np.asarray(data[k], dtype=float) for k in keys]
    if (t.ndim != 1 or len(t) < 2 or any(x.shape != t.shape for x in fields)
            or len(data['TimeStamp']) != len(t) or not np.isfinite(fields[:-1]).all()):
        raise ValueError(f'Invalid electrical channels {path}')
    times = clocks(data['TimeStamp'], t, datetime.strptime(match[1], '%m-%d-%y_%H.%M'))
    dt = np.diff(t)
    # Integrity checks on this fixed archive. Each extract is already one
    # contiguous nominal 3 A interval ending at the 2.5 V cutoff.
    if (t[0] != 0 or dt.min() <= 0 or dt.max() > 1.1 or np.max(np.abs(current+3)) > .024
            or v[0] < 3.9 or abs(v[-1]-2.5) > .002 or v.min() != v[-1]):
        raise ValueError(f'Check discharge coverage before proceeding {path}')
    finite = temp[np.isfinite(temp)]
    bad = ~np.isfinite(temp) | (temp < 5) | (temp > 50)
    digest = sha256(np.asarray([t, current, v], dtype='<f8').tobytes()).hexdigest()
    r = dict(cell=case, arm='1C', protocol=case, record=path.name,
             archive=archive, folder_cycle=folder, cycle=cycle, **times,
             opaque_label='label' in data, samples=len(t), duration_s=float(t[-1]),
             min_dt_s=float(dt.min()), max_dt_s=float(dt.max()),
             right_Vh=float(np.sum(v[1:]*dt)/3600),
             first_V=float(v[0]), last_V=float(v[-1]), max_V=float(v.max()),
             min_A=float(current.min()), max_A=float(current.max()),
             max_power_error_W=float(np.max(np.abs(power-current*v))),
             min_C=float(finite.min()) if finite.size else '',
             max_C=float(finite.max()) if finite.size else '',
             missing_temp=len(t)-len(finite), bad_temp=int(bad.sum()),
             start_Ah=float(ah[0]), start_Wh=float(wh[0]),
             counter_Ah=float(ah[0]-ah[-1]), counter_Wh=float(wh[0]-wh[-1]),
             Ah_increases=int(np.sum(np.diff(ah)>0)), Wh_increases=int(np.sum(np.diff(wh)>0)),
             sha256=entry['sha256'], trace_sha256=digest)
    curves = {}
    for method in METHODS:
        curve = integrate(t, current, v, method)
        curves[method] = curve, r['counter_Ah'], r['counter_Wh']
        for total, unit in zip(curve[-1], ('Ah', 'Wh')):
            r[f'{method}_{unit}'] = total
            r[f'{method}_minus_counter_{unit}'] = total-r['counter_'+unit]
        r[method+'_flag'] = (abs(r[method+'_minus_counter_Ah']) > .015 or
                             abs(r[method+'_minus_counter_Wh']) > .054)
    r['counter_ok'] = not (r['Ah_increases'] or r['Wh_increases']
                           or r['right_flag'] or r['trapezoid_flag'])
    return r, curves


def run(raw, write=False):
    fetch(raw, offline=True)
    groups = defaultdict(list)
    with MANIFEST.open() as stream:
        for entry in csv.DictReader(stream, delimiter='\t'):
            groups[CASES[int(entry['archive'])]].append(entry)
    audit, comparisons = [], []
    for case in sorted(groups):
        items = [read(raw / e['archive'] / e['name'], e) for e in groups[case]]
        items.sort(key=lambda pair: pair[0]['start'])
        for (a, _), (b, _) in zip(items, items[1:]):
            if a['end'] >= b['start'] or a['cycle'] >= b['cycle'] or a['folder_cycle'] >= b['folder_cycle']:
                raise ValueError(f'Overlapping visits or unordered cycles in {case}')
        audit.extend(r for r, _ in items)
        for cohort, subset in [('complete', items), ('second_base', items[1:]),
                               ('temp', [item for item in items if not item[0]['bad_temp']])]:
            comparisons.extend(observations(cohort, subset, METHODS))
    if (len(groups) != 6 or len(audit) != 289 or len({r['record'] for r in audit}) != len(audit)
            or len({r['trace_sha256'] for r in audit}) != len(audit)):
        raise ValueError('Missing or duplicate Samsung traces')
    artifact('audit', audit, write, 'duque')
    artifact('comparisons', comparisons, write, 'duque')
    print(f'Checked {len(audit)} traces and {len(comparisons)} comparison rows.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.raw, args.write)
