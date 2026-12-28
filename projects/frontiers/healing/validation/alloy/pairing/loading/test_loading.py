"""Offline checks. Supply F17_LOADING_SOURCE to re-read the primary files."""
import os
from pathlib import Path
import unittest

import loading as l


class LoadingTests(unittest.TestCase):
    def setUp(self):
        self.src=l.observed()

    def test_tables(self):
        for name,text in l.outputs().items():
            self.assertEqual((l.HERE/name).read_text(),text)

    def test_recipe_and_axes(self):
        y=self.src['Ying']
        self.assertAlmostEqual(l.P/l.AP,19.9584)
        self.assertAlmostEqual(l.SEPS,.66)
        self.assertAlmostEqual(300*.99*7/11,189.)
        self.assertTrue(.57 < (28.085/7/6.94) < .59)
        self.assertLess(abs(125.2/225.9*1000-.6*l.POS),.2)
        self.assertGreater(abs(125.2/225.9*1000-l.P),5)
        first=y['E1']['results'][0]
        self.assertLess(abs(first['Q_mAh']-125.2),.4)
        self.assertLess(abs(first['Q_mAh']/y['first_charge_mAh']-.899),.004)
        self.assertLess(abs(y['F5']['results'][0]['Q_mAh']/l.P*1000-158.4),1)
        self.assertAlmostEqual(y['S29_mAh']['100']/y['S29_mAh']['1'],.6,delta=.005)

    def test_energy_consistent(self):
        for k in l.RATE:
            r=self.src['Ying'][k]
            self.assertLess(r['max_repair_px'],5.)
            self.assertLess(r['max_internal_gap_px'],6)
            for a in r['results']:
                self.assertLess(a['Q_low'],a['Q_mAh'])
                self.assertLess(a['Q_mAh'],a['Q_high'])
                self.assertLess(a['E_low'],a['E_mWh'])
                self.assertLess(a['E_mWh'],a['E_high'])
                self.assertTrue(a['stop_V']<a['E_mWh']/a['Q_mAh']<4.4)
            # Energy between adjacent voltage cutoffs must lie between
            # the two cutoff prices times the capacity removed.
            for a,b in zip(r['results'],r['results'][1:]):
                v=(a['E_mWh']-b['E_mWh'])/(a['Q_mAh']-b['Q_mAh'])
                self.assertTrue(a['stop_V']<v<b['stop_V'])

    def test_rate_and_cycle_exclusions(self):
        rows=list(l.pouch(self.src['Ying']))
        self.assertLess(.9*rows[0]['films_only_upper_Wh_kg'],300)
        for row in rows:
            if row['rate_C']>=.2 or row['stop_V']==3:
                self.assertLess(row['films_only_upper_Wh_kg'],300)
        for row in l.life(self.src['Ying']):
            if row['cycle']=='max_26_100' or int(row['cycle'])>=15:
                self.assertLess(row['films_upper_Wh_kg'],300)
        for row in l.survival(self.src):
            self.assertLess(row['ratio_upper'],.75)
            self.assertGreater(row['Al_dry_required_ratio'],.92)

    def test_hu_closed_charge(self):
        for row in l.controls(self.src):
            d=self.src['Hu'][row['trace']]
            self.assertLess(abs(row['curve_return_mAh_cm2']-d['table_output_mAh_cm2']),.002)
            self.assertLess(abs(row['source_input_mAh_cm2']-
                d['charge_mAh_g']*row['source_load_mg_cm2']/1000),.002)
            self.assertGreater(row['curve_return_mAh_cm2'],4.2)
            self.assertLess(row['return_at_Wang_input_mAh_cm2'],3.8)
            self.assertAlmostEqual(row['load_at_Wang_input_mg_cm2']*d['charge_mAh_g']/1000,
                                   8*93/195,places=7)
            self.assertLess(row['max_Wh_kg_zero_neg'],288.)
            for c in d['match']:
                self.assertLessEqual(c['E_pos_mWh_cm2'],row['cathode_E_mWh_cm2']+.00001)
                self.assertGreater(c['E_neg_mWh_cm2'],0)

    def test_invert_budget(self):
        self.assertIsNone(l.budget(.1,3.,.4,1.)['min_fraction'])
        with self.assertRaises(ValueError):
            l.budget(10,3,4,1.01)
        for row in l.design():
            p=row['matched_mg_cm2']
            w=row['active_fraction']
            e=row['model_E_mWh_cm2']
            r=l.support('Wang')
            f=l.budget(e,p,r,w)['min_fraction']
            self.assertAlmostEqual(l.budget(e,p,r,f)['Wh_kg'],300)
            self.assertAlmostEqual(l.budget(row['required_E_mWh_cm2'],p,r,w)['Wh_kg'],300)
            self.assertAlmostEqual(l.budget(e,p,l.support('Wang',row['max_sheet_mg_cm2']),w)['Wh_kg'],300)
            self.assertAlmostEqual(f+.01+.99*.03+row['max_LIC_fraction_at_3p28'],1.)
            self.assertAlmostEqual(f,.76336 if row['stop_V']==2. else .81614,delta=.00001)
        self.assertAlmostEqual(l.budget(13.1349775,22.3451959,l.support('Wang'),l.FDRY)['Wh_kg'],
                               308.866,delta=.001)

    def test_source_replay(self):
        if not os.getenv('F17_LOADING_SOURCE'):
            self.skipTest('optional primary-file replay')
        import sources as s
        import numpy as np
        folder=Path(os.environ['F17_LOADING_SOURCE'])
        self.assertEqual((l.HERE/'observed.json').read_text(),s.encode(s.extract(folder)))
        # Independently integrate voltage against capacity with sparse vertical
        # slices. Split the two grey strokes at their crossing in Fig 5E.
        a=s.image(folder/'w.pdf',9,(3602,4060))[2700:,:]
        pts=[(0.,4.30)]
        for x in [*range(300,1251,50),1275,1300,1325,1350]:
            y=np.flatnonzero(np.max(abs(a[:1177,x]-79),axis=1)<25)
            y=y[(y>390)&(y<(930 if x<1300 else 1177))]
            runs=[r for r in np.split(y,np.flatnonzero(np.diff(y)>1)+1) if len(r)>1]
            mid=np.median(runs[0] if x<345 else runs[-1])
            pts.append(((x-227)*150/1354,1.5+3*(1181-mid)/943))
        q,v=np.array(pts+[(125.2,1.5)]).T
        self.assertTrue(np.all(np.diff(v)<0))
        for row in self.src['Ying']['E1']['results']:
            end=np.interp(row['stop_V'],v[::-1],q[::-1])
            keep=q<end
            e=np.trapezoid(np.r_[v[keep],row['stop_V']],np.r_[q[keep],end])
            self.assertTrue(row['E_low']<e<row['E_high'])
            self.assertLess(abs(e-row['E_mWh']),2.0)
        q,ep,en=s.integrate(np.array([0.,2.]),np.array([4.,2.]),
                            np.array([0.,1.,2.]),np.array([.5,.5,.5]),2.)
        self.assertAlmostEqual(q,1.5)
        self.assertAlmostEqual(ep-en,1.5*(3.5+2.)/2)


if __name__=='__main__':
    unittest.main()
