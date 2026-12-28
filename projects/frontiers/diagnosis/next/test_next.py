"""F06. Offline certificate replay and independent floating-point checks."""
import json
import math
import unittest

import certificate as c
import rate_bounds as rb


class MatchedPairs(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(c.table(),(c.HERE/'thresholds.csv').read_text())
        self.assertEqual(rb.output(),(c.HERE/'rates.csv').read_text())

    def test_noisy_doppelgangers(self):
        for e, (times,rates,weights,coeff) in json.loads((c.HERE/'witnesses.json').read_text()).items():
            t,k,w,v = [list(map(float,row)) for row in (times,rates,weights,coeff)]
            def signed(u,sign):
                return sum(max(0.,sign*m)*math.exp(-u*r) for m,r in zip(w,k))
            grid = [i/500 for i in range(501)]+t
            h = [u+signed(u,1)-signed(u,-1) for u in grid]
            shift = (max(h)+min(h))/2
            for u in grid:
                # Opposite histories exchange positive and negative modes.
                for polarity in (-1,1):
                    zero = polarity*signed(u,polarity)
                    loss = shift-u+polarity*signed(u,-polarity)
                    self.assertLessEqual(abs(zero-loss)/2,float(e)+1e-12)
            for x in [10**(i/50) for i in range(-200,301)]+k:
                dual = sum(m*math.exp(-x*u) for m,u in zip(v,t))
                self.assertLessEqual(abs(dual),1+1e-10)
            self.assertAlmostEqual(sum(map(abs,w)),sum(m*u for m,u in zip(v,t))-2*float(e)*sum(map(abs,v)),places=9)

    def test_two_observations(self):
        for e in map(float,c.ERRORS):
            a,b = c.two_times(e)
            for i in range(1,1000):
                s = i/1000
                rate = -math.log(s)/(1-s)
                x = (1-s-4*e)/(math.exp(-s*rate)-math.exp(-rate))
                self.assertLessEqual(x,b+1e-10)
            self.assertLess(b,math.e)
            self.assertGreater(a,0)

    def test_rate_matching(self):
        r = 1.0087817710289644
        k,l,m = .7737377216219895,6.523223835655327,192.28115602552374
        def arm(a,b,t):
            return m*math.exp(-a*t)+(200-m)*math.exp(-b*t)
        self.assertEqual(arm(k,l*r,0),arm(k*r,l,0))
        vals = [i/5000+arm(k*r,l,i/5000)-arm(k,l*r,i/5000) for i in range(5001)]
        self.assertLess(max(vals)-min(vals),.4)
        with self.assertRaises(ArithmeticError):
            rb.extrema([(1,-1)],['.1','.3'],False)


if __name__=='__main__':
    unittest.main()
