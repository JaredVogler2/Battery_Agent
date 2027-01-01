"""Offline independent enumeration, source geometry and regression checks."""
import csv
from dataclasses import replace
import assay
import controls
import reversal as rev
import fixture
import robust
import io
from pathlib import Path
from unittest import TestCase, main
import xml.etree.ElementTree as ET

from figure import render
from inventory import assess, design, fill, inventory, observed, plot_stress, span, stress

HERE = Path(__file__).resolve().parent


def possibilities(a, b, w):
    """All states in three finite stores, grouped by total oxidized charge."""
    sets = {}
    for liquid in range(a + 1):
        for counter in range(b + 1):
            for solid in range(w + 1):
                sets.setdefault(liquid + counter + solid, set()).add(counter)
    return {z: max(s) - min(s) for z, s in sets.items()}


class TestBalance(TestCase):
    def test_exact_integer_states(self):
        # No interval formulas used in the brute-force comparator.
        for a in range(1, 9):
            for b in range(a + 1, 11):
                baseline = possibilities(a, b, 0)
                for w in range(11):
                    loaded = possibilities(a, b, w)
                    for P in range(11):
                        h = P - w
                        simultaneous = []
                        for z, blank in baseline.items():
                            x, y = min(z, a) / a, max(0, z - a) / b
                            if z + P not in loaded:
                                with self.assertRaises(ValueError):
                                    assess(a, b, y, P, h, x, 0, 1)
                                continue
                            _, q0, q1 = assess(a, b, y, P, h, x, 0, 1)
                            self.assertAlmostEqual(q0, blank)
                            self.assertAlmostEqual(q1, loaded[z + P])
                            self.assertLessEqual(blank + loaded[z + P], a + b - h)
                            if blank == a and loaded[z + P] == b:
                                simultaneous.append(z)
                        if h == 0 and w >= b - a:
                            self.assertEqual(simultaneous, [a])
                        if h > 0:
                            self.assertEqual(simultaneous, [])

    def test_design_and_failure(self):
        A, C = inventory(25, .1), inventory(45, .1)
        self.assertAlmostEqual(A, 67.0037028611)
        self.assertAlmostEqual(fill(A, C), .30)
        self.assertAlmostEqual(fill(A, C, .75, .10, .90), .10 + .15 * 25 / 45)
        _, low0, low1 = assess(A, C, .2, 80)
        _, fit0, fit1 = assess(A, C, .3, 80)
        _, high0, high1 = assess(A, C, .5, 80)
        self.assertAlmostEqual(high0, fit0)
        self.assertAlmostEqual(low1, fit1)
        self.assertAlmostEqual((low1 - low0) / (fit1 - fit0), 1.25)
        self.assertAlmostEqual(high1, 84.424665605, places=6)
        self.assertAlmostEqual(fit1, 108.545998635, places=6)
        self.assertLess(assess(A, C, .30, 80, 15)[2], 100)
        self.assertLess(assess(A, C, .30, 20, 0)[2], 100)
        self.assertGreater(assess(A, C, .50, 80, -20)[2], 100)

    def test_stress(self):
        low, high = stress()
        self.assertAlmostEqual(low, 100.603196, places=6)
        self.assertAlmostEqual(high, 97.163777, places=6)
        # Both endpoints are attained in the inventory relaxation.
        A, C = inventory(25, .1), inventory(45, .1)
        worst = assess(.99*A, .99*C, .31, 60, 5, .51)
        best = assess(1.01*A, 1.01*C, .49, 60, -10, .49)
        self.assertAlmostEqual(worst[2], low)
        self.assertAlmostEqual(best[2], high)

    def test_reject(self):
        for fn, args in ((inventory, (0, .1)), (fill, (4, 2)),
                         (span, (1, 2, 4)), (assess, (1, 2, .9, 10, 8)),
                         (assess, (1, 2, .5, 10, 12)), (assess, (1, 2, .5, -1)),
                         (assess, (1, 2, float("nan"), 5))):
            with self.assertRaises(ValueError):
                fn(*args)

    def test_chart(self):
        chart = (HERE / "counter.svg").read_text(encoding="utf-8")
        self.assertEqual(render(), chart)
        self.assertEqual(ET.fromstring(chart).tag, "{http://www.w3.org/2000/svg}svg")

    def test_figures_and_tables(self):
        for path, data in (("readings.csv", observed()), ("design.csv", design())):
            self.assertEqual((HERE / path).read_text(), data)
        with (HERE / "s1.csv").open() as f:
            points = list(csv.DictReader(f))
        self.assertEqual(len(points), 54)
        for r in points:
            y0, y, ht, top = map(float, (r["axis_y0"], r["y_center"],
                                        r["axis_height"], r["axis_max_mAh"]))
            q = (y0 - y) * top / ht
            self.assertAlmostEqual(q, float(r["plot_mAh"]), delta=.000501)
        obs = list(csv.DictReader(io.StringIO(observed())))
        self.assertEqual(len(obs), 9)
        self.assertEqual((obs[0]["blank_plot_mAh"], obs[0]["loaded_plot_mAh"]),
                         ("64.225", "103.843"))
        stress_by_ion = plot_stress()
        nominal = inventory(25, .2)
        self.assertLess(stress_by_ion["Li"], nominal)
        self.assertGreater(stress_by_ion["K"], nominal)
        self.assertGreater(stress_by_ion["Na"], nominal)



