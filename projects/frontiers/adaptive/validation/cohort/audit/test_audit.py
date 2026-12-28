"""Offline tests. Run python3 -B test_audit.py."""
from fractions import Fraction as R
from random import Random
import unittest

from audit import Trial, optimum, check_actions, envelope
from checks import examples, compare, random_cases, verify
from elapsed import Pair, Report


class AuditTests(unittest.TestCase):
    def test_regression(self):
        # Discarded proposal. Upper edge of the first posterior reaches
        # the cap, and even an unrestricted second launch cannot fix it.
        t=Trial(0,100,100,10,20,1,100)
        old=R(100,39)
        x=R(670,39)
        g=Pair(1,100,100,0,100,10,20)
        first=g.trial(x)
        q=R(3400,39)
        r=Report(first,q,first.start+q/20)
        limits=g.condition(r).limits(g.T)
        self.assertEqual((limits.low,limits.high),(q,R(100)))
        self.assertGreater(g.A*limits.high-old,g.B*limits.low+old)
        with self.assertRaises(ArithmeticError):
            check_actions(t,old,x,R(290,39))
        paid,xx,f=optimum(t)
        self.assertGreater(paid,old)
        check_actions(t,paid,xx,f)
        compare(t)

    def test_meter_extremes(self):
        # Test second-trial ambiguity at all relevant first posterior
        # clipping knots and both rate extremes by invoking actual updates.
        tiny=R(1,10**8)
        for name,t in examples():
            w,x,f,p=compare(t)
            if p.mode=="unresolved":
                continue
            g=p.g
            for rate in (g.slow,g.fast):
                alpha=g.L/rate
                crossing=p.x/alpha
                switch=(p.x-p.fallback-g.rho)/alpha
                charges={R(0),g.a,g.b,g.cap,crossing,switch}
                charges.update((z-p.x)/(1-alpha) for z in (g.a,g.b))
                first=g.trial(p.x)
                for q in sorted(charges | {switch-tiny,switch+tiny}):
                    if q<0 or q>g.cap:
                        continue
                    z=q+min(0,p.x-alpha*q)
                    y=q+max(0,p.x-alpha*q)
                    if y+g.mismatch<g.low or z-g.mismatch>g.high:
                        continue
                    report=Report(first,q,first.start+q/rate)
                    prior=g.condition(report)
                    limits=prior.limits(g.T)
                    start=p.second(report)
                    if start is None or limits.high-limits.low<=w:
                        self.assertLessEqual(limits.high-limits.low,w)
                        continue
                    self.assertGreaterEqual(start,first.start)
                    if start!=p.fallback_age:
                        self.assertGreaterEqual(start,report.end+g.delay)
                    second=g.trial(g.L*(g.T-start))
                    for c,r2 in ((limits.low+g.mismatch,g.fast),
                                 (limits.high-g.mismatch,g.slow)):
                        # At an extreme first posterior, the corresponding
                        # second charge can be infeasible due to old anchors.
                        end=start+c/r2
                        at_end=prior.limits(end)
                        if c+g.mismatch<at_end.low or c-g.mismatch>at_end.high:
                            continue
                        post=g.condition(Report(second,c,end),prior).limits(g.T)
                        self.assertLessEqual(post.high-post.low,w)

    def test_minimum_of_lines(self):
        rng=Random(704)
        for _ in range(30):
            slopes=[(R(rng.randint(-8,8)),R(rng.randint(-8,8))) for j in range(50)]
            poly=[((k,R(-1),m),True) for m,k in slopes]
            pieces=list(envelope(poly,R(10)))
            probe={R(k,2) for k in range(21)}|{x for a,b,m,k in pieces for x in (a,b)}
            for x in probe:
                got={m*x+k for a,b,m,k in pieces if a<=x<=b}
                self.assertEqual(got,{min(m*x+k for m,k in slopes)})

    def test_random(self):
        for t in random_cases(25):
            compare(t)

    def test_saved(self):
        verify()

    def test_prior_only(self):
        with self.assertRaises(ValueError):
            Trial(0,1,1,1,3,1,2)
        for w in (0,1,5):
            t=Trial(0,2*w,20,2,3,1,2,spread=w)
            self.assertEqual(optimum(t)[0],2*w)


if __name__=="__main__":
    unittest.main()
