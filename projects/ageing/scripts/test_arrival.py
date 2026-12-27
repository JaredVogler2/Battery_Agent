import csv
import unittest

from arrival import ROOT, audit, fractions, step, tables


def sample(t,current,v):
    return [0,0,t,11,'Discharge',v,current,0,0,0,current*t,0,0,current*v*t,25]


class Arrival(unittest.TestCase):
    def test_direction_and_clock(self):
        reading = step([sample(.1,-1,3),sample(.5,-1,3)],'Discharge')
        self.assertEqual(reading['mAh'],500.)
        self.assertAlmostEqual(reading['integrated_Wh'],1.5)
        reverse = step([sample(.1,.001,3)],'Discharge')
        self.assertLess(reverse['mAh'],0)
        self.assertLess(reverse['Wh'],0)
        with self.assertRaises(ValueError):
            step([sample(.1,-1,3),sample(.01,-1,3)],'Discharge')
        with self.assertRaises(ValueError):
            step([sample(.1,-1,3)],'Pause')

    def test_error_denominator(self):
        full = step([sample(.5,-1,3)],'Discharge')
        small = step([sample(.0001,-1,3)],'Discharge')
        small['Wh'] = -.0003
        ref, checks = audit({11:small,17:full,18:full},'sample','final')
        self.assertEqual(ref['Wh'],3.)
        self.assertTrue(checks[0]['sign_disagreement'])
        self.assertAlmostEqual(checks[0]['Wh_error_pct'],.02)
        self.assertFalse(checks[0]['over_tolerance'])
        small['Wh'] = -.02
        _, checks = audit({11:small,17:full,18:full},'sample','final')
        self.assertTrue(checks[0]['over_tolerance'])

    def test_signed_thresholds_and_retention(self):
        a = fractions(dict(mAh=1,Wh=-.01),dict(Wh=2),dict(mAh=100,Wh=1))
        self.assertEqual(a['arrival_pct'],-1.)
        self.assertTrue(a['near_1'])
        self.assertEqual(a['retention_pct'],50.)
        b = fractions(dict(mAh=1,Wh=.03),dict(Wh=2),dict(mAh=100,Wh=1))
        self.assertFalse(b['near_1'])
        self.assertTrue(b['near_5'])

    def test_missing_arm_is_not_zero(self):
        row = dict(storage='25',suffix='70',pause_h=4,arrival_Wh=1,
                   retention_pct=90,near_1=False,near_5=False)
        _, contrasts = tables([dict(**row,tester='921',history='CU10',arrival_pct=50),
                               dict(**row,tester='1164',history='NoCU',arrival_pct=40)])
        all_rows, same_tester, _ = contrasts
        self.assertEqual(all_rows['arrival_pct_diff_pp'],10)
        self.assertEqual(same_tester['n_NoCU'],0)
        self.assertIsNone(same_tester['arrival_pct_diff_pp'])

    def test_outputs_align_with_calendar(self):
        with (ROOT/'calendar_pairs.csv').open() as f:
            pairs={r['cell']:r for r in csv.DictReader(f) if r['baseline']=='00_Init_CUs'}
        with (ROOT/'arrival_cells.csv').open() as f:
            cells=list(csv.DictReader(f))
        self.assertEqual(len(cells),35)
        self.assertEqual({r['cell'] for r in cells},set(pairs))
        for row in cells:
            ref = pairs[row['cell']]
            for key in ('initial2','final2'):
                self.assertAlmostEqual(float(ref[key]),float(row[key+'_mAh']),places=5)
            self.assertAlmostEqual(100*float(row['arrival_Wh'])/float(row['final2_Wh']),
                                   float(row['arrival_pct']),places=6)
        with (ROOT/'arrival_checks.csv').open() as f:
            checks=list(csv.DictReader(f))
        self.assertEqual(len(checks),210)
        self.assertTrue(all(r['over_tolerance']=='False' for r in checks))
