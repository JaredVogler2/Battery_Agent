"""Tests for private A33. Run with the A32 scripts on PYTHONPATH."""
from copy import deepcopy
import unittest
from a123 import load
from a123_drift import prior_trend,visits_scored,run
import drift_audit


class Check(unittest.TestCase):
    def test_replay(self):
        run()
        drift_audit.run()

    def test_units_and_gaps(self):
        a = [dict(cell='c',cycle=0,record='a',delivered_Ah='1',actual='3')]
        b = [dict(cell='c',cycle=300,record='b',delivered_Ah='.95',actual='2.85'),
             dict(cell='c',cycle=300,record='b',delivered_Ah='.10',actual='.3')]
        r = prior_trend(a,b,900)
        self.assertEqual((r['warn'],r['expected_loss_Ah'],r['shift_Wh']),(True,.1,.3))
        self.assertFalse(prior_trend(a,b,600)['warn'])
        with self.assertRaises(ValueError):
            prior_trend(a,b,100)
        b[0]['cell'] = 'd'
        with self.assertRaises(ValueError):
            prior_trend(a,b,900)

    def test_current_truth(self):
        checks,visits = load()
        original = next(visits_scored(checks,visits))
        edited = deepcopy(visits)
        for r in edited[original['record']]:
            r.update(actual='-100',delivered_Ah='-100')
        changed = next(visits_scored(checks,edited))
        self.assertNotEqual(original['shifted_Wh'],changed['shifted_Wh'])
        for k in ('older','prior','warn','shift_Wh','expected_loss_Ah'):
            self.assertEqual(original[k],changed[k])


if __name__=='__main__':
    unittest.main()
