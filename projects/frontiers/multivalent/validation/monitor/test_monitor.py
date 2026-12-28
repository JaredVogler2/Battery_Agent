"""Analytic counterexamples, source-free evidence checks and optional original-PDF replay."""
import csv
import os
from pathlib import Path
import unittest

import numpy as np

import monitor as m
import study
import inputs


def rows(name):
    with (study.HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Signals(unittest.TestCase):
    def test_resolution_and_gain(self):
        q,i,e,a = m.demo()
        baseline = (q,i,e,a)
        scaled = (q,7*i+1.3,e,8*a-.1)
        comparison = m.compare(baseline,scaled,(6555.,6565.),.02,.1)
        self.assertEqual(comparison['status'],'check_full_pattern')
        self.assertAlmostEqual(comparison['area_ratio'],1.)
        self.assertAlmostEqual(comparison['shift_eV'],0.,5)
        for amp,shift,status in [(2.1,0.,'departure'),(.5,0.,'departure'),
                                 (1.,1.,'departure'),(1.5,.5,'inconclusive')]:
            obs=m.compare(baseline,m.demo(amp,shift),(6555.,6565.),.03,.10)
            self.assertEqual(obs['status'],status)

    def test_input_quality_gate(self):
        r=m.demo()
        q,i,e,a=r
        broken=q.copy()
        broken[17]=np.nan
        for sample in [(broken,i,e,a),(q[::-1],i,e,a),(q[:-90],i[:-90],e,a),
                       (q[::50],i[::50],e,a),(q,np.ones_like(i),e,a),
                       (q,i,e,np.zeros_like(a)),(q,i,e),(q,i,e,a,3.)]:
            self.assertEqual(m.compare(r,sample,(6555.,6565.),.02,.1)['status'],'inconclusive')
        for value in (-1.,np.inf,np.nan,1.):
            with self.assertRaises(ValueError):
                m.veto(1.,.2,value,.1)

    def test_area_uncertainty_can_reverse_a_veto(self):
        self.assertEqual(m.veto(1.6,.05), 'departure')
        self.assertEqual(m.veto(1.6,.05,.03,.1), 'inconclusive')
        self.assertEqual(m.veto(1.,.58,.03,.1), 'inconclusive')
        self.assertEqual(m.veto(1.,.71,.03,.1), 'departure')

    def test_exact_triangle_and_offset(self):
        q=np.linspace(.9,1.4,101)
        y=3*q+2
        self.assertAlmostEqual(m.radial_mean(q,y),3*1.125+2)
        with self.assertRaises(ValueError):
            m.radial_mean(q,-y)
        d=m.fraction_bound(0,.005,.06853)
        self.assertLess(d,.074)
        with self.assertRaises(ValueError):
            m.fraction_bound(0.,0.,-.01)
        with self.assertRaises(ValueError):
            m.fraction_bound(-.03,.01,.2)

    def test_unknown_complex_phases(self):
        rng=np.random.default_rng(9012)
        x=np.linspace(.95,1.30,151)
        for _ in range(400):
            # Ensembles of absorbers with arbitrary FT phase on the shared R grid.
            ref,charged,returned = np.array([1.,.80,.75])[:,None]*np.exp(
                    1j*rng.uniform(-np.pi,np.pi,(3,len(x))))
            w=rng.dirichlet([2.,1.,1.])
            mixed=w[0]*ref+w[1]*charged+w[2]*returned
            err=.002
            deficit=1.-m.radial_mean(x,np.abs(mixed))+rng.uniform(-err,err)
            self.assertGreaterEqual(m.fraction_bound(deficit,err,.2)+1e-13,w[1]+w[2])
        # Exact equality is possible with co-phased components.
        self.assertAlmostEqual(m.fraction_bound(1-(.6+.4*.8),0.,.2),.4)
        # New, uncalibrated phases can mimic the reference exactly.
        wrong = .5*1.2 + .5*.8
        self.assertEqual(m.fraction_bound(1-wrong,0.,.2),0.)

    def test_mixture_against_direct_moments(self):
        x=np.linspace(-12,12,100001)
        p,c,d=(0.,1.),(1.,.7),(-.8,1.2)
        weight,width=study.cancellation(p,c,d)
        def density(z):
            return np.exp(-.5*((x-z[0])/z[1])**2)/z[1]
        mix=weight*density(c)+(1-weight)*density(d)
        self.assertAlmostEqual(x@mix/mix.sum(),0.,10)
        self.assertAlmostEqual(np.sqrt((x*x)@mix/mix.sum()),width,10)
        with self.assertRaises(ValueError):
            study.cancellation(p,c,c)

    def test_true_template_and_orthogonal_drift(self):
        p=np.array([1.,0.,0.])
        d=np.array([0.,1.,0.])
        y=.75*d+.25*p+np.array([0.,0.,.1])
        score,resid=study.projection(p,d,y)
        self.assertAlmostEqual(score,.75)
        self.assertGreater(resid,.1)


class SavedResults(unittest.TestCase):
    def test_derived_chart(self):
        from xml.etree.ElementTree import fromstring
        import plot
        svg=plot.render()
        fromstring(svg)
        self.assertEqual(svg,(study.HERE/'contrasts.svg').read_text())

    def test_empirical_controls(self):
        s=rows('signals')
        discharged=[r for r in s if r['state'].startswith('D')]
        self.assertEqual(len(discharged),5)
        for r in discharged:
            self.assertLess(abs(float(r['lower_shift_pct'])),.5)
            self.assertGreater(float(r['ratio_low']),1.5)
            self.assertLess(float(r['shift_high_eV']),-1.)
            self.assertEqual(r['stress'],'departure')
        for r in s:
            if r['state']=='recharge_after_D120':
                self.assertEqual(r['stress'],'check_full_pattern')
            if r['host']=='MgCrMnO4' and r['state']!='initial':
                self.assertEqual(r['nominal'],'departure')
                self.assertEqual(r['stress'],'inconclusive')

    def test_control_fails_on_other_host(self):
        r=next(r for r in rows('signals') if r['state']=='remagnesiated')
        self.assertLess(float(r['ratio_high']),1.15)
        self.assertLess(abs(float(r['upper_shift_pct'])),.5)
        self.assertLess(float(r['shift_eV']),-.5)

    def test_held_out_states(self):
        p={(r['held_out'],r['window']):float(r['projection']) for r in rows('projection')}
        for h in ('D120','recharge_after_D120'):
            self.assertLess(abs(p[h,'middle']-p[h,'Co_K']),.012)
        self.assertGreater(p['recharge_after_D120','lower'],.4)
        self.assertGreater(p['D120','middle']-p['D120','upper'],.15)

    def test_false_returns(self):
        for r in rows('alias'):
            if r['alias'] in ('lattice','measured_shape'):
                self.assertLess(max(abs(float(r[k])) for k in ('shift_min_eV','shift_max_eV')),.5)
        for r in rows('zoom'):
            self.assertLess(float(r['zoom_return_ratio']),1.5)
            self.assertGreater(float(r['alias_sd_over_reference']),1.1)
        grid=rows('separation')
        self.assertGreater(float(grid[2]['stressed_gap_pct']),6.8)
        self.assertLess(float(grid[4]['stressed_gap_pct']),0)
        self.assertLess(float(grid[-1]['nominal_gap_pct']),0)

    def test_operando_false_alarms(self):
        r=rows('operando')
        self.assertEqual(len(r),9)
        self.assertEqual(sum(float(s['baseline_max_pct'])>5 for s in r),8)
        self.assertLess(max(abs(float(s['trigger_pct'])) for s in r),3.)
        self.assertGreater(min(float(s['minimum_near33_pct']) for s in r),6.)


@unittest.skipUnless(os.environ.get('F18_MONITOR_SOURCE'),'set F18_MONITOR_SOURCE to a PDF cache')
class Replay(unittest.TestCase):
    def test_verify(self):
        study.check(study.extract(Path(os.environ['F18_MONITOR_SOURCE'])))

    def test_operational_screen_on_published_curves(self):
        runs,images=inputs.documents(Path(os.environ['F18_MONITOR_SOURCE']))
        runs['MgCrMnO4']=inputs.kwon(images)
        for key,series in runs.items():
            for name, scan in series.items():
                # Sparse graphic paths require explicit interpolation before feeding the instrument.
                def resample(s):
                    x,y,e,v=s
                    q=np.linspace(2.35,3.25,901)
                    return q,np.interp(q,x,y),e,v
                output=m.compare(resample(series['initial']),resample(scan),inputs.ENERGY[key],.03,.1)
                ref=next(r for r in rows('signals') if r['host']==key and r['state']==name)
                self.assertEqual(output['status'],ref['stress'])
                self.assertAlmostEqual(output['area_ratio'],float(ref['normalized_ratio']),delta=.07)


if __name__=='__main__':
    unittest.main()
