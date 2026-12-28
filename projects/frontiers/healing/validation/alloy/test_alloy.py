"""Offline arithmetic, reconstruction and inverse-design checks."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
from unittest import TestCase, main, skipUnless
import os

from alloy import (ASSAYS, Band, FEED_LI, FEED_SI, INITIAL_POS, LI, NAMED, RHI, RLO,
                   RATIOS, RETAINED, SI, X0, active_masses, atoms_per_si, closest_ratio,
                   inventory, li_fraction, read, uncertainty, witness)
from assay import allowable, by_assay, costs, ratio_limit
from coupled import (Limits, X17, admissible_stock, density, limits, match,
                     matches, min_endpoint, min_ratio)
from sorter import DERATED, bracket, continuous, cover, interval, trial_bins
from stack import SHEETS, certificate, mass
from target import Target, frontier
import tables
import figure


class Audit(TestCase):
    def test_inventories(self):
        self.assertEqual(len(read()),7)
        self.assertEqual([i.d for i in read()], [149,196,215,232,245,237,0])
        self.assertEqual(atoms_per_si(NAMED),X0)
        self.assertEqual(atoms_per_si(RETAINED),SI*FEED_LI/(LI*FEED_SI))
        self.assertGreater(atoms_per_si(RETAINED), F("4.4"))
        self.assertAlmostEqual(float(INITIAL_POS),200.13126,5)
        for a,b in product(range(11),repeat=2):
            p,n = active_masses(F(a,10),F(b,10))
            self.assertTrue(RLO <= n/p <= RHI)

    def test_display_slack(self):
        bands = [i.band() for i in read()]
        tiny = F(1,10**11)
        for p in ASSAYS.values():
            ratio = closest_ratio(bands,p)
            r = RHI * ratio
            add, frac, _, _ = uncertainty(bands,p,RHI,RHI)
            for a,f,low in ((add,0,RHI),(0,frac,RHI),(0,0,r)):
                xs = witness(bands,p,low,RHI,a,f)
                self.assertTrue(all(i.residual >= j.residual for i,j in zip(xs,xs[1:])))
                self.assertTrue(all(i.stock <= j.stock for i,j in zip(xs,xs[1:])))
                for x in xs:
                    self.assertEqual(x.residual, x.d-x.stock)
                with self.assertRaises(ValueError):
                    witness(bands,p,low+tiny if low<RHI else low,RHI,
                            a-tiny if a else a, f-tiny if f else f)
        self.assertIsNone(closest_ratio(bands,NAMED,RLO,RATIOS["dry"]))
        self.assertAlmostEqual(float(1/closest_ratio(bands,RETAINED)),1.238112,6)
        self.assertAlmostEqual(float(uncertainty(bands,RETAINED,RHI,RHI)[0]),6.64686,5)

    def test_matched_stock(self):
        a,b,c,d = list(matches())
        self.assertEqual(a[3:6],d[3:6])
        self.assertEqual(b[3:6],c[3:6])
        self.assertLess(a[4],F(1,4))
        self.assertGreater(b[4],F(1,4))
        self.assertAlmostEqual(float(density(X17)),1.163,3)
        self.assertLess(abs(c[-1]-a[-1]), F(".0011"))
        self.assertGreater(b[-1]-c[-1], F(".009"))
        with self.assertRaises(ValueError):
            match(F(1),X17,X0)

    def test_sink(self):
        # Independent integer-lattice search. The box corners are integral.
        for s,g,p,m,k in product(range(4), repeat=5):
            t = Limits(*map(F, (s,g,p,m)))
            lower = {}
            for sink in range(min(p,k)+1):
                for active in range(min(g,p-sink)+1):
                    for d in range(1+min(s+active,m+active+sink)):
                        lower.setdefault(d, (active,sink))
            self.assertEqual(t.ceiling(k),max(lower))
            for d in range(max(lower)+2):
                self.assertEqual(t.path(d,k),lower.get(d))

    def test_74(self):
        f, r, d = F(".74"), RATIOS["dry"], F(237)
        t = limits(f,RETAINED,r)
        self.assertIsNone(t.path(d))
        q,h = t.required(d)
        self.assertEqual(q,t.room)
        self.assertAlmostEqual(float(h),33.61983,5)
        self.assertEqual(t.ceiling(h),d)
        self.assertEqual(limits(f,RETAINED,r,spectator=h).ceiling(),d)
        self.assertIsNotNone(limits(f,NAMED,r).path(d))
        self.assertAlmostEqual(float(min_endpoint(f,RETAINED,r,d)),4.05233,5)

    def test_inverse(self):
        for row,p,x,r,k in product(read(), (NAMED,RETAINED), (X0,F("4.4")),
                                    RATIOS.values(), (0,20,40)):
            d,f = row.d,row.f
            t = limits(f,p,r,x)
            ok = t.path(d,k) is not None
            j = min_ratio(f,p,d,x,loss_cap=k)
            y = min_endpoint(f,p,r,d,loss_cap=k)
            band = admissible_stock(f,r,d,x,loss_cap=k)
            self.assertEqual(j is not None and j<=r, ok)
            self.assertEqual(y is not None and y<=x, ok)
            self.assertEqual(band is not None and band[0]<=p<=band[1], ok)
            if j:
                self.assertEqual(limits(f,p,j,x).ceiling(k),d)

    def test_guards(self):
        with self.assertRaises(ValueError):
            Band("bad",F(".1"),F(0),1,2)
        with self.assertRaises(ValueError):
            inventory(1,1,1)
        with self.assertRaises(ValueError):
            limits(F(".95"),RETAINED,RHI)
        self.assertIsNone(min_ratio(F(0),NAMED,F(220)))
        self.assertIsNone(min_endpoint(F(0),NAMED,RHI,F(220)))

    @skipUnless(os.getenv("F17_ALLOY"), "external evidence cache")
    def test_sources(self):
        import sources
        sources.check(Path(os.environ["F17_ALLOY"]))


class Design(TestCase):
    def test_best_dose(self):
        t = Target()
        r,f = t.smallest()
        self.assertEqual(t.interval(r), (f,f))
        self.assertIsNone(t.interval(r-F(1,10**10)))
        self.assertEqual(t.margins(r,f)[2:], (0,0))
        self.assertTrue(all(q>0 for q in t.margins(RATIOS["dry"]*F(".95"),F(".545"))))
        self.assertEqual(replace(t,q_lo=F(149)).rejection(), "positive_return")
        self.assertEqual(replace(t,oxide=F(".94")).rejection(), "positive_supply")

    def test_affine_ratio(self):
        for z,y,r in product((F(".8"),F(".9"),F(1)), (F(".95"),F(1)),RATIOS.values()):
            t = Target(y=y)
            u = frontier(t,r,z)
            assigned, (ratio,f),s,b,base = certificate(t,z,"extended")
            self.assertGreater(base,0)
            self.assertEqual(mass(0,"extended")[2]+b*mass(1,"extended")[0],base)
            self.assertEqual(ratio,s*assigned.output+b)
            self.assertEqual(assigned.interval(ratio),(f,f))
            self.assertLessEqual(s*u.output+b,r)
            self.assertLessEqual(u.output,assigned.output)
            if r >= ratio:
                self.assertEqual(u.output,assigned.output)

    def test_assay(self):
        t = DERATED
        for error in (F(0),F(".005"),F(".03"),F(".07")):
            x = by_assay(t,error)
            self.assertEqual(allowable(t,x.ratio_floor), error)
            self.assertLessEqual(continuous(t,error),x.ratio_floor)
            for p,sign in product((t.p_lo,t.p_hi),(-1,1)):
                f = x.setpoint/(p*(1+sign*error))
                u = replace(t,p_lo=p,p_hi=p)
                self.assertGreaterEqual(min(u.margins(x.ratio_floor,f)),0)
        r = ratio_limit(t,300,F("3.6"),SHEETS["Cao_areal"],F(".1"),F(".01"))
        self.assertLess(r,t.smallest()[0])
        self.assertGreater(r,continuous(t,F(".01")))
        self.assertEqual(continuous(t,F(".06")),t.smallest()[0])
        self.assertIsNone(allowable(t,F(".1")))

    def test_discrete_sorter(self):
        t,e = DERATED,F(".01")
        for n in (1,2,3):
            low, high = bracket(t,e,n,F(".005"))
            self.assertIsNone(cover(t,low,e,n,F(".005")))
            bins = cover(t,high,e,n,F(".005"))
            self.assertEqual(len(bins),n)
            for i in bins:
                u = replace(t,p_lo=i.min_p,p_hi=i.max_p)
                self.assertGreaterEqual(min(u.margins(high,i.f)),0)
            self.assertGreaterEqual(high,continuous(t,e))
        for row in list(trial_bins())[1:]:
            self.assertGreater(min(row[-2:]),0)

    def test_combinations(self):
        # Independent enumeration of all recipe sets on a coarse grid.
        t = DERATED
        for e in (F(0),F(".01"),F(".05")):
            for r in (F(".159"),F(".162"),F(".165"),F(".18")):
                a,b,s,_ = costs(t)
                segments = []
                for i in range(1,20):
                    f = F(i,20)
                    lo = a/(r*(f-t.delta))
                    hi = (1-b/r)*s/(f+t.delta)
                    segments.append((0 if lo<=t.p_lo else lo*(1+e),
                                     1 if hi>=t.p_hi else hi*(1-e)))
                def complete(subset):
                    edge = t.p_lo*(1-e)
                    for low,high in sorted(subset):
                        if low <= edge:
                            edge = max(edge,high)
                    return edge >= t.p_hi*(1+e)
                for n in (1,2,3):
                    ok = any(complete(v) for v in combinations(segments,n))
                    self.assertEqual(cover(t,r,e,n,F(".05")) is not None,ok)

    def test_replay(self):
        tables.run()
        figure.check()


if __name__ == "__main__":
    main()
