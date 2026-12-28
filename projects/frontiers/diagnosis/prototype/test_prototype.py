"""Offline F11 checks. Run with python3 -B test_prototype.py."""
from itertools import product
from math import exp,log
import random
import unittest
import csv
from prototype import estimate, envelope, bend, inject, Interval, START, WINDOW
from evaluate import HERE, early_floor, tables, render


class Tests(unittest.TestCase):
    def test_envelope(self):
        for a,b in [(10.,550.),(129.,130.),(70.,130.)]:
            k=log(b/a)/(b-a)
            self.assertAlmostEqual(exp(-k*a)-exp(-k*b),envelope(a,b))
            for j in range(-200,200):
                r=10**(j/20)
                self.assertLessEqual(exp(-a*r)-exp(-b*r),envelope(a,b)+1e-13)

    def test_clocks_and_noise(self):
        rng=random.Random(288)
        for _ in range(250):
            # Common ~199 mV plus .5 mV split across two disjoint modes.
            modes=[(199/8,10**rng.uniform(-5,0)) for _ in range(8)]
            d=rng.uniform(-1.,2.)
            arms=[]
            for sign in [-1,1]:
                arm=modes+[(.25,10**rng.uniform(-4,-1))]
                t=[j+rng.uniform(-.2,.2) for j in range(10,551,60)]
                def value(x):
                    r=sum(m*exp(-k*(x-START)) for m,k in arm)
                    return sign*(r+150)+3200-d*x/WINDOW+rng.choice([-.1,.1])
                arms.append((t,[value(x) for x in t]))
            v=estimate(*arms)
            self.assertTrue(v.contains(d))
            added=estimate(*(inject(a,1.) for a in arms))
            self.assertAlmostEqual(added.low,v.low+1)
            self.assertAlmostEqual(added.high,v.high+1)
        for bad in ([1,1],[0,2],[2,1],[1,float('inf')]):
            with self.assertRaises(ValueError):
                estimate((bad,[0,0]),([1,2],[0,0]))

    def test_actions(self):
        arm=([130,550],[3.,3.])
        for d,s in [(0.,'below'),(.5,'abstain'),(1.,'above'),(-1.,'rise')]:
            a=inject(arm,d)
            self.assertEqual(estimate(a,a).state(),s)
        self.assertEqual(estimate(inject(arm,10.),arm).state(),'conflict')
        self.assertEqual(Interval(2,1).state(),'conflict')

    def test_alias(self):
        d=551/550
        a=log(2*.77/d)/2
        def h(t): return d*t+.77*exp(-2*t)
        self.assertLess(max(h(0),h(1))-h(a),.39)
        # Force overlap with null by taking midpoints on BOTH arms.
        center=(h(1)+h(a))/2
        arms=[]
        for sign in [-1,1]:
            t=list(range(10,551,60))
            v=[]
            for s in t:
                x=(s-START)/551
                base=.77*exp(-2*x) if sign==1 else 0
                added=center-d*x-(.77*exp(-2*x) if sign==-1 else 0)
                self.assertLess(abs(base-added),.2)
                v.append((base+added)/2)
            arms.append((t,v))
        i=estimate(*arms,mismatch=.8)
        self.assertTrue(i.contains(0) and i.contains(1))

    def test_shape(self):
        # Compare sharp all-triples result against a second method, linear
        # interpolation on successive slopes of the lower convex hull.
        rng=random.Random(99)
        for _ in range(100):
            t=sorted(rng.sample(range(500),12))
            z=[rng.randint(-200000,200000) for _ in t]
            for sign in [-1,1]:
                y=[-sign*v for v in z]
                def slope(i,j): return (y[j]-y[i])/(t[j]-t[i])
                hull=[]
                for k in range(len(t)):
                    while len(hull)>1 and slope(hull[-2],hull[-1])>=slope(hull[-1],k):
                        hull.pop()
                    hull.append(k)
                dev=max(y[j]-y[i]-(t[j]-t[i])*slope(i,k)
                        for i,k in zip(hull,hull[1:]) for j in range(i,k))
                n,m,_=bend((t,z),sign)
                self.assertAlmostEqual(n/m,dev/20000)

    def test_clock_history(self):
        z=[0,139580,370624]
        limits=[bend(([10+a,70+b,130+c],z),1)[0:2] for a,b,c in product([-1,1],repeat=3)]
        self.assertAlmostEqual(early_floor(z),min(n/d for n,d in limits))
        for j in range(-120,10):
            k=10**(j/20)
            for a,b,c in product([-1,1],repeat=3):
                l,r=60+b-a,60+c-b
                x=610+a
                err=(r*exp(-k*x)+l*exp(-k*(x+l+r)))/(l+r)-exp(-k*(x+l))
                self.assertLessEqual(err/2,(.37*62/600)**2)

    def test_archive(self):
        with (HERE/'paired.csv').open() as f:
            raw=list(csv.DictReader(f))
        self.assertEqual(len(raw),958)
        data=dict(tables())
        for name,rows in data.items():
            self.assertEqual(render(rows),(HERE/(name+'.csv')).read_text())
        self.assertEqual(len(data['triples']),183)
        scores=data['scores']
        self.assertEqual(len(scores),881)
        a=[s for s in scores if s['pair']>.5]
        self.assertEqual(len(a),22)
        self.assertTrue(all(s['temp_C']=='10' for s in a))
        self.assertEqual(sum(s['state']=='conflict' for s in a),20)
        self.assertEqual(sum(s['quiet_change'] for s in scores),518)
        x=[s for s in scores if s['c_shape']>1]
        self.assertEqual(len(x),6)
        self.assertTrue(all(s['strict'] and s['prior_mass_floor']>714 for s in x))
        g=[s for s in scores if s['model']=='HAKADI' and s['soc'] in ('60','75')]
        self.assertEqual(len(g),108)
        for s in g:
            self.assertEqual(s['charge_second']>s['charge_first'],
                             s['temp_C']=='10' and s['rank']=='3')


if __name__=='__main__':
    unittest.main()