class TestFlow(TestCase):
    def test_joint_assay(self):
        self.assertEqual((HERE/'examples.json').read_text(), assay.render())
        d = assay.bounds(55, 50, 24.75)
        self.assertEqual(d['decision'], 'excluded')
        self.assertGreater(min(d['gradient_only'], d['counter_only']), 100)
        self.assertAlmostEqual(d['upper_mAh'], 99.558548884)
        self.assertAlmostEqual(d['counter_inventory'], 147.167108476)
        self.assertAlmostEqual(d['favorable_counter_pct'], 25.75)
        self.assertAlmostEqual(1.01*fixture.A*(.51-.351)+3,
                               d['counter_inventory']*(.351-.2575))
        for radius, decision in ((.90, 'inconsistent'), (1.03, 'excluded'), (1.04, 'open')):
            self.assertEqual(assay.bounds(55, 50, 24.75, radius, radius)['decision'], decision)
        self.assertEqual(assay.bounds(55, 20, 99)['reason'], 'guard')
        self.assertEqual(assay.bounds(55, 20, 20)['reason'], 'inventory')
        self.assertTrue(assay.bounds(55, 94, 20)['crosses_guard'])
        for args in ((95, 50, 50), (55, 51, -1), (55, 40, 30, -1), (55, 80, float('nan'))):
            with self.assertRaises(ValueError):
                assay.bounds(*args)

    def test_relaxing_assays(self):
        for v, _ in rev.DESIGNS:
            for x in (6.6, 20, 35.1, 48, 58, 79, 93.4):
                for y in (6.6, 15, 25.75, 35.1, 40, 72, 93.4):
                    last = -1.
                    for e in (0, .1, .5, 1, 2, 5, 100):
                        d = assay.bounds(v, x, y, e, e)
                        upper = d.get('upper_mAh', -1.)
                        self.assertGreaterEqual(upper+1e-8, last)
                        if upper >= 0:
                            self.assertLessEqual(upper, min(d['counter_only'], d['gradient_only'])+1e-8)
                        last = upper

    def test_transport(self):
        self.assertEqual((HERE/'flow.csv').read_text(), rev.render(rev.rows()))
        self.assertEqual((HERE/'reversal.csv').read_text(), rev.render(rev.thresholds()))
        # 20 mL per minute of 99 mM; compare charge transferred in one minute.
        s = rev.conversion(-50, .099, 20)
        self.assertAlmostEqual(s * inventory(20, .099), 50/60)
        self.assertLess(s, .016)
        with self.assertRaises(ValueError):
            rev.conversion(50, .1, 0)
        rows = list(rev.rows())
        self.assertLess(rows[2]['min_blank_fraction'], .99)
        self.assertAlmostEqual(rows[2]['min_loaded_ceiling'], 97.272146977)
        self.assertAlmostEqual(rows[4]['min_loaded_ceiling'], 101.00673236)
        self.assertAlmostEqual(rows[4]['max_reference_bound'], 99.150849635)
        self.assertLess(rows[5]['working_span_min'], 100)
        for volume, spec in rev.DESIGNS:
            lo, hi = rev.interval(spec)
            self.assertTrue(lo < volume < hi)
            for v in (lo-1.e-5, lo+1.e-5, hi-1.e-5, hi+1.e-5):
                row = fixture.range_row(v, rev.FILL, 1, spec)
                ok = (row['min_blank_fraction'] > .99999999
                      and row['min_loaded_ceiling'] >= 100 and row['high_50_bound'] < 100)
                self.assertEqual(lo <= v < hi, ok)

    def test_reversal(self):
        for v, s in rev.DESIGNS:
            limit = rev.minimum_gradient(v, s)['min_gradient']
            self.assertAlmostEqual(rev.ceiling(v, s, limit), 100)
            self.assertLess(rev.ceiling(v, s, limit-1.e-6), 100)
            self.assertAlmostEqual(rev.ceiling(v, s, .20), 96.327755715 if v == 52.5 else 98.165978017)
            for h in (0, 5, 15.5):
                for extreme in (True, False):
                    r = rev.minimum_gradient(v, s, h, extreme)
                    a = inventory(25, .1)*(1+.01*extreme)
                    c = inventory(v, .1)*(1+.01*extreme)
                    start = (a+c)*(.361-.01*extreme)-3*extreme+80
                    high = a*r['x_limit']+c*r['y_limit']+80-h
                    low = a*r['witness_x_low']+c*r['witness_y_low']
                    self.assertAlmostEqual(start, high)
                    self.assertAlmostEqual(high, low)
                    self.assertAlmostEqual(c*(r['witness_y_low']-r['y_limit']), 100)
                    self.assertGreaterEqual(r['min_gradient'], limit)
        for g in (-1, float('nan'), 1):
            with self.assertRaises(ValueError):
                rev.ceiling(55, rev.TIGHT, g)


