"""A24–A26. Check model transfer, pulse accounting and sharp ambiguity bounds."""
from copy import deepcopy
from itertools import product
from statistics import mean
import unittest

import chemistry as c
import plateau
import energy_budget
from voltage import table


class Transfer(unittest.TestCase):
    def test_artifacts(self):
        c.run()
        plateau.run()
        energy_budget.run()

    def test_budget_uses_only_delivered_energy(self):
        events = [dict(pulse=i, pulse_Wh=.4) for i in (1,2,3)]
        original = list(energy_budget.budget(events, 2., 1.55, 1.9))
        self.assertAlmostEqual(original[0]['two_rate'],1.05)
        events[1]['pulse_Wh'] = .9
        updated = list(energy_budget.budget(events, 2., 1.55, 1.9))
        self.assertEqual(original[:2], updated[:2])
        self.assertAlmostEqual(updated[2]['two_rate'], -.25)
        self.assertAlmostEqual(updated[2]['prefix_Wh'], 1.3)

    def test_signed_budget_error_constant(self):
        errors = {}
        for r in table('energy_budget_predictions'):
            e = float(r['two_rate']) - float(r['actual'])
            k = (r['model'],r['cell'],r['chamber'])
            self.assertAlmostEqual(e, errors.setdefault(k,e), places=7)
        self.assertEqual(len(errors),72)

    def test_prefix(self):
        original = c.HEADER+b'\nmeasurements\n'
        self.assertEqual(c.repeated_prefix(original), 0)
        self.assertEqual(c.repeated_prefix(original[:-3]+original), len(original)-3)
        for invalid in (b'other', c.HEADER+b'other'+original, original*3):
            with self.assertRaises(ValueError):
                c.repeated_prefix(invalid)

    def test_compressed_knots(self):
        points = [(1.,5.),(1.,3.),(2.,2.),(4.,.5)]
        bracket = c.brackets(points)
        for v, expected in [(0,4),(1,4),(1.5,3),(2,2),(3,1.25),(4,.5),(5,.5)]:
            self.assertAlmostEqual(c.interpolate(dict(last_V=v, **bracket(v))), expected)

    def test_no_target_energy_enters_estimates(self):
        inputs = [table('chemistry_'+k) for k in ('tests','reference','inputs')]
        original = list(c.predictions(*inputs))
        changed = deepcopy(inputs)
        for r in changed[-1]:
            if r['rate']=='1C':
                r['actual'] = str(2*float(r['actual']))
        new = list(c.predictions(*changed))
        self.assertEqual(len(original), len(new))
        for a,b in zip(original,new):
            self.assertEqual(b,dict(a, actual=2*a['actual']))
        changed[1][0]['cell'] = 'wrong'
        with self.assertRaises(ValueError):
            list(c.predictions(*changed))

    def test_balanced_errors(self):
        for s in table('chemistry_summary'):
            if s['subset'] != 'all':
                continue
            selected = [r for r in table('chemistry_predictions')
                        if (s['chamber'],s['model']) == (r['chamber'],r['model'])]
            errors = [mean(abs(float(r[s['method']])-float(r['actual'])) for r in selected
                           if r['cell']==cell) for cell in {r['cell'] for r in selected}]
            self.assertEqual(len(errors), 4)
            self.assertAlmostEqual(float(s['mae_Wh']), mean(errors), places=8)
            if any(r['repaired']=='True' for r in selected):
                self.assertEqual(s['eligible'],'False')
                self.assertNotEqual(s['passes'],'True')


class Ambiguity(unittest.TestCase):
    def test_sharp_by_enumeration(self):
        # All eight binary assignments of energies on three observations.
        # Check every half-integer predictor on the discrete union of intervals.
        x = [0, 1, 1]
        for ys in product((0,1), repeat=3):
            rows = [dict(last_V=str(v),temp_C='20',actual=y,pulse=i)
                    for i,(v,y) in enumerate(zip(x,ys))]
            pairs = list(plateau.differences(rows))
            for monotone in (False, True):
                for mv in (0,500):
                    bound = plateau.witness(pairs,mv,None,monotone)['bound_Wh']
                    inputs = [{v-mv/1000, v, v+mv/1000} for v in x]
                    knots = sorted(set.union(*inputs))
                    def costs():
                        for values in product((0,.5,1),repeat=len(knots)):
                            if monotone and list(values)!=sorted(values):
                                continue
                            f = dict(zip(knots,values))
                            yield max(abs(f[u]-y) for xs,y in zip(inputs,ys) for u in xs)
                    self.assertEqual(bound,min(costs()))

    def test_overlapping_temperature_and_voltage(self):
        rows = [dict(pulse=1, last_V='3.301',temp_C='25.2',actual='4'),
                dict(pulse=2, last_V='3.299',temp_C='25',actual='2')]
        pairs = list(plateau.differences(rows))
        self.assertEqual(plateau.witness(pairs,1,.1,False)['bound_Wh'],1)
        self.assertEqual(plateau.witness(pairs,1,.0999,False)['bound_Wh'],0)
        self.assertEqual(plateau.witness(pairs,.999,.1,False)['bound_Wh'],0)


if __name__=='__main__':
    unittest.main()
