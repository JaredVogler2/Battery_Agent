"""C60–62. Independent tiny examples, exact replay and stored bounds."""
import csv
from fractions import Fraction as Q
from itertools import product
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import rate_collapse as rc
import scaling_bounds as sb


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


class Tests(unittest.TestCase):
    def test_geometric_edges_and_endpoints(self):
        self.assertEqual(sb.squared_edges([1,2,4]),[Q(1,2),2,8,32])
        lo,hi = sb.envelope([1,2,4],[2,3,5],False)
        self.assertEqual((lo(2),hi(2)),(0,Q(1,2)))
        self.assertEqual((lo(9),hi(9)),(Q(1,2),1))
        with self.assertRaises(ValueError):
            sb.squared_edges([1,1,3])

    def test_joint_thresholds(self):
        # Enumerate all downsets via unions of rectangles, with response
        # depending separately on area and diffusion arguments.
        d = [1,2,4]
        a,b = [4,2,3],[2,4,5]
        slow,fast = sb.support(d,a,b,False)
        corners = [(Q(1,5),1),(2,2),(9,4),(7,18),(4,61),(30,18),(50,200)]
        for k in [Q(1,2),sb.LO,Q(19,20),sb.HI,Q(1),Q(2)]:
            for use in product((False,True),repeat=len(corners)):
                def total(w,r):
                    return sum(Q(m,sum(w)) for x,m in zip(d,w)
                               if any(on and r*x<=u and r*x*x<=v
                                      for on,(u,v) in zip(use,corners)))
                if k<=sb.HI:
                    self.assertLessEqual(sb.U*total(a,Q(1,10))+sb.V*total(a,Q(1,2))
                                         -total(b,k/10),slow)
                if k>=sb.LO:
                    self.assertLessEqual(total(b,10*k)-sb.N*total(b,k)
                                         -sb.M*total(a,10),fast)

    def test_feasible_masses(self):
        for k in (Q(1,5),Q(9,10),Q(1),Q(7,5)):
            # A common constant law, capacities in reported units.
            a = (Q(186),)*6
            b = (Q(186)/k,)*6
            result = sb.bounds(a,b,(Q(0),Q(0)),280)
            self.assertEqual(result['uniform_floor'],0)

    def test_inclusive_shift_cover(self):
        A = rc.build([1,2],[2,1],1,'label')
        B = rc.build([1,2],[1,3],2,'label')
        for l,u,h in [(0,Q(1),Q(1,4)),(Q(1,4),2,Q(1)),(1,None,Q(30))]:
            hull = rc.states(A,B,l,u)
            for row,dup in rc.states(A,B,h,h):
                self.assertEqual(row,dup)
                self.assertTrue(any(all(x<=v<=y for x,v,y in zip(a,row,b)) for a,b in hull))

    def test_single_group_lp(self):
        # Same load always gives the same prediction. The two observed
        # values 100 and 106 force exactly 3 absolute units of residual.
        data = [((Q(i),Q(i)),)*2 for i in (0,1)]
        low,high,n = rc.optimize(data,[Q(100),Q(106)],attain=True)
        self.assertEqual((low,high,n),(3,3,1))
        self.assertEqual(rc.replay(data,[Q(106),Q(100)],[1,-1],280),3)
        self.assertEqual(rc.outward(Q(1,7),True),'0.142858')
        self.assertEqual(rc.outward(Q(1,7)),'0.142857')

    def test_fixed_placement(self):
        basis = rc.witness([Q(1),Q(4)],[1],1,Q(1),[Q(3,2)],{'0':[1,2]})
        self.assertEqual(basis,[[1],[1],[Q(1,3)],[0],[0],[0]])
        with self.assertRaises(ValueError):
            rc.witness([Q(1),Q(4)],[1],1,Q(1),[Q(3,2)],{'0':[2,-1]})

    def test_exact_inverse(self):
        self.assertEqual(rc.exact_weights([[0,1],[3,1]],[2,3]),[Q(1,3),2])
        with self.assertRaises(ArithmeticError):
            rc.exact_weights([[1,1],[3,3]],[2,3])

    def test_saved_bounds(self):
        log = rows(rc.LOG)
        for row in rows(rc.OUTPUT):
            if row['scope']!='shifted':
                continue
            part = [u for u in log if all(u[k]==row[k] for k in ('location','power'))]
            self.assertEqual(part[0]['from_squared'],'0')
            self.assertEqual(part[-1]['to_squared'],'inf')
            for a,b in zip(part,part[1:]):
                self.assertEqual(a['to_squared'],b['from_squared'])
            self.assertEqual(min(Q(u['error_floor']) for u in part),Q(row['error_floor']))
            self.assertLessEqual(Q(row['error_floor']),Q(row['error_cap']))
        one,two = rows(rc.FIT)
        self.assertEqual((one['means'],one['pairs'],one['delete']),('1','0','0'))
        self.assertLess(Q(one['sum_heights']),217)
        self.assertGreater(Q(two['min_height']),0)
        for r in rows(sb.STRESS):
            if r['shares']=='rounded':
                self.assertEqual(r['excluded'],r['n'])
                self.assertGreater(Q(r['min_floor']),Q('.83'))

    @unittest.skipUnless(os.getenv('LI_FACET_WORKBOOK'),'workbook optional')
    def test_raw_workbook(self):
        p = Path(os.environ['LI_FACET_WORKBOOK'])
        for path,value in {**rc.summarize(*sb.read(p)[:4]),**sb.render(p)}.items():
            self.assertEqual(value,path.read_text(),path.name)


if __name__=='__main__':
    unittest.main()
