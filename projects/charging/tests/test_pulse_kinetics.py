"""C89–90. Synthetic kinetic, uniform-error and waveform comparisons."""
from math import asinh, log, sinh
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.constants import R, physical_constants
from scipy.integrate import solve_ivp

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import impedance_pulses as pulse
import pulse_kinetics as bv


def thermal(temp):
    return 2000*R*(273.15+temp)/physical_constants["Faraday constant"][0]


def integrate(current,a,charge,duration,initial=0.,times=None):
    """Integrate x = v / V_T with charge = C V_T in coulombs."""
    sol = solve_ivp(lambda t,x:(current-a*np.sinh(x))/charge,(0,duration),
                    [initial],t_eval=times,method="DOP853",rtol=5e-13,atol=1e-14)
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.y[0,-1] if times is None else sol.y[0]


def direct_bound(s,h,i,j,temp):
    """Single equilibrium branch, bisection independent of the production inverse."""
    vt = thermal(temp)
    def high(u):
        return s-u+vt*asinh((j/i)*sinh(u*i/vt))/j
    if h>s or high(s)>h:
        return None
    left,right = 0.,s
    for _ in range(70):
        u = (left+right)/2
        if high(u)>h:
            left=u
        else:
            right=u
    return right,right/s,s-right


def backward_means(t,mag,j,tau):
    """Integrate clipped piecewise minima by interval intersections."""
    end = t[j]
    start = max(0.,end-tau)
    for x in [start]+[v for v in t[:j] if v>start]+list(np.linspace(start,end,51)[:-1]):
        area = sum(max(0.,t[k+1]-max(x,t[k]))*min(mag[k],mag[k+1]) for k in range(j))
        yield area/(end-x)


class Kinetics(unittest.TestCase):
    def test_ordered_image_and_scaling(self):
        for ratio in (1.05,2.,10.,100.):
            for x in (0.,1e-7,.01,1.,29.999,30.,100.,600.):
                self.assertAlmostEqual(bv.image(x,ratio),asinh(ratio*sinh(x)),places=11)
            self.assertAlmostEqual(bv.image(3000.,ratio),3000+log(ratio),places=10)
            for x,y in ((.08,.3),(1.,4.),(10.,10.)):
                self.assertLess(bv.image(x+y,ratio),bv.image(x,ratio)+bv.image(y,ratio))
        self.assertAlmostEqual(bv.THERMAL*298.15,thermal(25),places=8)
        for args in ((1,0,1,25),(1,2,2,25),(-1,1,2,25),(1,1,2,-273.15)):
            with self.assertRaises(ValueError):
                bv.minimum(*args)
        with self.assertRaises(ValueError):
            bv.image(1,1)

    def test_parallel_capacitors_in_series_branches(self):
        time = np.geomspace(.0001,.15,51)
        for temp,i,j in ((10.,.125,1.25),(45.,.18,1.5)):
            vt = thermal(temp)
            low,high = np.zeros_like(time),np.zeros_like(time)
            for a,charge in ((.08,.006),(.37,.033),(.15,.001)):
                x = integrate(i,a,charge,time[-1],times=time)
                y = integrate(j,a,charge,time[-1],times=time)
                self.assertTrue(np.all(y>=np.arcsinh((j/i)*np.sinh(x))-1e-10))
                self.assertTrue(np.all(y<=(j/i)*x+1e-10))
                low += vt*x/i
                high += vt*y/j
            background = 16.+11.*(1.-np.exp(-time/.045))
            self.assertGreaterEqual(min(np.diff(low-high)),-1e-8)
            for u,v,b in zip(low,high,background,strict=True):
                self.assertGreaterEqual(v+1e-8,bv.minimum(u,i,j,temp))
                status,fit = bv.bounds(b+u,b+v,i,j,temp)
                self.assertEqual(status,"compatible")
                self.assertLessEqual(fit[0],u+1e-6)
                self.assertGreaterEqual(fit[2]+1e-6,b)

    def test_equilibrium_limit_and_zero_background(self):
        i,j,temp,a = .15,1.5,10.,.28
        u = thermal(temp)*asinh(i/a)/i
        v = thermal(temp)*asinh(j/a)/j
        for b in (0.,18.,90.):
            status,fit = bv.bounds(b+u,b+v+1e-9,i,j,temp)
            self.assertEqual(status,"compatible")
            np.testing.assert_allclose(fit,[u,u/(u+b),b],atol=1e-7)
        for current,expected in ((i,u),(j,v)):
            actual = thermal(temp)*integrate(current,a,.0008,.1)/current
            self.assertAlmostEqual(actual,expected,places=7)
        status,fit = bv.bounds(u,bv.minimum(u,i,j,temp),i,j,temp)
        self.assertEqual(status,"compatible")
        self.assertEqual(fit,(u,1.,0.))

    def test_uniform_errors_against_independent_grid(self):
        i,j,temp = .125,1.25,10.
        for s,h,e in ((130,100,0),(130,100,5),(115,110,5),(105,115,5),
                      (103,115,5),(200,5,1),(20,20,25)):
            status,fit = bv.bounds(s,h,i,j,temp,e)
            choices = []
            for x in range(max(1,s-e),s+e+1):
                for y in range(max(1,h-e),h+e+1):
                    val = direct_bound(x,y,i,j,temp)
                    if val is not None:
                        choices.append(val)
            if choices:
                self.assertEqual(status,"compatible")
                a,b,c = zip(*choices)
                np.testing.assert_allclose(fit,[min(a),min(b),max(c)],atol=1e-7)
            else:
                self.assertIsNone(fit)
                self.assertEqual(status,"increase" if h-e>s+e else "excess_drop")
        with self.assertRaises(ValueError):
            bv.bounds(50,40,i,j,temp,-1)


