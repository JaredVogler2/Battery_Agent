"""Offline scientific and transcription checks for F17 retention."""
import json
from itertools import product
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import figure
import inventory as inv
import replay
import study

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / 'statistics.json').read_text())


def enumerate_paths(pairs, initial, cap):
    # Independent finite-state recursion. Loss can occur during either half.
    if initial > cap:
        return []
    states = [(initial, (0,))]
    for i, d in pairs:
        new = set()
        for r, history in states:
            for taken in range(i+1):
                after_charge = r+i-taken
                if after_charge > cap:
                    continue
                for used in range(i-taken+1):
                    left = after_charge-d-used
                    if left >= 0:
                        new.add((left, history+(history[-1]+used+taken,)))
        states = new
    return [path for _,path in states]


class TestRetention(unittest.TestCase):
    def test_inventory_against_integer_enumeration(self):
        feasible = 0
        for pairs in product(list(product(range(3), repeat=2)), repeat=3):
            for p, u in product(range(3), range(1,4)):
                histories = enumerate_paths(pairs,p,u)
                if not histories:
                    with self.assertRaises(ValueError):
                        inv.histories(pairs,p,u)
                    continue
                feasible += 1
                B, lo, hi = inv.histories(pairs,p,u)
                self.assertIn(tuple(lo),histories)
                self.assertIn(tuple(hi),histories)
                self.assertEqual(lo, list(map(min,zip(*histories))))
                self.assertEqual(hi, list(map(max,zip(*histories))))
                for path in histories:
                    for a,b in [(1,2),(2,3),(1,3)]:
                        self.assertGreaterEqual(p+B[a]-path[a], B[a]-B[b])
        self.assertGreater(feasible,1000)

    def test_rows_and_cancellation(self):
        box = [inv.corners(95,99,1,1), inv.corners(60,99,1,1), inv.corners(61,102,1,1)]
        g = [d1+d2-i2-i3 for (_,d1),(i2,d2),(i3,_) in product(*box)]
        self.assertEqual(inv.bounds(box,1,3)['G'],[min(g),max(g)])
        z = inv.both_channels(13.3,13.4,100)
        self.assertTrue(all(abs(d-i) < .001 for i,d in z))
        with self.assertRaises(ValueError):
            inv.both_channels(14,15,100)

    def test_integral(self):
        q, area = replay.cut([(0,4),(1,3),(3,2)],2.5)
        self.assertEqual(q,2)
        self.assertEqual(area,6.25)

    def test_formation_and_assay_diagnostics(self):
        v = DATA['formation']['first']
        out = study.formation_table(v)
        self.assertAlmostEqual(out[4]['difference'],68/3)
        self.assertAlmostEqual(out[4]['B_reduction'],34/3)
        self.assertEqual(out[4]['min_B_reduction'],5)
        self.assertLess(out[0]['B_reduction'],0)
        self.assertEqual(DATA['profiles']['ndp_duplicate'],[1024,1024])
        self.assertEqual(DATA['profiles']['ndp_0to4']['upper_label_C'],348)
        self.assertLess(DATA['profiles']['U']['gc_window_peak_area'][0][2],.1)
        self.assertGreater(DATA['profiles']['M']['gc_window_peak_area'][0][2],2.8)
        self.assertLess(DATA['branch_max_errors']['D'][0],.61)
        self.assertGreater(DATA['branch_max_errors']['I'][0],46)

    def test_binder_accounting(self):
        j = DATA['jun']
        rows, arms, gate = study.binder_tables(j)
        self.assertEqual(j['changes']['GB'],[2,33])
        self.assertEqual(j['changes']['GD'],[2,46])
        self.assertAlmostEqual(gate[1]['pre_T'],81.755057901-9.119613176)
        self.assertAlmostEqual(gate[1]['pre_T'],
                               rows[-1]['PVLi_minus_PPLi_B']-rows[4]['PVLi_minus_PPLi_B'])
        self.assertTrue(61 < gate[2]['pre_T_low_mass2'] < 62)
        self.assertGreater(arms[3]['Gmin005'],2.8)
        self.assertLess(arms[1]['Gmin005'],0)
        self.assertTrue(all(p['peak_if_no_sink'] < 294 for p in arms))
        for r in arms:
            self.assertAlmostEqual(r['W'],r['sink_high_path'])
        for r in [j['arms'][1],j['arms'][3]]:
            for k,t in [('10',30),('100',90)]:
                a,b = r['witnesses'][k]
                self.assertEqual(a[int(k=='100')],t)
                self.assertEqual(b[int(k=='100')],t)
                self.assertAlmostEqual(b[2]-a[2],r['B100']-r['B10'])
        p,m = j['half']['PP'],j['half']['PP_Li']
        self.assertLess(p['D_Si'],m['D_Si'])
        self.assertGreater(p['D_areal'],m['D_areal'])
        # Contrast with zero assay estimate and independent +/-6 each,
        # plus 5 aggregate nuisance. Force a majority even in worst case.
        g=gate[2]
        lo,hi=study.assay_bounds(g['pre_T_low_mass2'],g['pre_T_high_mass2'],0,6,5)
        self.assertGreater(lo,g['pre_T_low_mass2']/2)

    def test_first_gap(self):
        total, permanent = study.first_gap(18, 5, 4.71, 0, 1.5, 1)
        self.assertAlmostEqual(total,8.29)
        self.assertAlmostEqual(permanent,4.29)
        self.assertGreater(permanent,total/2)
        self.assertAlmostEqual(study.first_gap(19,16.48,2.52,0,0,0)[0],0)

    def test_transfers(self):
        t, e = study.trip_tables(DATA['excursions'])
        d = [r for r in t if r['group']=='Li_D']
        self.assertEqual(len(d),7)
        self.assertGreater(min(r['Elow'] for r in d),17.8)
        self.assertLess(max(abs(r['net']) for r in d),.8)
        self.assertLess(max(abs(r['err_I']) for r in d),2.1)
        self.assertTrue(all(r['I_error_low'] < 0 < r['I_error_high'] for r in d))
        self.assertGreater(min(r['Gb_mixed'][0] for r in DATA['rate_checks']),35)
        self.assertTrue(all(r['G50late_box'][0] < 0 for r in DATA['rate_checks']))
        z = [r for r in t if r['group']=='Zhang']
        self.assertEqual(len(z),8)
        self.assertTrue(all(r['I_error_low']*r['I_error_high'] > 0 for r in z))
        self.assertAlmostEqual(sum(abs(r['err_I']) for r in z)/8,6.3875)
        self.assertEqual(next(v for v in e if v['method']=='err_I' and v['group']=='Zhang')['won_vs_repeatD'],3)

    def test_regeneration(self):
        for name,data in study.results().items():
            self.assertEqual(data,(HERE/name).read_text())
        svg = figure.diagram()
        ET.fromstring(svg)
        self.assertEqual(svg,(HERE/'contrast.svg').read_text())


if __name__ == '__main__':
    unittest.main()
