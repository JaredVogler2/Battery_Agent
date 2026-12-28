import os
import tempfile
import unittest
import audit
import extract


class Audit(unittest.TestCase):
    @unittest.skipUnless(os.getenv('F17_ALLOY_SOURCE'), 'optional three-paper source audit')
    def test_images(self):
        extract.siller(os.environ["F17_ALLOY_SOURCE"])
        for fn in (extract.abe,extract.ham):
            self.assertEqual(fn(os.environ['F17_ALLOY_SOURCE']),
                             (audit.ROOT/(fn.__name__+'_markers.csv')).read_text())

    @unittest.skipUnless(os.getenv('F17_ALLOY_GRANT'), 'optional patent scan')
    def test_grant(self):
        pairs = list(extract.patent_figure(os.environ['F17_ALLOY_GRANT']))
        for (x,q), row in zip(pairs, list(audit.load('../table1.csv'))[1:3], strict=True):
            self.assertAlmostEqual(x, row['alloy_mass_pct'], delta=.25)
            self.assertAlmostEqual(q, row['discharge_mAh_g'], delta=1)

    def test_feedback(self):
        rows = audit.abe()['abe_first']
        self.assertEqual(len(rows), 6)
        for r in rows:
            self.assertLess(abs(r['ICE_pct']-r['bar_pct']), .50)
            self.assertLess(abs(r['via_area_mAh_gA']/r['total_supplied_mAh_gA']-1), .007)
        self.assertGreater(rows[-1]['excess_floor_mAh'], .63)
        self.assertGreater(rows[-2]['excess_floor_mAh'], .25)
        self.assertGreater(rows[-1]['over_half_floor_mAh_gA'], 150)
        self.assertGreater(rows[-2]['over_half_floor_mAh_gA'], 50)
        self.assertLess(rows[-3]['demand_excess_mAh'], 0)
        for c in audit.abe()['abe_changes']:
            self.assertLess(c['adverse_discharge_minus_pre'], 0)

    def test_recalculate(self):
        rows = audit.abe()['abe_equation']
        self.assertLess(rows[0]['mismatch_low_mAh'], 0)
        self.assertGreater(rows[0]['mismatch_high_mAh'], 0)
        for a in rows[1:]:
            self.assertGreater(a['mismatch_low_mAh'], .029)
            self.assertLess(a['CE_low_pct'],72)
            self.assertGreater(a['CE_high_pct'],72)
            self.assertLess(a['CE_high_pct'],72.6)

    def test_conditional_transfer(self):
        tables = audit.patent()
        for a in tables['transfer']:
            self.assertLess(a['fixed_input_ham_delta'], 1)
            self.assertGreater(a['under_rounding'], 1.017)
            self.assertLess(a['fixed_input_early_concave_ceiling'],199)
        # Evaluate charge and atom sums independently for the two scenarios.
        molar_C = .7*6.94+.5*54.938+.2*58.693+.3*58.933+2*15.999
        unit = 96485.33212/(3.6*molar_C)
        for a in tables['varying_input']:
            x = .7-a['positive_input_mAh_gC']/unit
            self.assertGreater(x,0)
            self.assertLess(x+a['output_mAh_gC']/unit,1)
            self.assertAlmostEqual(a['preload_mAh_gC']+a['positive_input_mAh_gC'],
                                   a['output_mAh_gC']+a['loss_mAh_gC'])
            self.assertLess(a['stored_before_loss_mAh_gC'], a['Si_limit_mAh_gC'])

    def test_access(self):
        rows = list(audit.catholyte())
        self.assertEqual(len(rows),56)
        for a in rows:
            self.assertAlmostEqual(a['formal_LPS_g_per_g_SE'], (0.55+.887)/1.999,delta=.001)
            self.assertAlmostEqual(a['extra_stock']+a['residual_mAh_gC'],19)
            if a['control']=='step_positive':
                self.assertGreater(a['needed_share'],.87)
                self.assertAlmostEqual(a['scenario_mAh_gC'],17.0653,places=4)
                self.assertGreater(a['at_80pct_return_shortfall'],1.2)
            if a['control']=='step_tail_only':
                self.assertLess(a['scenario_mAh_gC'],.69)
            if a['control']=='CV_positive':
                self.assertGreater(a['full_access_shortfall'],5)

    def test_fixed_offset(self):
        volts = list(audit.voltages())
        for a,b in zip(volts[:4], volts[4:]):
            self.assertEqual(a['horizontal_error_pct'], b['horizontal_error_pct'])
            self.assertLess(a['high_shift_mV'], b['low_shift_mV'])
        for a in audit.ohmic():
            self.assertGreater(a['implied_floor_cm_50mV'], 40)
            self.assertEqual(2*a['implied_cm_50mV'], a['implied_cm_100mV'])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as t:
            audit.generate(t)
            for p in audit.Path(t).glob('*.csv'):
                self.assertEqual(p.read_text(), (audit.ROOT/p.name).read_text())


if __name__ == '__main__':
    unittest.main()