class SuffixChecks(unittest.TestCase):
    def test_irregular_and_clipped_windows(self):
        rng = np.random.default_rng(90)
        for _ in range(24):
            clock = np.r_[0.,np.cumsum(rng.uniform(.02,2,11))]
            mag = rng.uniform(.05,1.5,12)
            j = int(rng.integers(2,12))
            for tau in (clock[j],clock[j]-clock[1],float(clock[j]*.613)):
                expected = min(backward_means(clock,mag,j,tau))
                self.assertAlmostEqual(pulse.suffix_floor(clock,mag,j,tau),expected,places=11)
        with self.assertRaises(ValueError):
            pulse.suffix_floor(np.array([0.,1.,1.,3.]),np.ones(4),3,3.)
        with self.assertRaises(ValueError):
            pulse.suffix_floor(np.array([0.,1.,2.]),np.ones(3),2,0.)

    def test_delayed_current_and_terminal_sag(self):
        t = np.arange(4)  # keep fractional intersection even with integer timestamps
        mag = np.array([.1,1.5,1.5,1.5])
        self.assertAlmostEqual(pulse.suffix_floor(t,mag,3,2.25),(.025+3.)/2.25)
        self.assertAlmostEqual(pulse.suffix_floor(t,mag,3,2.),1.5)
        self.assertAlmostEqual(pulse.suffix_floor(t,mag[::-1],3,3.),.1)
        # Equal integrated charge need not imply the same final BV voltage.
        whole = (3.+.1)/3
        sag = integrate(.1,.3,.004,.01,integrate(1.5,.3,.004,.02))
        self.assertLess(sag,integrate(whole,.3,.004,.03))

    def test_suffix_comparison_by_nonlinear_integration(self):
        t = np.array([0.,.006,.011,.037,.048,.060,.090,.119,.122])
        mag = np.array([.1,.4,1.7,.8,1.2,1.8,1.1,1.6,1.75])
        j,tau = 7,.111
        floor = pulse.suffix_floor(t,mag,j,tau)
        self.assertGreater(floor,min(mag[:j]))
        # Use the smaller adjacent magnitude throughout each interval.
        for a,charge in ((.05,.002),(.37,.012),(.3,.12)):
            for initial in (0.,.1):
                state = initial
                for k in range(j):
                    duration = t[k+1]-max(t[j]-tau,t[k])
                    if duration>0:
                        state = integrate(min(mag[k],mag[k+1]),a,charge,duration,state)
                self.assertGreaterEqual(state+1e-9,integrate(floor,a,charge,tau))

    def test_voltage_threshold(self):
        # Exact error boundary checked by perturbing the two voltage
        # differences in opposite directions, with distinct normalizations.
        rng = np.random.default_rng(901)
        for _ in range(150):
            tau,last = rng.uniform(55,105,2)
            i,j = rng.uniform(.1,.2),rng.uniform(.9,1.3)
            low = dict(sample_z=rng.uniform(80,240),
                       shape=dict(norm=.121,hi=i,latest=last))
            high = dict(sample_z=rng.uniform(30,120),
                        shape=dict(norm=1.17,lo={0:.01,'suffix':j},earliest=tau))
            threshold = bv.voltage_threshold(low,high)
            def gap(e):
                s = (low['sample_z']-e/.121)*.121/i*min(1,tau/last)
                h = (high['sample_z']+e/1.17)*1.17/j
                return s-h
            self.assertLessEqual(gap(threshold),1e-10)
            if threshold>0:
                self.assertAlmostEqual(gap(threshold),0,places=10)
                self.assertGreater(gap(threshold*.999),0)
        high['shape']['lo']['suffix'] = .001
        with self.assertRaises(ValueError):
            bv.voltage_threshold(low,high)

    def test_five_reading_envelope(self):
        # Zero-state steps with a synthetic reset. The first five milliseconds
        # of the large pulse undershoot the smaller current.
        temp,i,j = 10.,.15,1.5
        a,charge,b = .2,.008,18.
        def trace(current,n,delay):
            first = integrate(.06,a,charge,delay/1000) if delay else 0.
            x = integrate(current,a,charge,(n-delay-1)/1000,first,
                          np.arange(n-delay)/1000)
            pre = integrate(.06,a,charge,delay/1000,times=np.arange(delay)/1000) if delay else []
            mag = np.r_[np.full(delay,.06),np.full(n-delay,current)]
            voltage = 3.2-(thermal(temp)*np.r_[pre,x]+b*mag)/1000
            return mag,voltage
        small,sv = trace(i,151,0)
        large,lv = trace(j,301,5)
        mag = np.r_[np.zeros(12),small,np.zeros(12),large,np.zeros(5)]
        voltage = np.r_[np.full(12,3.2),sv,np.full(12,3.2),lv,np.full(5,3.2)]
        groups = pulse.pulses(np.arange(len(mag))/3600000,voltage,-mag,np.zeros_like(mag))
        low,high = [pulse.summarize_pulses(groups[k,100]) for k in ("small","large")]
        shape = high["shape"]
        self.assertAlmostEqual(shape["earliest"],98.)
        self.assertAlmostEqual(shape["lo"]["suffix"],(.06*5+j*93)/98)
        self.assertIsNone(bv.envelope(low,high,0,0,temp))
        result = bv.envelope(low,high,"suffix",0,temp)
        self.assertEqual(result["status"],"compatible")
        self.assertAlmostEqual(result["tau"],98.)
        true_u = thermal(temp)*integrate(i,a,charge,.098)/i
        self.assertGreater(result["share"],0)
        self.assertLessEqual(result["share"],true_u/(b+true_u))
        relaxed = bv.envelope(low,high,"suffix",5,temp)
        self.assertLessEqual(relaxed["share"],result["share"])
        # Even if serials coincide, different cell models cannot mix.
        rows = []
        for model in ("A","B"):
            for kind,p in (("small",low),("large",high)):
                rows.append(dict(**p,kind=kind,ms=100,T=temp,model=model,cell="1",soc=50))
        rows[2]["sample_z"] = 10.
        scores = {r["model"]:r["positive"] for r in bv.waveform(rows)
                  if r["envelope"]=="suffix" and r["error"]==0}
        self.assertEqual(scores,{"A":1,"B":0})


if __name__=="__main__":
    unittest.main()
