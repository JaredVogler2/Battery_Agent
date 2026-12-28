"""M06 offline controls. The optional replay independently checks SI pixels."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sodium_core as m


class CoreBudget(unittest.TestCase):
    def test_input_units(self):
        coat = m.inputs(False)
        self.assertEqual(m.AREA,1326)
        self.assertEqual(coat['positive_coating_g'],Q('19.89'))
        self.assertEqual(coat['acid_equivalent_g'],Q('.3978'))
        self.assertEqual(coat['maximum_Ah']*3600,
                         Q('.3978')/Q('60.052')*Q('96485.33212'))
        self.assertLess(coat['at_half_cell_yield_Ah'],coat['maximum_Ah'])
        self.assertEqual(m.inputs(True)['maximum_Ah']*Q('.942'),coat['maximum_Ah'])

    def test_energy_corners(self):
        for active,r in product((False,True),(Q(0),Q('.5'))):
            exact = [m.scenario(active,e,f,g,h) for e,f,g,h in product(
                [112-r,112+r],[130-r,130+r],[Q('55.2'),Q('55.3')],[Q('54'),Q('54.1')])]
            bounds = [x for x in m.scenarios() if x['density_allowance_Wh_kg']==r and
                      x['loading_basis']==('oxide' if active else 'coating')]
            for field in ('gain_Wh','fraction_gain','minimum_extra_mean_V',
                          'excess_at_4p3_Wh','max_treated_Ah_same_mean_or_lower'):
                for side in (min,max):
                    self.assertEqual(side(x[field] for x in bounds),
                                     side(x[field] for x in exact))
            self.assertEqual(min(z['minimum_extra_mean_V'] for z in exact)<Q('4.3'),
                             bool(active and r))

    def test_endpoint_identities(self):
        for x in m.scenarios():
            gain = x['gain_Wh']
            q = x['maximum_Ah']
            self.assertEqual(gain,q*x['minimum_extra_mean_V'])
            self.assertEqual(gain,x['minimum_acid_at_4p3_g']*m.F/m.ACID*Q('4.3'))
            self.assertEqual(gain*x['max_treated_Ah_same_mean_or_lower'],
                             x['treated_Wh']*q)
            self.assertLess(x['max_treated_Ah_same_mean_or_lower'],2)
        with self.assertRaises(ValueError):
            m.scenario(False,120,120,50,49)

    def test_chart_and_source(self):
        rows = list(m.bars())
        drop = rows[0]['residual_Na_ppm']-rows[2]['residual_Na_ppm']
        self.assertEqual(drop,rows[2]['decrease_vs_untreated_ppm'])
        self.assertTrue(8000<drop<8200)
        with self.assertRaises(ValueError):
            m.replay(Path(__file__))
        m.check()


if __name__ == '__main__':
    unittest.main()
