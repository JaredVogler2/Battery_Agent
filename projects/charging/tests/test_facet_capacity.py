"""C56–57. Small independent extrema and saved-statistic tests, no workbook needed."""
import csv
import os
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'scripts'))
import facet_capacity as m


def chord(points,x):
    """Brute force all mixtures of two threshold responses."""
    values = [v for u,v in points if x==u]
    for (u,v),(w,z) in combinations(sorted(points),2):
        if u<=x<=w and w>u:
            values.append(v+(z-v)*(x-u)/(w-u))
    return max(values)


def optimum(pairs,env):
    """Independently enumerate vertices of the two-gain linear program."""
    lines = [t for pair in pairs for t in m.constraints(pair,env,1)]
    lines.extend([(-1,0,0),(0,-1,0),(1,0,2),(0,1,2)])
    values = []
    for (a,b,c),(d,e,f) in combinations(lines+[(1,1,2),(1,-1,0)],2):
        det = a*e-b*d
        if det:
            x,y = Q(c*e-f*b,det),Q(f*a-c*d,det)
            if all(g*x+h*y<=k for g,h,k in lines):
                values.append(max(abs(x-1),abs(y-1)))
    return min(values)


def saved(key):
    with (m.OUT/('facet_'+key+'.csv')).open() as f:
        return list(csv.DictReader(f))


