"""Offline checks. Optional primary-data and independent finite-element replay in README."""
import csv
from hashlib import sha256
from itertools import product
from math import sinh
from random import Random
import unittest
import study as s
import figure
import mismatch as mm
import allocation as a
from transport import Zone,cost,peak,minimum,uniform,local,smooth
from joint import stock_opt,UNIT,constant_min
from sparse import sparse,optimistic


def network(weights,links,c):
    """Unit terminal potential at node 0, solve a resistor graph by elimination."""
    n=len(weights)
    A=[[0.]*(n+1) for _ in weights]
    for i,w in enumerate(weights):
        A[i][i]=w*c
    for i,j,g in links:
        for u,v in ((i,j),(j,i)):
            A[u][v]-=g
            A[u][u]+=g
    A[0]=[1.]+[0.]*(n-1)+[1.]
    for k in range(n):
        A[k]=[v/A[k][k] for v in A[k]]
        for i in range(n):
            if i!=k:
                A[i]=[b-A[i][k]*t for b,t in zip(A[i],A[k])]
    u=[r[-1] for r in A]
    return 1./sum(w*t for w,t in zip(weights,u)),u


class Collector(unittest.TestCase):
    def test_pins_and_replay(self):
        with (s.HERE/'pins.csv').open() as f:
            for row in csv.DictReader(f):
                self.assertEqual(sha256((s.HERE/row['path']).read_bytes()).hexdigest(),row['sha256'])
        s.verify({'margin.svg':figure.draw()},False)
        for module in (s,mm,a):
            s.verify(module.report(),False)

    def test_primary(self):
        z=s.DATA['symmetric'][2]
        self.assertAlmostEqual(s.RHO*1e4,z['mean_abs_mV']/1.8,5)
        self.assertEqual(mm.N,499)
        self.assertEqual([r[k] for r,k in zip(s.DATA['polarity'],('green2','blue2','red2'))],
                         [201,202,202])
        self.assertEqual(len(s.DATA['interface']),8)
        self.assertAlmostEqual(s.DATA['recovery'][6]['lost_equiv'],1.8954165)
        self.assertAlmostEqual(a.S33['first'],455.981)
        self.assertAlmostEqual(a.S33['past_last']+a.S33['last'],20874.119)

    def test_reaction_and_duals(self):
        layers=s.menu()
        o=minimum(layers,.9)
        self.assertAlmostEqual(cost(o.design),o.lower)
        self.assertAlmostEqual(o.lower,68.0777,3)
        self.assertAlmostEqual(peak(o.design),1/.9)
        self.assertIsNone(minimum(layers,.95))
        self.assertEqual(minimum(layers,1/uniform(layers[-1].a)).lower,118)
        self.assertEqual(minimum(layers,.4).lower,27)
        for t in layers:
            self.assertAlmostEqual(peak([Zone(1.,t)]),uniform(t.a))
        for mass in (.1,1.2,5.):
            j=stock_opt(layers,mass)
            self.assertAlmostEqual(j.lower,cost(j.design)+peak(j.design)*mass/UNIT)
            for seq in product(layers,repeat=6):
                z=tuple(Zone(1/6,k) for k in seq)
                if peak(z)<=1/.9:
                    self.assertGreaterEqual(cost(z),o.lower-1.e-10)
                self.assertGreaterEqual(cost(z)+mass*peak(z)/UNIT,j.lower-1.e-10)

    def test_constant(self):
        for G in (0.,.1,10.,10000.):
            D=20.
            t,f=constant_min(2.,D,G)
            for x in (.1,.5,.9,1.,1.1,2.):
                self.assertGreaterEqual(UNIT*x*t+2.*uniform(D/(x*t+G)),f-1e-13)
        for A in (.01,1.,5.99,6.,6.01,200.):
            self.assertLess(smooth(A),uniform(A))
        self.assertEqual(smooth(6.),2.)

    def test_no_inactive_zone(self):
        for n in (6,15):
            z=s.L,s.W/n,.0001,1/s.R_BP,12000/18,s.RHO
            a,b=sparse(*z,N=50)
            u,v=sparse(*z,N=500)
            self.assertTrue(a<=u<=v<=b<=min(optimistic(*z)))
            self.assertAlmostEqual(u,.6367348 if n==6 else .9074373,6)
        self.assertEqual(sparse(1.,1.,1.,1.,2.,1.)[0],1/uniform(1/3))
        with self.assertRaises(ValueError):
            sparse(1.,1.,2.,1.,1.,1.)

    def test_nonlinear_shoot(self):
        # Integrate the actual nonlinear ODE from the far edge. Dimensionless
        # potential is eta/(rho*J). No tabs. Mean reaction is one.
        for name in ('step','guarded','reverse'):
            z=s.layout(s.menu(hot=True),name)
            for J in (2.,9.,20.):
                k=J*s.RHO/s.VT
                def advance(v):
                    i=0.
                    for l,(_,A) in z:
                        dt=l/200
                        for _ in range(200):
                            v+=dt*A*i/2
                            i+=dt*sinh(v*k)/k
                            v+=dt*A*i/2
                            if i>1.1:
                                return i,v
                    return i,v
                l,r=0.,1.
                for _ in range(40):
                    v=(l+r)/2
                    if advance(v)[0]<1:
                        l=v
                    else:
                        r=v
                ratio=sinh(advance(l)[1]*k)/k
                self.assertGreater(ratio,peak(z))
                if s.guard(z,J,mode='ideal')<=1:
                    self.assertLessEqual(ratio,1/s.TARGET)
        self.assertLess(s.guard(s.layout(s.menu(hot=True),'guarded'),9),1)
        self.assertGreater(s.guard(s.layout(s.menu(hot=True),'step'),9),1)

    def test_prefix_and_matching(self):
        d=[[.5,.5]]*3
        self.assertEqual(sum(mm.initial(d,[[1.,0.],[0.,1.]])),1.5)
        self.assertEqual(sum(mm.initial(d,d[:2])),1.)
        with self.assertRaises(ValueError):
            mm.initial(d,[])
        z=s.layout(s.menu(),'guarded')
        x=[(i+.5)/4000 for i in range(4000)]
        v=local(z,x)
        for k,eta in ((.7,1.),(1.02,1.),(1.15,.997),(.93,.999),(1.,.9)):
            y=local(s.scaled(z,k),x)
            num=sum(max(0.,i[0]-eta*j[0]) for i,j in zip(v,y))/len(x)
            self.assertAlmostEqual(num,mm.excess(z,k,eta),7)
        self.assertAlmostEqual(mm.threshold(z),.01357836,7)

    def test_contrast_bound_networks(self):
        # Include inactive internal conductors plus a reacting contacted node.
        rng=Random(1441)
        e=.02
        for _ in range(50):
            w=[rng.random() for i in range(6)]+[0.,0.]
            w=[v/sum(w) for v in w]
            links=[(i,rng.randrange(i),10**rng.uniform(-2,2)) for i in range(1,8)]
            links.extend((i,j,10**rng.uniform(-2,2)) for i,j in ((3,7),(5,7),(0,6)))
            g,v=network(w,links,1.)
            gm,_=network(w,links,1.-e)
            for _,b,f in a.history(.997,e):
                p=(f-b)/e
                lower=b*network(w,links,f/b)[0]
                upper=b+f*(g-1)
                val=(b+p)*g-p*gm
                self.assertLessEqual(lower,val+1.e-8)
                self.assertGreaterEqual(upper,val-1.e-8)
                for d in (-e,-e/2,0,e/2,e):
                    gp,u=network(w,links,1.+d)
                    for i in range(6):
                        self.assertLessEqual((b+p)*g*v[i]-p*gp*u[i],val+1.e-8)

    def test_long_horizon_counterexample(self):
        # Reaction only weakly coupled to a 0.1% remote patch. Off-domain
        # extrapolation of the 50-cycle upper bound underestimates by >70%.
        w=[.999,.001]
        links=[(0,1,.001)]
        g,v=network(w,links,1.)
        gp,u=network(w,links,1.01)
        far=500*g*v[1]-499*gp*u[1]
        self.assertAlmostEqual(far,1.741546436,8)
        self.assertGreater(far,1.7*(1+5.99*(g-1)))
        maximum=500*.01/1.01*(500/(499*1.01))**100
        self.assertLess(far,g*maximum)

    def test_transfer_work(self):
        # Independently integrate each part in s or the bus coordinate.
        for pattern in (a.Pattern(),a.Pattern(76,20.,20.,1700.,2)):
            n,u,v,t,k,m=pattern
            p=s.W/n
            a0,b=u*1.e-6/p,v*1.e-6/p
            cap=a.trial(pattern)
            axial=side=contact=wire=entry=0.
            N=20000
            for j in range(N):
                x=(j+.5)/N
                f=(1-x)*a0+x*b
                axial+=a.CONTROL/t*(s.L/k*x/f)**2*f
                side+=p*p/12*(s.R_BP*(1-f)**2+a.CONTROL/t*f*(x*(b-a0)/f)**2)
                contact+=a.RC/f
                y=p*(j+.5)/N
                current=min(p,max(0.,(y-p*(1-b)/2)/b))
                # Average over all complete pitches in the span.
                count=n//(2*m)
                wire+=s.S_CU*s.L/s.BUS*(current**2+p*current*(count-1)
                      +p*p*(count-1)*(2*count-1)/6)
                entry+=s.S_CU*s.L/k*s.BUS/k*(1-x)**2/b
            for num,ref in zip((axial,side,contact,wire,entry),cap):
                self.assertAlmostEqual(num/(N*s.RHO),ref,9)

    def test_input_assumption(self):
        a0,_,a1,_=a.recharge()
        self.assertGreaterEqual(min(a0["minimum_input_ratio"],a1["minimum_input_ratio"]),.99)
        self.assertLess(a0["uniform_Mg_upper"],2.2)
        self.assertGreater(a1["ideal_Mg_mg"],2.2)
        for row in a.DATA["charges"]:
            self.assertGreater(row["min_slack"],0)
            self.assertAlmostEqual(row["final_B"],20874.119-row["alpha"]*row["total_input"],6)
            self.assertAlmostEqual(row["final_F"],20874.119-.99*row["alpha"]*row["total_input"],6)

    def test_decision(self):
        row=a.test()
        self.assertAlmostEqual(row['total_upper'],2.78252985)
        self.assertGreater(row['mass_margin'],.015)
        self.assertLess(a.test(rc=1.e-5)['mass_margin'],0.)
        self.assertLess(a.test(regular_r=18.)['mass_margin'],0.)
        self.assertLess(a.test(film=2.4)['mass_margin'],0.)
        self.assertEqual(sum(r['margin_mV_at_40']>0 for r in a.transferred()),13)
        rr=list(a.imbalance())
        self.assertGreater(rr[0]['two_advantage'],.083)
        self.assertGreater(rr[10]['one_voltage_adv_mV'],.13)
        self.assertLess(rr[8]['one_advantage'],0.)
        with self.assertRaises(ValueError):
            list(a.history(eps=.03))
        with self.assertRaises(ValueError):
            a.trial(a.Pattern(count=5))


if __name__=='__main__':
    unittest.main()
