"""M03–04. Conditional sodium budgets and Fang et al. SI endpoint checks."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'results'
PDF_SHA256 = 'a2a50c52b5f5ccbe9f57e296bfc0a9108fe612cc47906cda21a64505dc0125be'
PDF_MD5 = 'b55c01a69adf819e133225724cd52ad2'
NA = Q('22.98977')
HOST = (Q('.67')*NA + Q('.1')*Q('6.94') + Q('.37')*Q('55.845')
        + Q('.53')*Q('54.938044') + 2*Q('15.999'))
F = Q('96485.33212') / Q('3.6')  # mAh per mole of electrons
X, BEFORE, AFTER = Q('.32'), Q(61), Q(125)
HC, OXIDE = Q('.5'), Q(1)  # nominal active mg/cm², before adding sodium
BUDGET, ADDED = X*F/HOST, X*NA/HOST


def max_h(count_na, before=BEFORE, after=AFTER, x=X):
    """Maximum counted carbon g per original oxide g under inventory only."""
    if not 0 <= before < after or x < 0 or count_na not in (0, 1):
        raise ValueError('require increasing capacities, nonnegative sodium and binary flag')
    return x*(F-count_na*after*NA)/(HOST*(after-before))-1


def limits():
    # Optimistic rounding corner. This is a sensitivity, not an error model.
    for name, before, after, x in [('nominal', BEFORE, AFTER, X),
                                    ('favorable', Q('61.5'), Q('124.5'), Q('.325'))]:
        for count in (0, 1):
            h = max_h(count, before, after, x)
            ratio = h*OXIDE/HC
            yield dict(inputs=name, count_added_Na=count, before_mAh_g=before,
                       after_mAh_g=after, Na_per_formula=x,
                       max_HC_per_host=h, max_HC_area_per_oxide_area=ratio,
                       min_opposing_loading_change=max(Q(0), (1-ratio)/(1+ratio)))


def budget(count_na, both, area=Q(1), hc=HC, oxide=OXIDE):
    """Matched active masses per gram of original cathode host."""
    if min(area, hc, oxide) <= 0 or any(flag not in (0, 1) for flag in (both, count_na)):
        raise ValueError('positive area ratio and loadings, binary mass conventions')
    h = Q(area)*Q(hc)/Q(oxide)
    base = 1+both*h
    required = AFTER*(base+count_na*ADDED)-BEFORE*base
    # Recompute the modified mass as the hypothesized Na increment varies.
    needed_x = (AFTER-BEFORE)*base*HOST/(F-count_na*AFTER*NA)
    return dict(count_HC=both, count_added_Na=count_na, HC_area_per_oxide_area=area,
                HC_per_host=h, budget_mAh_g_host=BUDGET, gain_mAh_g_host=required,
                excess_mAh_g_host=required-BUDGET, within_budget=required <= BUDGET,
                minimum_Na_per_formula=needed_x,
                modified_mAh_g_HC=AFTER*(base+count_na*ADDED)/h)


# Read visually identified PDF paths only. The first and last major x ticks
# calibrate capacity. The two path coordinates preserve the sign of drawing
# direction, which need not match the direction in time.
# Page: (tick labels' maximum, ticks, trace count, {index: (label, start, end)})
PANELS = {
    5: (100, (1401, 1869, 2337, 2804, 3272, 3740), 2, {
        0: ('S1_to_1.5V', 3447, 1401)}),
    9: (200, (1234, 1907, 2580, 3253, 3926), 18, {
        0: ('S5a_initial_charge', 1234, 2886),
        16: ('S5b_initial_predischarge', 2412, 1234),
        17: ('S5b_initial_charge', 1234, 3997)}),
    10: (400, (1230, 1861, 2491, 3122, 3752), 3, {
        0: ('S6_initial_down', 1230, 3982),
        1: ('S6_initial_up', 1230, 3046),
        2: ('S6_second_down', 1230, 1611)}),
    11: (200, (1293, 1922, 2551, 3180, 3809), 4, {
        0: ('S7_fresh_charge', 1293, 3889)}),
    13: (150, (1312, 2035, 2759, 3482), 6, {
        0: ('S9_dark_up', 1312, 3956),
        1: ('S9_dark_down', 1312, 3069)})
}


def drawings(operations):
    """Extract local-coordinate axis ticks and stroke endpoints for this PDF."""
    ticks, traces, line = set(), [], []
    for xy, op in operations:
        if op == b'm':
            line = [xy]
        elif op == b'l':
            line.append(xy)
        elif op == b'S' and line:
            start, end = line[0], line[-1]
            if len(line) == 2 and start[0] == end[0] and end[1]-start[1] == 69:
                ticks.add(start[0])
            if len(line) > 12:
                # The file splits some curves into consecutive stroke fragments.
                if traces and traces[-1][1] == start:
                    traces[-1] = traces[-1][0], end
                else:
                    traces.append((start, end))
            line = []
    return tuple(sorted(ticks)), [(u[0], v[0]) for u, v in traces]


def replay(pdf):
    data = pdf.read_bytes()
    if (len(data) != 1832866 or hashlib.sha256(data).hexdigest() != PDF_SHA256
            or hashlib.md5(data, usedforsecurity=False).hexdigest() != PDF_MD5):
        raise ValueError('expected Fang et al. SI v1, Figshare file 41556641')
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    if len(reader.pages) != 16:
        raise ValueError('unexpected page count')
    for page, (_, expected, n, selected) in PANELS.items():
        ticks, paths = drawings(reader.pages[page-1].get_contents().operations)
        if ticks != expected or len(paths) != n or any(
                paths[j] != coords[1:] for j, coords in selected.items()):
            raise ValueError(f'check PDF geometry on page {page}')


def profiles():
    for page, (label, ticks, _, selected) in PANELS.items():
        x, y = ticks[0], ticks[-1]
        if not all(abs((t-x)*(len(ticks)-1)-i*(y-x)) <= len(ticks)-1
                   for i, t in enumerate(ticks)):
            raise ValueError('nonuniform major ticks')
        for index, (name, start, end) in selected.items():
            if min(start, end) != x:
                raise ValueError('trace does not touch capacity zero')
            yield dict(pdf_page=page, trace=name, index=index, tick_zero=x,
                       tick_last=y, last_mAh_g=label, start_x=start, end_x=end,
                       estimated_mAh_g=Q(label*abs(end-start), y-x))


def balance():
    """S5 only. Compare independent stoichiometric and plotted references."""
    q = {row['trace']: row['estimated_mAh_g'] for row in profiles()}
    a, b, c = (q['S5a_initial_charge'], q['S5b_initial_charge'],
               q['S5b_initial_predischarge'])
    for count in (0, 1):
        scale = 1+count*ADDED
        delta = b*scale-a
        references = [('stoichiometric', BUDGET, 0), ('S5b_per_host', c, 1)]
        if count:
            references.append(('S5b_per_added_mass_inclusive', c*scale, scale))
        for reference, value, weight in references:
            residual = delta-value
            factor = scale+1+weight
            # Independent ±2 mAh/g perturbations to each plotted span.
            yield dict(count_added_Na_on_S5b_charge=count, reference=reference,
                       gain_mAh_g_host=delta, reference_mAh_g_host=value,
                       excess_mAh_g_host=residual, low_at_2=residual-2*factor,
                       high_at_2=residual+2*factor,
                       per_span_change_to_zero_mAh_g=abs(residual)/factor)


def datasets():
    yield 'limits', limits()
    yield 'budget', (budget(count, both, area) for area in (Q('.4'), Q('.6'), Q(1))
                     for both in (0, 1) for count in (0, 1))
    yield 'profiles', profiles()
    yield 'balance', balance()


def render(rows):
    rows = list(rows)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(f'{float(x):.9f}' if isinstance(x, Q) else x
                        for x in row.values())
    return buf.getvalue()


def check(write=False):
    for name, rows in datasets():
        path = OUT / f'loading_{name}.csv'
        data = render(rows)
        if write:
            path.write_text(data, encoding='utf8')
        elif data != path.read_text(encoding='utf8'):
            raise ValueError(f'stale {path.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', type=Path, help='optional Figshare SI verification (pypdf)')
    parser.add_argument('--write', action='store_true', help='regenerate four result tables')
    args = parser.parse_args()
    if args.pdf:
        replay(args.pdf)
        print('Verified Fang et al. supplement hashes, ticks and ten plotted spans.')
    check(args.write)
    print('Checked conditional mass thresholds, plotted spans and charge balances.')
