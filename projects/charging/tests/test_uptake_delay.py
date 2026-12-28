"""Independent C46 regression, direct spherical series and asymptotic checks."""
import csv
from fractions import Fraction as Q
from math import exp, fsum, inf, log, pi, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import uptake_delay as m


def step(z):
    if z<.03:
        return 6*sqrt(z/pi**3)-3*z/pi**2
    return 1-6/pi**2*fsum(exp(-n*n*z)/(n*n) for n in range(1,66))


def log_slope(z):
    if z<.03:
        return 3*sqrt(z/pi**3)-3*z/pi**2
    return 6*z/pi**2*fsum(exp(-n*n*z) for n in range(1,66))


def weights(row):
    """Minor weights at the four contacts on an infinite window."""
    s,x,y,r = [float(row[k]) for k in ('start','z1','z2','rate')]
    data = [(step(v*r),log_slope(v*r)) for v in (pi*pi*s,x,y)]+[(1.,0.)]
    def area(a,b,c):
        return abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    w = [area(*(data[:j]+data[j+1:])) for j in range(4)]
    return [v/sum(w) for v in w]


def bisect(f):
    l,h = 0.,1.
    for _ in range(65):
        x = (l+h)/2
        if f(x)>0:
            h = x
        else:
            l = x
    return x


def tail_constant(p):
    """Fit the limiting 3-dimensional space and check its alternating error."""
    u = bisect(lambda v:p*(1-v)+log(v))
    r = u**(1/(p-1))
    y = bisect(lambda v:v**(p-1)*(1-(p-1)*log(v))+(p-1)*v**p*r*(1-u)-1)
    d = (p-1)*y**p*r*(1-u)/2
    def error(v):
        return v**p-d-(1-2*d)*v-(p-1)*y**(p-1)*v*log(v) if v else -d
    for i,v in enumerate((0,r*y,y,1)):
        if abs(error(v)+(-1)**i*d)>1e-13:
            raise AssertionError('terminal alternation')
    if max(abs(error(i/1000)) for i in range(1001))>d+1e-13:
        raise AssertionError('terminal envelope')
    return d


class DelayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with m.OUTPUT.open() as f:
            cls.rows = list(csv.DictReader(f))

    def test_replay_and_bad_witness(self):
        m.run()
        self.assertEqual(len(self.rows),176)
        row = self.rows[7]
        s,t,x,y,r,g,o = [Q(row[k]) for k in
                         ('start','finish','z1','z2','rate','gain','offset')]
        with self.assertRaises(ArithmeticError):
            m.bounds(row['match'],s,t,x,y,r,g+Q(1,1000),o)
        with self.assertRaises(ValueError):
            m.bounds(row['match'],t,t,x,y,r,g,o)

    def test_independent_series(self):
        for row in self.rows:
            a,b,s,t,x,y,r,g,o = [float(row[k]) for k in
                ('a','b','start','finish','z1','z2','rate','gain','offset')]
            self.assertTrue(1/b<r<1/a and g>0)
            lo,hi = [Q(row['tolerance_'+k]) for k in ('lower','upper')]
            self.assertTrue(0<lo<hi and hi-lo<Q(2,10**18))
            def err(z):
                return (step(z/a)+step(z/b))/2-g*step(z*r)-o
            for i,z in enumerate((pi*pi*s,x,y,pi*pi*t)):
                self.assertAlmostEqual(err(z),(-1)**(i+1)*2*float(lo),delta=3e-15)
            for j in range(61):
                z = pi*pi*(s+(min(t,10)-s)*(j/60)**2)
                self.assertLess(abs(err(z)),2*float(hi)+3e-15)

    def test_order_and_critical_windows(self):
        saved = {}
        for row in self.rows:
            if row['kind']!='window':
                continue
            label,s,t = row['match'],Q(row['start']),float(row['finish'])
            lo,hi = [Q(row['tolerance_'+k]) for k in ('lower','upper')]
            for (name,l,h),(bottom,top) in saved.items():
                if name==label and l<=s and t<=h:
                    self.assertLess(hi,bottom)
            saved[label,s,t] = lo,hi
        rev = [r for r in self.rows if r['kind']=='reversal']
        self.assertLess(Q(rev[0]['tolerance_upper']),Q(rev[1]['tolerance_lower']))
        self.assertGreater(Q(rev[2]['tolerance_lower']),Q(rev[3]['tolerance_upper']))
        for kind in ('terminal','last_start'):
            rows = [r for r in self.rows if r['kind']==kind]
            ends = []
            for a,b in zip(rows[::2],rows[1::2],strict=True):
                if kind=='terminal':
                    self.assertLess(Q(a['tolerance_upper']),Q(a['target']))
                    self.assertGreater(Q(b['tolerance_lower']),Q(b['target']))
                    ends.append(float(a['finish']))
                else:
                    self.assertGreater(Q(a['tolerance_lower']),Q(a['target']))
                    self.assertLess(Q(b['tolerance_upper']),Q(b['target']))
            if ends:
                self.assertEqual(len(ends),10)
                self.assertEqual(ends,sorted(ends))
                for a,b in zip(ends[-4:-1],ends[-3:]):
                    self.assertAlmostEqual(b-a,2.25*log(10)/pi**2,delta=4e-5)

    def test_second_slowest_time(self):
        for row in self.rows:
            if row['kind']!='window' or float(row['finish'])!=inf or Q(row['start'])!=Q(1,2):
                continue
            a,b = float(row['a']),float(row['b'])
            d = tail_constant(b/a)
            estimate = 1.5/pi**2*d*exp(-pi**2*.5/a)
            self.assertAlmostEqual(float(row['tolerance_lower'])/estimate,1,delta=.0015)

    def test_endpoint_sensitivities(self):
        full = {(r['match'],Q(r['start'])):r for r in self.rows
                if r['kind']=='window' and r['finish']=='infinity'}
        for label in m.LABELS:
            row,late = full[label,Q(0)],full[label,Q(1,100000)]
            a,b,r,g = [float(row[k]) for k in ('a','b','rate','gain')]
            mu = (1/sqrt(a)+1/sqrt(b))/2
            predicted = weights(row)[0]*3/sqrt(pi)*(mu-g*sqrt(r))
            observed = (float(row['tolerance_lower'])-
                        float(late['tolerance_lower']))/sqrt(.00001)
            self.assertAlmostEqual(observed/predicted,1,delta=.007)
        l,h = [r for r in self.rows if r['kind']=='last_start' and r['target']=='0.02']
        s,a,b,r,g = [float(l[k]) for k in ('start','a','b','rate','gain')]
        w = weights(l)
        slope = ((log_slope(pi*pi*s/a)+log_slope(pi*pi*s/b))/2-g*log_slope(pi*pi*s*r))/s
        predicted = 3*w[3]/(pi*pi*w[0]*slope)
        center = (s+float(h['start']))/2
        for row in [z for z in self.rows if z['kind']=='terminal'][-8:]:
            observed = (center-float(row['start']))*exp(pi*pi*float(row['finish'])/b)
            self.assertAlmostEqual(observed/predicted,1,delta=.0002)


if __name__=='__main__':
    unittest.main()
