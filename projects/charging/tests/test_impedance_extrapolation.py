"""C85–86. Exact synthetic checks, independent spectral LPs and optional source."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt
import os
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import impedance_extrapolation as ex


def evaluate(f, R, L, D, modes):
    x = R+sum(w*t/(t*t+f*f) for t,w in modes)
    y = L*f-D/f-sum(w*f/(t*t+f*f) for t,w in modes)
    return x,y


def connection(cert,m):
    """Recover the positive nodes and weights from their first two moments."""
    m,v = float(m),float(cert.v)
    if not cert.S:
        return [(m,1.)]
    S,P = float(cert.S),float(cert.P)
    y = (S+sqrt(S*S-4*P))/2
    x = P/y
    if abs(y-x)<1e-12:
        return [(1.,m),(0.,1-m)]
    b,c = (m*y-v)/(x*(y-x)), (v-m*x)/(y*(y-x))
    return [(0.,1-b-c),(x,b),(y,c)]


class Exact(unittest.TestCase):
    def test_moment_and_inductance_conventions(self):
        for L in (Q(0), Q(1), Q(10**12)):
            f,g,h = Q(1),Q(3),Q(10)
            modes = [(Q(0),Q(2)),(Q(4),Q(7)),(Q(50),Q(123))]
            a,b,c = [evaluate(u, Q(6), L, Q(0), modes) for u in (f,g,h)]
            z = ex.moments(f,g,h,*a,*b)
            nu = [(t/h,(w/h)/((t*t/h**2+z.a)*(t*t/h**2+z.b))) for t,w in modes]
            exact = [sum(w*t**i for t,w in nu) for i in range(4)]
            self.assertEqual((z.q,z.p,z.l+h*L,z.k-6),tuple(exact))
            fit = ex.predict(z)
            self.assertLessEqual(fit.lower,c[0])
            self.assertGreaterEqual(fit.attainable,c[0])

    def test_constant_and_infeasible_inputs(self):
        z = ex.moments(1,3,10,4,0,4,0)
        self.assertEqual(ex.predict(z).upper,4)
        self.assertEqual(ex.predict(z).lower,4)
        for q,p,l,k in [(0,1,0,20),(1,2,1,7),(1,2,5,9),(1,0,1,5),
                        (-1,0,0,10),(1,1,0,-3),(1,-1,0,4)]:
            z = ex.Moments(Q(1,10), Q(3,10), *map(Q,(q,p,l,k)))
            self.assertIsNone(ex.predict(z))
            self.assertGreater(z.tolerance(ex.tests(z,None)[0]),0)

    def test_all_extremizers(self):
        for m,l,k,label in [(Q(1,2),0,1,"point"),(2,2,8,"forced"), (3,0,50,"two"),
                            (1,2,9,"two"), (1,2,5,"with_zero"),
                            (Q(1,2),Q(1,2),Q(1,2),"with_zero")]:
            cert = ex.maximum_h(m,l,k)
            self.assertEqual(cert.kind,label)
            atoms = connection(cert,m)
            self.assertGreaterEqual(min(w for _,w in atoms),-1e-10)
            self.assertAlmostEqual(sum(w for _,w in atoms),1.)
            self.assertAlmostEqual(sum(w*x for x,w in atoms),float(m))
            self.assertAlmostEqual(sum(w*x*x for x,w in atoms),float(cert.v))
            self.assertLessEqual(sum(w*x**3 for x,w in atoms),float(k)+1e-10)
            self.assertAlmostEqual(sum(w*x/(1+x*x) for x,w in atoms),float(cert.primal))
            self.assertLessEqual(cert.primal,cert.dual(Q(m),Q(l),Q(k)))
            self.assertLessEqual(cert.dual(Q(m),Q(l),Q(k))-cert.primal,ex.PRECISION)
            self.assertLessEqual(cert.coeff[2],0)
            self.assertGreaterEqual(cert.coeff[3],0)
            for z in map(Q,("0",".02",".2","1","2","3","9","500")):
                self.assertGreaterEqual(sum(c*z**i for i,c in enumerate(cert.coeff)),z/(1+z*z))

    def test_grid_free_lower_endpoint(self):
        # Build the attaining measure with one positive rate and an atom at zero.
        z = ex.Moments(Q(1,5),Q(2,5),Q(4),Q(3),Q(2),Q(27))
        x = Q(3)
        masses = [(x,z.p/x),(Q(0),z.q-z.p/x)]
        modes = [(t,w*(t*t+z.a)*(t*t+z.b)) for t,w in masses]
        data = [evaluate(f,Q(0),x*z.p-z.l,Q(0),modes) for f in (z.u,z.v,Q(1))]
        self.assertEqual(ex.moments(z.u,z.v,1,*data[0],*data[1]),z)
        self.assertEqual(ex.predict(z).lower,data[2][0])

    def test_random_observations_and_box_radii(self):
        rand = Random(85)
        f,g,F = Q(1),Q(4),Q(10)
        eps = Q(1,10)
        for _ in range(32):
            modes = [(Q(rand.randrange(1,100),4), Q(rand.randrange(1,300))) for _ in range(5)]
            z0 = [evaluate(freq,Q(1),Q(3),Q(1),modes) for freq in (f,g,F)]
            x,y,w,v,t = (*z0[0],*z0[1],z0[2][0])
            for _ in range(3):
                a,b,c,d,e = [rand.choice((-eps,eps)) for _ in range(5)]
                z = ex.moments(f,g,F,x+a,y+b,w+c,v+d)
                inputs,output = ex.tests(z,ex.predict(z))
                self.assertLessEqual(z.tolerance(inputs),eps)
                self.assertLessEqual(z.tolerance(output,t+e),eps)
                self.assertLessEqual(ex.lower_box(z,eps),t)

    def test_joint_norm_and_no_target_imaginary(self):
        z = ex.moments(1,4,10,5,-6,3,-3)
        form = (Q(1),Q(2),Q(-3),Q(-1),Q(4))
        def linear(values):
            m = ex.moments(1,4,10,*values[:4])
            return m.q+2*m.p-3*m.l-m.k+4*(m.second-values[4])/(1-m.b)
        self.assertEqual(max(linear(p) for p in product([-1,1],repeat=5)),z.weight(*form))
        a = ex.evaluate([10,3,1],[.002,.003,.004],[None,-.002,-.003],10)
        self.assertEqual(a, ex.evaluate([10,3,1],[.002,.003,.004],[1e99,-.002,-.003],10))
        self.assertIsNone(ex.select([10,5,1],10))


@unittest.skipUnless(os.getenv("REHM_GEIS"),"set REHM_GEIS for source and independent LP")
class Replay(unittest.TestCase):
    def test_original_spectral_lp(self):
        # Solve directly for R,L,D and a nonnegative frequency grid, without moments.
        import numpy as np
        from scipy.optimize import linprog
        for m,l,k in ((.5,.2,1.),(1.,2.,9.),(1.,2.,5.),(3.,0.,50.)):
            z = ex.Moments(Q(1,10),Q(3,10),Q(1),Q(m),Q(l),Q(k))
            tau = np.geomspace(1e-3,1e3,5000)
            f = np.array([.1,.3,1.])
            M = np.column_stack((np.ones(3),1j*f,1/(1j*f),1/(tau+1j*f[:,None])))
            r = float(z.second)
            v = [r+.08*m,r,-.1*(.09+l),-.3*(.01+l)]
            A = np.r_[M.real[:2],M.imag[:2]]
            fit = ex.predict(z)
            for sign,want in ((1,fit.lower),(-1,fit.upper)):
                sol = linprog(sign*M.real[-1],A_eq=A,b_eq=v)
                self.assertTrue(sol.success)
                self.assertLess(abs(sign*sol.fun-float(want)),2e-5)

    def test_raw_replay(self):
        ex.replay(Path(os.environ["REHM_GEIS"]))


if __name__=="__main__":
    unittest.main()
