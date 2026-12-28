"""Core checks require the standard library only."""
import cmath
from itertools import product
import math
import os
from pathlib import Path
import unittest

import defect
import diffraction as xrd
import spectroscopy as xas
import study
import twin
from util import ROOT,read,check,digest


class Conservation(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(defect.F,dict(Li=1.204,Mn=.54,Ni=.132,Co=.135,W=0))
        self.assertEqual(defect.P,dict(Li=1.175,Mn=.54,Ni=.14,Co=.135,W=.0125))
        self.assertEqual(defect.C,dict(Li=1.196,Mn=.54,Ni=.142,Co=.136,W=.0171))

    def test_renormalize(self):
        # Derive remaining Li per original host and then scale to Mn=.54.
        a=.0125*.54/(.54+.0125)
        predicted=(1.204-2*a)*.54/(.54-a)
        q=[r for r in defect.pure() if r['target']=='washed' and
           r['host_fraction']==1 and r['vacancy_share']==1][0]
        self.assertAlmostEqual(predicted,q['Li_calc'])
        self.assertGreater(q['extra_Li_loss'],.0318)
        self.assertGreater(q['Ni_gap'],.0049)

    def test_switch(self):
        for stage in [defect.P,defect.C]:
            for name in defect.SITES:
                for g in [0.,.5,1.]:
                    for rounded in [0,1]:
                        r=next(c for c in read('thresholds.csv') if
                               c['target']==('washed' if stage==defect.P else 'coated') and
                               c['host_sites']==name and float(c['vacancy_share'])==g and
                               int(c['rounding'])==rounded)
                        eps=float(r['minimum_ratio_error'])
                        self.assertIsNone(defect.allowed(stage,name,g,eps-1e-6,rounded))
                        self.assertIsNotNone(defect.allowed(stage,name,g,eps+1e-6,rounded))
        self.assertIsNotNone(defect.allowed(defect.P,'Mn',1.,.02))
        self.assertIsNone(defect.allowed(defect.P,'Mn',0.,.02))
        # At zero vacancy share all observed W must enter the host.
        lo,hi=defect.allowed(defect.P,'Mn',0.,.03)
        self.assertAlmostEqual(lo,.0125*.97)
        self.assertAlmostEqual(hi,.0125*1.03)

    def test_pure_Mn_criterion(self):
        # Verify exactly which assay constraint binds at the two thresholds.
        a=defect.minimum(defect.P,'Mn',1.)
        self.assertAlmostEqual(.132*(1+a)*(1+.0125*(1+a)/.54),.14*(1-a))
        b=defect.minimum(defect.P,'Mn',0.)
        self.assertAlmostEqual(1.204*(1-b)*(1+.0125*(1-b)/.54),1.175*(1+b))
        with self.assertRaises(ValueError):
            defect.allowed(defect.P,'Mn',1.2,.01)


class Witness(unittest.TestCase):
    def test_complete_stoichiometry(self):
        for w in twin.witness_rows():
            Li,Mn,Co,Ni,W,O=[w['host_'+k] for k in ['Li','Mn','Co','Ni','W','O']]
            x,z,s=w['x'],w['spinel_units'],w['salt']
            e=w['host_MnIII']
            self.assertTrue(-1e-9<=x<=1+1e-9)
            self.assertAlmostEqual(Mn+2*z,.54)
            self.assertAlmostEqual(Li+z*x+2*s,1.175)
            self.assertAlmostEqual(W+s,.0125)
            self.assertAlmostEqual(O+4*z+4*s,w['O_total'])
            self.assertAlmostEqual(e+x*z,w['all_MnIII'])
            self.assertAlmostEqual(Li+6*W+4*Mn-e+2*Ni+3*Co,2*O)
            self.assertAlmostEqual(Li+W+Mn+Ni+Co+w['host_vacancies'],O)
            self.assertAlmostEqual(w['host_vacancies']+e,2*W)
            self.assertAlmostEqual(4-(x*z+e)/(Mn+2*z),w['mean_Mn'])

    def test_same_parent(self):
        a,b,c=[v for v in twin.witness_rows() if v['W_salt_share']==.5]
        for key in ['all_MnIII','total_g','O_total','host_O','host_Mn','spinel_units','salt']:
            self.assertAlmostEqual(a[key],c[key])
        self.assertAlmostEqual(a['host_Li']+a['host_vacancies'],c['host_Li'])
        self.assertAlmostEqual(b['host_MnIII'],.00625)
        self.assertAlmostEqual(c['host_vacancies'],0.)
        self.assertAlmostEqual(a['x']-c['x'],.0125/.016875)
        self.assertAlmostEqual(a['mean_Mn_spinel']-c['mean_Mn_spinel'],-.0125/.03375)
        self.assertGreater(a['spinel_Li_mg_per_g']-c['spinel_Li_mg_per_g'],.97)
        # The common neutral layered parent replaces W by Mn and fills all vacancies.
        self.assertAlmostEqual(c['host_Li']+4*(c['host_Mn']+c['host_W'])+
                               3*c['host_Co']+2*c['host_Ni'],2*c['host_O'])

    def test_sharp_salt_condition(self):
        p=defect.P
        s=twin.minimum_salt(p)
        self.assertAlmostEqual(s/p['W'],.35)
        low,high=twin.range_r(p,s)
        self.assertAlmostEqual(low,high)
        self.assertAlmostEqual(twin.witness(p,s,low,0.)['x'],1.)
        self.assertAlmostEqual(twin.witness(p,s,low,low)['x'],0.)
        low,high=twin.range_r(p,s-1e-4)
        self.assertGreater(low,high)
        with self.assertRaises(ValueError):
            twin.witness(p,s-1e-4,low,0.)
        self.assertAlmostEqual(twin.free(p),.045)

    def test_bench(self):
        a=list(twin.sensitivity())
        self.assertLess(a[0]['upper'],0.)
        self.assertGreater(a[1]['upper'],0.)
        self.assertGreater(a[8]['lower'],0.)
        self.assertLess(a[9]['lower'],0.)
        self.assertAlmostEqual(a[0]['radius'],.005*.54+.0015+.00025+.001)


class Geometry(unittest.TestCase):
    def test_centering(self):
        for h in product(range(-3,4),repeat=3):
            target=4 if len({z%2 for z in h})==1 else 0
            self.assertEqual(xrd.fsum(h),target)
        self.assertEqual(xrd.fsum((-1,1,2)),0)
        self.assertAlmostEqual(xrd.spacing(19.03),4.66341748)
        self.assertAlmostEqual(xrd.angle(xrd.spacing(19.03)),19.03)
        self.assertGreater(xrd.spacing(19.03)*math.sqrt(6),11.4)

    def test_cif_orbits(self):
        for code in range(1514072,1514076):
            entries=[r for r in read('sites.csv') if r['cod']==str(code)]
            self.assertEqual(len(entries),56)
            for site,n in [('Li1',8),('Mn1',16),('O1',32)]:
                xyz={tuple(float(p[k]) for k in 'xyz') for p in entries if p['site']==site}
                self.assertEqual(len(xyz),n)
                f=sum(cmath.exp(math.tau*1j*(-x+y+2*z)) for x,y,z in xyz)
                self.assertAlmostEqual(abs(f),0.)
            self.assertAlmostEqual(xrd.structure(entries,(2,2,0))['Mn1'],0.)
            self.assertAlmostEqual(xrd.structure(entries,(1,1,1))['Mn1'],8.)

    def test_shoulder(self):
        yb,yw=xrd.s3()
        self.assertAlmostEqual(yw['shoulder_local_max'],19.03,places=2)
        self.assertGreater(yw['shoulder_height_over_chord_px'],8.)
        self.assertLess(yb['shoulder_height_over_chord_px'],0.)
        self.assertLess(abs(yb['residual']-yw['residual']),.002)
        self.assertTrue(all(abs(r['correction_to_match_S3'])>.02 for r in xrd.shells()))
        m=list(xrd.links())
        self.assertLess(m[3]['R_distance'],.03)
        self.assertGreater(m[2]['R_distance'],5)

    def test_standards(self):
        self.assertAlmostEqual(xrd.lattice(1514010),xrd.lattice(1514013))
        self.assertLess(xrd.interpolate(.55),xrd.interpolate(.95))
        with self.assertRaises(ValueError):
            xrd.interpolate(.09)
        rows=list(xrd.competing())
        self.assertLess(rows[0]['strain_for_match'],-.015)
        self.assertGreater(rows[-2]['strain_for_match'],0.)
        for r in twin.site_signal():
            a=r['W_share_on_3b']
            obs=((1-a)+a*cmath.exp(3j*math.pi))/((1-a)+a*cmath.exp(6j*math.pi))
            self.assertAlmostEqual(r['signed_ratio'],obs.real)


class Readout(unittest.TestCase):
    def test_peak(self):
        self.assertAlmostEqual(xas.quadratic([(j,3+(j-5.25)**2) for j in range(12)]),5.25)
        r=list(xas.comparison())
        self.assertAlmostEqual(r[0]['Y_delta'],0.)
        self.assertAlmostEqual(round(r[0]['W_eV'],1),6558.6)
        self.assertLess(r[-1]['Y_delta'],-.1)
        self.assertLess(r[0]['K_delta'],0.)
        stress=list(xas.sensitivity())
        self.assertAlmostEqual(stress[0]['displacement_eV']*2.88,stress[3]['displacement_eV'])
        self.assertLess(abs(stress[0]['displacement_px']),1.)
        self.assertLess(abs(stress[1]['displacement_px']),.5)

    def test_raster(self):
        for v in xas.mapping():
            if v['elem']=='W':
                self.assertGreater(v['core_diff_min'],0.)
                self.assertGreater(v['outside_share'],.4)

    def test_sources_local(self):
        for r in read('sources.csv'):
            if r['file'].startswith('..'):
                self.assertEqual(r['sha256'],digest(ROOT/r['file']))

    def test_tables(self):
        check(study.outputs())

    @unittest.skipUnless(os.getenv('F19_IONS'),'optional external cache')
    def test_replay(self):
        from replay import sources
        check(sources(Path(os.environ['F19_IONS'])))


if __name__=='__main__':
    unittest.main()