class FacetTests(unittest.TestCase):
    def setUp(self):
        self.a = m.normalized([1,5,2])
        self.b = m.normalized([4,1,3])

    def test_all_orderings(self):
        a,b = self.a,self.b
        shared = [(sum(a[:i]),sum(b[:i])) for i in range(4)]
        free = []
        for directions in product([0,1],repeat=3):
            path = list(shared)
            for i,d in enumerate(directions):
                path.append((sum(a[:i+d]),sum(b[:i+1-d])))
            free.append(path)
        arbitrary = [(sum(u*w for u,w in zip(a,g)),sum(v*w for v,w in zip(b,g)))
                     for g in product([0,1],repeat=3)]
        for key,paths in [('shared',[shared]),('free',free),('unordered',[arbitrary])]:
            chain = m.envelopes(a,b,key)[0]
            for i in range(21):
                x = Q(i,20)
                self.assertEqual(m.ceiling(chain,x,1),max(chord(path,x) for path in paths))

    def test_perturbed_weights(self):
        # Exhaust all integral vertices of a rounding box with a fixed sum.
        a,b = (0,5,5),(5,3,2)
        def options(w):
            return [m.normalized(h) for h in product(*(range(max(0,u-1),u+2) for u in w))
                    if sum(h)==10]
        extreme = m.envelopes(m.normalized(m.extreme(a,False,False,10)),
                              m.normalized(m.extreme(b,True,False,10)),'free')[0]
        for i in range(11):
            x = Q(i,10)
            support = max(m.ceiling(m.envelopes(u,v,'free')[0],x,1)
                          for u,v in product(options(a),options(b)))
            self.assertEqual(m.ceiling(extreme,x,1),support)

    def test_gain_program(self):
        for name in ('free','shared','unordered','BAA'):
            chains = m.envelopes(self.a,self.b,name)
            for pairs in ([(Q(1,3),Q(4,5))],[(Q(1,4),Q(7,8)),(Q(9,10),Q(1,3))]):
                self.assertEqual(m.distance(m.correction(pairs,chains,1)),optimum(pairs,chains))
        equal = m.envelopes(self.a,self.a,'shared')
        # A common fixed gain per sample cannot remove unequal high/low ratios.
        self.assertEqual(m.distance(m.correction([(Q(1),Q(1)),(Q(1,2),Q(1))],equal,1)),1)

    def test_ties_with_capacity_error(self):
        chains = m.envelopes(self.a,self.a,'shared')
        for x,y in [(Q(44),Q(55)),(Q(55),Q(44)),(Q(55),Q(55))]:
            pct,offset = m.per_pair(x,y,chains,Q(280))
            self.assertEqual(pct,100*abs(x-y)/(x+y))
            self.assertEqual(offset,abs(x-y)/2)

    def test_response_difference(self):
        # Explicit capacities at two bins. B has more small particles.
        a,b = m.normalized([1,3]),m.normalized([3,1])
        chain = m.envelopes(a,b,'shared')[0]
        for i in range(1,10):
            d = Q(i,10)
            # g_A = (1-d,0), g_B = (1,d), with a gap d everywhere.
            x,y = (1-d)/4,(3+d)/4
            self.assertEqual(m.vertical(chain,x,y,1),d)
        self.assertEqual(m.vertical(chain,Q(1,4),Q(1,2),1),0)

    def test_ties_on_shift(self):
        # All A at d=1, B at d=2. At s=1/3 the effective rates are
        # identical. Any larger correction enables a jump between them.
        a,b = [Q(1),Q(0)],[Q(0),Q(1)]
        keys = m.order_keys([1,2],1,False)
        self.assertEqual(m.ceiling(m.shifted_hull(keys,a,b,Q(1,3)),80),80)
        self.assertEqual(m.ceiling(m.shifted_hull(keys,a,b,Q('0.334')),80),280)
        l,h = m.coupled_limit(keys,a,b,(Q(50),Q(140)))
        self.assertLessEqual(l,Q(1,3))
        self.assertGreater(h,Q(1,3))
        edge = m.order_keys([1,2],2,True)
        self.assertEqual(edge[0][0],edge[1][1])
        self.assertEqual(m.coupled_limit(edge,a,b,(Q(50),Q(140)))[0],0)

    @unittest.skipUnless(os.environ.get('LI_FACET_WORKBOOK'),'optional independent LP check')
    def test_workbook_lp(self):
        """Check the full-size nominal witnesses with direct response variables."""
        import numpy as np
        import openpyxl
        from scipy.optimize import linprog
        book = openpyxl.load_workbook(os.environ['LI_FACET_WORKBOOK'],read_only=True,data_only=True)
        try:
            g = list(book['Supplementary Fig. 23'].values)[2:]
            z = list(book['Supplementary Fig. 17'].values)[2:]
        finally:
            book.close()
        p,q = (np.array([r[i] for r in z]) for i in (1,4))
        p,q = p/p.sum(),q/q.sum()
        obs = np.asarray([[r[i] for i in (1,3,5,7,9,12,14,16,18,20)] for r in g])
        obs = obs.reshape(7,10,2,5).mean(axis=(1,3))
        for mode in ('shared','free','unordered'):
            if mode=='free':
                a,b = np.zeros(200),np.zeros(200)
                for i in range(100):
                    k = int(i<52)
                    a[2*i+k],b[2*i+1-k] = p[i],q[i]
            else:
                a,b = p,q
            n = len(a)
            count = n*7+3
            mat = np.zeros((7*(n-1)+4,count))
            eq = np.zeros((14,count))
            # Seven monotone response vectors, two fixed corrections and a
            # maximum allowed deviation. No cumulative hull calculations.
            for j,(x,y) in enumerate(obs):
                sl = slice(j*n,(j+1)*n)
                eq[2*j,sl],eq[2*j+1,sl] = a,b
                eq[2*j,-3],eq[2*j+1,-2] = -x,-y
                if mode!='unordered':
                    mat[j*(n-1):(j+1)*(n-1),sl] = np.diff(np.eye(n),axis=0)
            mat[-4:,-3:] = [[1,0,-1],[-1,0,-1],[0,1,-1],[0,-1,-1]]
            rhs = np.zeros(len(mat))
            rhs[-4:] = [1,-1,1,-1]
            out = linprog([0]*(count-1)+[1],mat,rhs,eq,np.zeros(14),
                          bounds=[(0,280)]*(count-3)+[(0,2)]*3)
            self.assertTrue(out.success)
            row = next(r for r in saved('correction') if r['weights']=='nominal'
                       and r['diameters']==mode)
            self.assertAlmostEqual(100*out.fun,float(row['upper_pct']))

    def test_exported_arithmetic(self):
        rows = saved('capacity')
        self.assertEqual(len(rows),140)
        for r in rows:
            x,y,z = [float(r[k]) for k in ('conditional_bound','observed_gap','residual')]
            self.assertLessEqual(x,float(r['global_bound'])+1e-8)
            self.assertAlmostEqual(y-x,z)
            if r['rate']=='10':
                self.assertGreater(z,17)
        for r in saved('correction'):
            self.assertLessEqual(float(r['lower_pct']),float(r['upper_pct']))
            if r['weights']=='nominal':
                self.assertEqual(r['lower_pct'],r['upper_pct'])
        for r in saved('coupled'):
            self.assertEqual(Q(r['feasible_pct'])-Q(r['infeasible_pct']),Q('0.00001'))
        for r in saved('sensitivity'):
            self.assertGreater(Q(r['required_response_gap']),9)
        for r in saved('retention'):
            self.assertGreater(Q(r['min_pair_gap_pp']),24)
        for r in saved('audit'):
            if r['panel']=='4g':
                self.assertLess(Q(r['max_vs_isotropic_1']),Q('.005'))
            else:
                self.assertEqual(r['n'],r['duplicated_points'])


if __name__=='__main__':
    unittest.main()
