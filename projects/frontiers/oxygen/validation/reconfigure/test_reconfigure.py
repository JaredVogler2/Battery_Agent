"""No external dependencies offline. Set F19_CELL and F19_PARTS for source checks."""
from fractions import Fraction as F
from itertools import product, permutations
import unittest
import os
import csv
from pathlib import Path
import math

import routing as r
import compare, flexibility as f, records


class Electrical(unittest.TestCase):
    def test_tables(self):
        compare.main()
        for path in r.HERE.glob("*.csv"):
            with path.open() as stream:
                rows = list(csv.reader(stream))
                self.assertTrue(all(len(row)==len(rows[0]) for row in rows),path)

    def test_size_independent_interval_union(self):
        # Ignore sequence, merge closed coverage intervals of all divisors.
        for n in range(1,241):
            for block in (1,2):
                lower = F(2)
                intervals = sorted((F(49,s), F(69,s)) for s in range(block,n+1,block) if n%s==0)
                for a,b in intervals:
                    if a<=lower:
                        lower = max(lower,b)
                self.assertEqual(lower>=F(43,10),r.eligibility(n,1,block) is not None)
                if n<120*block:
                    self.assertLess(lower,F(43,10))
        self.assertEqual(r.guard((15,20,24)),0)
        self.assertEqual(r.guard(r.STATES[120]),F(18,7))
        self.assertEqual(r.guard(r.STATES[240]),F(6,5))

    def test_string_graph_and_losses(self):
        for n,z in r.STATES.items():
            for weights in (r.WEIGHTS,r.LIGHT):
                edges,paths = r.matrix(n)
                costs,w = r.balanced(n,weights)
                for s,unit in zip(z,costs):
                    active = [j for path in paths[s] for j in path]
                    self.assertEqual(len(active),len(set(active)))
                    for i,edge in enumerate(edges):
                        contacts = [3*i+h in active for h in range(3)]
                        self.assertEqual(contacts,[True,False,True] if edge%s==0 else [False,True,False])
                    # Independent nodal drop. Each group has length s.
                    self.assertEqual(len(paths[s])*s,n)
                    for path in paths[s]:
                        voltage = s*3.2 - sum(.003*r.I/w[j] for j in path)
                        self.assertAlmostEqual(voltage,s*3.2-.003*r.I*unit)
                q = [19.,21.,2.,.5]
                direct = sum(q0*(n//s)*u for q0,s,u in zip(q,z,costs))
                self.assertAlmostEqual(r.fit(n,q,weights)[1],direct)

    def test_all_assignments(self):
        for n,z in r.STATES.items():
            groups = f.buckets(5,n)
            brute = {}
            for pick in product(*(g for g,x in groups)):
                v = tuple(sum(x for s,(_,x) in zip(pick,groups) if s==a) for a in z)
                brute[v] = f.shadow_score(n,v)
                # Any dual weighting must be compatible with an explicit balanced design.
                m = 2*sum(map(int,r.LIGHT[n]))
                loss = r.fit(n,v,r.LIGHT)[1]*2   # R=1 per chip
                self.assertLessEqual(4*brute[v]**2,loss*m+1e-8)
            self.assertEqual(set(brute),{tuple(f.dispatch(z,o,groups)) for o in permutations(z)})
            bound = min(brute.values())
            self.assertGreater(bound,193 if n==120 else 382)
            self.assertGreater(bound,min(f.shape_weight(n,v) for v in brute))
            for v in brute:
                self.assertGreaterEqual(brute[v]+1e-5,f.shadow_score(n,v,0))

    def test_material_optimum(self):
        q = [20.,3.,2.,1.]
        A,B,bound,opt,allowed = r.material(120,q,2.2,.774,.05,12.,.2)
        # Continuous analytic minimizer and an independent grid.
        g = math.sqrt(.774*A)/(math.sqrt(.774*A)+math.sqrt(B))
        self.assertAlmostEqual(A*.774/(g*bound)+B/((1-g)*bound),12.)
        self.assertGreaterEqual(opt,bound)
        self.assertAlmostEqual(.2*allowed,12*bound/opt+.2*opt-12)
        for h in range(1,100):
            self.assertGreaterEqual(A*.774/(h*.01*bound)+B/((1-h*.01)*bound),12.-1e-10)
        for row in r.read("flexibility"):
            if int(row["cycle"])==5 and float(row["mass_g"])==.774 and float(row["efficiency"])==.99:
                self.assertEqual(float(row["balanced_remaining_g"])<0,row["Tj_C"]=="125")

    def test_current_spread(self):
        for row in r.read("tolerance"):
            p = int(row["parallel"])
            path = float(row["path_mohm"])
            total = int(row["series"])*float(row["r_cell_mohm"])+path
            delta = path*float(row["max_path_R_deviation_pct"])*.01
            current = p*r.I/(1+(p-1)*(total-delta)/(total+delta))
            self.assertAlmostEqual(current,1.01*r.I)
            e = float(row["max_cell_independent_mV"])
            self.assertAlmostEqual((p-1)/p*2*int(row["series"])*e/total,.01*r.I)

    def test_exhaustion(self):
        # All healthy volts below 3 V. Flat analytic crossing.
        for eta in (.98,.99):
            for v in (2.,2.31,2.83):
                x = [(0.,v),(42.,v)]
                found = records.exhaustion(x,eta)
                coeff = (1-eta)*(239*v+4.3)
                self.assertAlmostEqual(found,42*coeff/(224*v+(1-eta)*(15*v+4.3)))
        for row in r.read("mismatch"):
            self.assertGreater(float(row["universal_lead_Ah"]),float(row["separate_loads_Ah"]))
            if row["peer_gain_Wh"]:
                self.assertGreater(float(row["peer_gain_Wh"]),float(row["peer_gain_lower_Wh"]))

    def test_song_crosscheck(self):
        for k,n,x,e,t,b in compare.cases():
            a = next(v for v in r.read("../extension/measurements") if v["study"]=="Song40"
                     and int(v["cycle"])==k and v["protocol"]=="4320"
                     and float(v["bus_V"])==3. and float(v["discard_below_V"])==0.)
            for key,expected in [("end_capacity",sum(x)),("tail",t),("discharge",e)]:
                self.assertAlmostEqual(float(a[key]),expected)
            self.assertLessEqual(b,t+1e-9)
            self.assertAlmostEqual(sum(y for _,y in f.buckets(k,n)),sum(x))
        for row in r.read("handoffs"):
            self.assertGreater(float(row["min_R_ohm"]),40*float(row["max_R_ohm"]))

    @unittest.skipUnless(os.getenv("F19_CELL"),"Song workbook")
    def test_raw(self):
        cache = Path(os.environ["F19_CELL"])
        records.replay(cache)
        # Independent quadrature of the common-bus indifference equation.
        p = records.cells(cache)[5]
        e = records.terminal(p)
        t = list(records.guards(p))[4][1]
        for eta in (.98,.99):
            cut = p[-1][0]-records.exhaustion(p,eta)
            remain = 0.
            for (q,v),(w,u) in zip(p,p[1:]):
                h = max(0.,min(w-cut,w-q))
                remain += h*(u+.5*h*(v-u)/(w-q))
            self.assertAlmostEqual(224*remain,(1-eta)*(224*t+15*(e-remain)+4.3*cut))

    @unittest.skipUnless(os.getenv("F19_PARTS"),"manufacturer documents")
    def test_parts(self):
        r.check("device",records.device(Path(os.environ["F19_PARTS"])),False)


if __name__=="__main__":
    unittest.main()