class TestPilot(TestCase):
    def test_rounded(self):
        spec = fixture.PILOT
        v, y, r = fixture.optimal()
        self.assertAlmostEqual(v, 52.469533073, places=7)
        for margin in fixture.margins(v, y):
            self.assertAlmostEqual(margin, r)
        self.assertAlmostEqual(r, 1.5351842377)
        row = fixture.range_row(52.5, .295, 0)
        self.assertAlmostEqual(row['min_loaded_ceiling'], 101.5357633364)
        self.assertAlmostEqual(row['high_50_bound'], 98.50275308274)
        self.assertAlmostEqual(row['high_50_bound'], row['high_50_corner_at_min_P'])
        self.assertAlmostEqual(row['min_blank_fraction'], 1)
        for v, y in ((v, y), (52.5, .295)):
            slack = min(fixture.margins(v, y))
            self.assertGreater(slack, 1.49)
            for rho, possible in ((slack-1e-5, True), (slack+1e-5, False)):
                row = fixture.range_row(v, y, rho)
                feasible = (row['min_loaded_ceiling'] >= 100
                            and row['min_blank_fraction'] > .999999999
                            and row['high_50_bound'] < 100)
                self.assertEqual(feasible, possible)
        self.assertGreater(fixture.range_row(52.5, .295, 0, spec, -5)['high_50_bound'], 100)
        self.assertLess(fixture.range_row(52.5, .295, 0,
                        replace(spec, excess_max=22.1))['min_loaded_ceiling'], 100)

    def test_fill_interval(self):
        self.assertIsNone(robust.allowed(45, fixture.PILOT))
        self.assertAlmostEqual(robust.minimum(), 44.496888547)
        self.assertAlmostEqual(robust.minimum(fixture.PILOT), 51.15456915)
        self.assertAlmostEqual(robust.minimum(fixture.PILOT, .5), 75.64476733)
        for spec in (robust.Spec(), fixture.PILOT, replace(fixture.PILOT, offset=5)):
            for v in (45, 50, 52.5, 55, 65, 90):
                interval = robust.allowed(v, spec)
                fills = [.2, .3, .5]
                if interval:
                    fills += [x+d for x in interval for d in (-1e-5, 1e-5)]
                for y in fills:
                    cases = list(fixture.check_corners(v, y, 0, spec))
                    result = all(t['blank_ceiling'] >= spec.blank_fraction*t['full_blank']-1e-8
                                 and t['loaded_at_min_P'] >= spec.target-1e-8 for t in cases)
                    self.assertEqual(result, bool(interval and interval[0] <= y <= interval[1]))
        with self.assertRaises(ValueError):
            robust.minimum(replace(fixture.PILOT, excess_max=22.1))
        with self.assertRaises(ValueError):
            robust.Spec(inventory_error=1)
        for filename, text in [('tolerances.csv', robust.table()), ('fixture.csv', fixture.table())]:
            self.assertEqual((HERE / filename).read_text(), text)

    def test_controls_and_limits(self):
        self.assertEqual((HERE / 'controls.csv').read_text(), controls.render())
        rows = {r['setting']: r for r in controls.rows() if r['extra_mAh'] == 1}
        for label in ('common_exact', 'fixed_counter'):
            for field in ('z_mAh', 'min_loaded_ceiling', 'min_blank_fraction'):
                self.assertAlmostEqual(rows[label][field], rows['fixed_working'][field])
        self.assertAlmostEqual(rows['common_exact']['initial_work_minus_counter_mV'], 0)
        self.assertLess(rows['common_rounded']['comparator_max'], 100)
        self.assertAlmostEqual(rows['common_rounded']['min_loaded_ceiling'], 100.5622968)
        v, f, r = controls.optimum()
        for m in controls.same_fill_slacks(v, f):
            self.assertAlmostEqual(m, r)
        self.assertAlmostEqual(controls.best_common(52.5)[0], .361, delta=.001)
        common = replace(fixture.PILOT, x=f)
        optimum = fixture.range_row(v, f, r, common)
        self.assertAlmostEqual(optimum['min_blank_fraction'], 1)
        self.assertAlmostEqual(optimum['min_loaded_ceiling'], 100)
        self.assertAlmostEqual(optimum['high_50_bound'], 100)
        # Before adding solid, a liquid-only offset must still fit in both loops.
        s = robust.Spec(target=1, solid_min=100, excess_max=0, offset=40, blank_fraction=.1)
        self.assertGreater(robust.allowed(45, s)[0], .07)
        self.assertIsNotNone(robust.allowed(55, robust.Spec(x=.06)))
        bad = fixture.range_row(52.5, .295, 1, fixture.PILOT, -.5)
        self.assertGreater(bad['high_50_corner_at_min_P'], 100)

    def test_nominal_volume_window(self):
        lo, hi = controls.volume_window()
        self.assertAlmostEqual(lo, 52.13398990794)
        self.assertAlmostEqual(hi, 52.89933198646)
        self.assertIsNone(controls.volume_window(radius=2))
        # Challenge every finite interval just inside and outside its ends.
        for pct in range(300, 401, 2):
            f = pct/1000
            for r in (0, .75, 1.25):
                limits = controls.volume_window(f, r)
                if limits:
                    spec = replace(fixture.PILOT, x=f)
                    for bound in limits:
                        for v in (bound-.00001, bound+.00001):
                            row = fixture.range_row(v, f, r, spec)
                            outcome = (row['min_blank_fraction'] > 1-1e-9
                                       and row['min_loaded_ceiling'] >= 100
                                       and row['high_50_bound'] < 100)
                            self.assertEqual(outcome, limits[0] <= v < limits[1])

    def test_internal_transfer(self):
        # Reducing solid by d inside the loop oxidizes exactly d of liquid.
        # Initial accessible total and recurring solid span both stay fixed.
        A, C = inventory(25, .1), inventory(45, .1)
        d = 15
        reference = assess(A, C, .30, 80, d)[2]
        internal = assess(A, C, .30+d/C, 80-d, 0)[2]
        external = assess(A, C, .30, 80-d, 0)[2]
        self.assertAlmostEqual(reference, internal)
        self.assertGreater(external, reference)


if __name__ == "__main__":
    main()
