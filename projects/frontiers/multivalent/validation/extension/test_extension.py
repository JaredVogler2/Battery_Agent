"""Offline consistency and physical tests. F18_SOURCE=1 adds PDF checks."""

from itertools import product
import os
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extension as e
import chart


class Extension(unittest.TestCase):
    def test_tables(self):
        for name,rows in e.outputs().items():
            self.assertEqual(e.render(rows),(e.ROOT/(name+'.csv')).read_text())
        graph=chart.svg()
        ElementTree.fromstring(graph)
        self.assertEqual(graph,(e.ROOT/'sites.svg').read_text())

    def test_measured_shift(self):
        self.assertEqual(len(e.P),106)
        self.assertEqual(len(list(e.compare_scans())),92)
        self.assertTrue(np.all(np.diff(e.P['hour'])>0))
        np.testing.assert_allclose(e.P[e.SCAN], (e.P['left_px']+e.P['right_px'])/2)
        err=np.array([row['difference_deg'] for row in e.compare_scans()])
        self.assertAlmostEqual(np.sqrt(np.mean(err**2)),.006759,places=6)
        self.assertAlmostEqual(e.reversal(),29.781949)
        sub=e.P[e.P['hour']>=25.]
        ref=np.median(e.P[e.SCAN][:3])
        self.assertTrue((sub[e.SCAN][sub['hour']<e.reversal()]>ref).all())
        self.assertLessEqual(e.P[e.SCAN][e.P['hour']==e.reversal()][0],ref)
        for a in (8.35,8.38,8.41):
            self.assertAlmostEqual(2*a/np.sqrt(32)*np.sin(np.radians(e.bragg(a)/2)),
                                   e.PUB['wavelength_A'])

    def test_site_alias(self):
        chosen = [x for x in e.state_records() if x['refinement']=='figure4'
                  and x['hour'] in (e.reversal(),33.)]
        early,late = chosen
        self.assertLess(abs(early['sum_Mg_star']-late['sum_Mg_star']),.001)
        self.assertGreater(early['a']-late['a'],.075)
        self.assertGreater(late['c']-early['c'],.075)
        for row in e.location_sensitivity():
            if row['statistic']=='max_abs_ac' and row['hour']==33:
                self.assertGreater(row['min_change'],.08)
            if row['statistic']=='sum' and row['hour']==33:
                self.assertLess(max(abs(row['min_change']),abs(row['max_change'])),.018)
        self.assertLess(e.sites('free',e.reversal()).sum()-e.sites('free',0).sum(),-.04)

    def test_budget(self):
        self.assertAlmostEqual(e.Q_MG,274.56,places=1)
        total=0
        for row in e.budgets():
            if row['start_h']>=25 and row['stop_h']<=42.5 and row['model']=='all_sites':
                self.assertFalse(row['within_10pct'])
                if row['start_h']==e.reversal():
                    self.assertLess(row['fraction'],.10)
                if row['refinement']=='figure4' and row['stop_h']-row['start_h']<17.5:
                    total+=row['electrical_mAh_g']
        self.assertAlmostEqual(total,245.)
        self.assertLess(e.voltage_return(0.),e.reversal())
        self.assertGreater(e.voltage_return(.4)-e.voltage_return(-.4),2.8)

    def test_mixture_by_numerical_quadrature(self):
        angles = np.linspace(-.3,.3,6001)
        for row in e.mixture():
            width = row['base_gaussian_width_deg']
            curve=0.
            for key in ('low','high','pristine'):
                center=row.get(key+'_shift_deg',0.)
                curve=curve+row[key+'_area_share']*np.exp(-4*np.log(2)*((angles-center)/width)**2)
            self.assertAlmostEqual(np.average(angles,weights=curve),0.)
            self.assertAlmostEqual(np.average(angles**2,weights=curve)*8*np.log(2),
                                   row['equivalent_width_deg']**2)
        self.assertTrue(all(k['detectable_at_15pct'] for k in e.mixture() if k['outside_intensity']==1))
        self.assertFalse(any(k['detectable_at_15pct'] for k in e.mixture() if k['outside_intensity']==.25))

    def test_symmetric_wing_positions(self):
        first=next(e.mixture())
        for row in e.wing_aliases():
            for x in (-row['wing_offset_deg'],row['wing_offset_deg']):
                a=row['high_area_share']
                w=row['base_width_deg']
                value=sum(v*np.exp(-4*np.log(2)*((x-first[k+'_shift_deg'])/w)**2)
                          for k,v in [('high',a),('low',1-a)])
                self.assertAlmostEqual(value,row['level'])
            self.assertGreater(row['fractional_width_gain'],.41)

    def test_phase_purity_limit(self):
        for row in e.width_budget():
            u=row['center_error_deg']
            g=row['exclusion_deg']
            gain=row['max_width_gain_90pct']
            if gain=='':
                self.assertGreater(u*u,.1*g*g)
            else:
                v=row['reference_width_deg']**2/(8*np.log(2))
                self.assertAlmostEqual(u*u+v*((1+gain)**2-1), .1*g*g)
                self.assertLess(gain,.06)

    def test_mass_and_neutron(self):
        # Every MgCl pair has exactly the mass of Mg metal + neutral MgCl2.
        self.assertAlmostEqual(2*(24.305+35.45),24.305+(24.305+2*35.45))
        self.assertGreater(list(e.mass_trap())[1]['apparent_MgCl_fraction'],.15)
        mat = np.array([[1.,2.],[1.,-3.73/5.375]])
        for row in e.neutron():
            delta=[row['XRD_error_Mg_units'],row['ND_error_Mg_units']]
            worst=np.max([abs(np.linalg.solve(mat,np.array(s)*delta))
                          for s in product((-1,1),repeat=2)], axis=0)
            np.testing.assert_allclose(worst,[row['Mg_bound'],row['Mn_bound']])

    @unittest.skipUnless(os.getenv('F18_SOURCE')=='1','F18_SOURCE=1 fetches original PDFs')
    def test_replay(self):
        from source import check
        self.assertEqual(check(),6)


if __name__=='__main__':
    unittest.main()
