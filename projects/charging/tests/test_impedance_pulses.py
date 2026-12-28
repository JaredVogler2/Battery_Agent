"""Synthetic pulse checks and optional public-source reconstruction."""
import csv
from pathlib import Path
import os
import sys
import unittest
from fractions import Fraction as Q
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import impedance_pulses as pulse
import impedance_step as step
import pulse_kinetics as kinetics


class Extraction(unittest.TestCase):
    def waveform(self):
        t = np.arange(9000)*.2
        i = np.zeros_like(t)
        q = i.copy()
        i[10:760] = -.12
        i[900:1650] = .12
        i[3000:8500] = -1.2
        q[3000:8500] = (np.arange(5500)+1)*1.2*.2/3600000
        v = 3.2+.05*i
        return t/3600000,v,i,q

    def test_labels_and_offset(self):
        data = pulse.pulses(*self.waveform())
        self.assertEqual(len(data),7)
        for (kind,ms),rows in data.items():
            self.assertEqual(len(rows),1)
            r = rows[0]
            self.assertAlmostEqual(r['z'],50)
            if kind=='large':
                self.assertAlmostEqual(r['counter'],50)
                self.assertAlmostEqual(r['offset'],.2)
            else:
                self.assertIsNone(r['counter'])
        self.assertAlmostEqual(data['large',100][0]['shape']['lo']['suffix'],1.2)

    def test_current_and_counter_rejections(self):
        t,v,i,q = self.waveform()
        q *= 10
        self.assertIsNone(pulse.pulses(t,v,i,q)['large',100][0]['counter'])
        i[3040:3060] = -1.
        self.assertNotIn(('large',10),pulse.pulses(t,v,i,q))
        i[3000:8500] *= 2
        self.assertNotIn(('large',100),pulse.pulses(t,v,i,q))

    def test_no_training_leakage(self):
        def case(cell,z):
            return dict(model='CY',cell=cell,n=1,kind='small',ms=100,
                        z=z,f=np.array([100,1]),x=np.array([2,7]),
                        angular=7,inverse=2,khz=2,six=3)
        run = pulse.scores([case('Z',2),case('A',6),case('B',2)])
        self.assertEqual([r['trained_Hz'] for r in run],[1]*3)
        held = next(r for r in pulse.aggregated(run)
                    if r['model']=='all' and r['split']=='held')
        self.assertEqual(held['cells'],2)
        self.assertEqual(held['trained'],5)
        self.assertEqual(held['six'],1)

    def test_mixture_and_inductance(self):
        f = np.geomspace(1e4,.001,101)
        scale = 1j*2*np.pi*f
        rates = np.geomspace(1.e-5,1.e5,17)
        masses = np.linspace(.2,1.2,len(rates))
        z = 1.5+.08/scale+sum(w/(scale+k) for k,w in zip(rates,masses))
        for ms in step.TIMES:
            t = ms/1000
            response = 1.5+.08*t+np.sum(masses*(-np.expm1(-rates*t))/rates)
            approx,err,hz = step.estimate(f,z.real,z.imag,ms)
            self.assertLess(abs(approx-response),err*response)
            perturbed,_,_ = step.estimate(f,z.real,(z+2.4*scale).imag,ms)
            self.assertAlmostEqual(approx,perturbed,places=10)

    def test_challenged_kernel(self):
        u = [Q(str(v)) for v in step.TARGETS]
        _,weights = step.propose(u,2.49999)
        a,b = step.rationalize(u,weights)
        with self.assertRaises(ArithmeticError):
            step.certificate(u,a,b,Q(1,10**7))
        with self.assertRaises(ValueError):
            step.certificate(u,a,[v/2 for v in b],Q(1,100))
        with self.assertRaises(ValueError):
            step.closest([.1,1],100)
        with self.assertRaises(ValueError):
            step.nonnegative([])

    def test_published_certificates(self):
        with (pulse.OUT/'impedance_pulses_rules.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),12)
        for r in rows:
            u = [step.TWOPI*Q(int(r['ms']),1000)*Q(k) for k in r['hz'].split()]
            a,b = [list(map(Q,r[k].split())) for k in ('real','negative_imag')]
            d = Q(r['fraction_bound'])
            self.assertLessEqual(d,Q(18,10000))
            self.assertEqual(list(step.certificate(u,a,b,d)),list(map(int,r['proof_leaves'].split())))

    @unittest.skipUnless(os.getenv('REHM_GEIS'),'optional GEIS_RDC files')
    def test_public_replay(self):
        raw = pulse.inputs(Path(os.environ['REHM_GEIS']))
        rows,curves,keys,_ = raw
        self.assertEqual((len(curves),len(keys),len(set(curves)&keys)),(658,659,658))
        primary = [r for r in rows if r['ms']==100 and r['kind']=='small' and r['T']>0]
        self.assertEqual(len(primary),592)
        self.assertTrue(all(r['n']==11 for r in primary))
        self.assertEqual(sum(r['six']>r['z'] for r in primary),577)
        for r in primary:
            self.assertAlmostEqual(r['sample_z'],r['z'])
        pulse.verify(pulse.calculations(*raw))
        kinetics.verify(rows)


if __name__=='__main__':
    unittest.main()
