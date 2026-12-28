"""Run python3 -B test_fractions.py. Set F19_FRACTIONS for local primary PDFs/XML."""
import os
import unittest
from hashlib import sha256
from itertools import product
from random import Random
import protocol as p
import fraction_sources as s


class FractionTest(unittest.TestCase):
    def test_sources(self):
        for name,digest in [
            ('wash_icp','044a22f5dcb7b5c3b22581e506fb6388a0e9df18fe1eee2566cb69484e810b0c'),
            ('wash_bracket','83c24e2410f9a2a04242af798b041b14c8a635315399c2ab1e7d4f0ec30a6994')]:
            self.assertEqual(sha256((s.ROOT.parent/(name+'.csv')).read_bytes()).hexdigest(),digest)
        self.assertAlmostEqual(p.BASIS,89.457718)
        self.assertAlmostEqual(p.R,11800/89.457718)
        self.assertAlmostEqual(p.R/2/p.WP,.472)
        self.assertAlmostEqual(p.L/2/(p.WP+p.W),.021/.0342)
        self.assertAlmostEqual(p.W*p.M_TUNG/1000,13.45768288,6)

    @unittest.skipUnless(os.environ.get('F19_FRACTIONS'),'provide st.pdf, owcam2.pdf and diehl.xml')
    def test_replay(self):
        s.replay(os.environ['F19_FRACTIONS'])

    def test_tables(self):
        for name,fn in p.GENERATORS.items():
            self.assertEqual((s.ROOT/(name+'.csv')).read_text(),s.serialize(fn()),name)
        self.assertEqual(len(s.read('hartmann_graphite.csv')),32)
        self.assertEqual(len(s.read('hartmann_kinetics.csv')),27)
        self.assertAlmostEqual(p.cumulative_timing(70)[0],62.032/141.95)
        self.assertAlmostEqual(p.cumulative_timing(90)[1],145.956/181.376)
        a,b=p.empirical()
        self.assertTrue(100<a['TM_umol']/b['TM_umol']<101)
        self.assertTrue(1<a['Li_umol']/b['Li_umol']<1.01)
        self.assertEqual(float(s.read('oswald.csv')[2]['LiOH_mM'])*5,145.)

    def test_inversion_and_carry(self):
        rng=Random(137)
        for _ in range(100):
            v=[rng.uniform(2,5) for j in range(4)]
            h=[rng.uniform(.1,1.5) for j in v]
            x,y=([rng.uniform(.1,10) for j in v] for _ in range(2))
            cx,fx,rx=p.liquid(x,v,h)
            cy,fy,ry=p.liquid(y,v,h)
            self.assertAlmostEqual(sum(x),sum(fx)+rx)
            self.assertAlmostEqual(sum(y),sum(fy)+ry)
            for a,b in zip(x,p.recover(cx,v,h)):
                self.assertAlmostEqual(a,b)
            prev=0.
            for i,f in enumerate(v):
                r=h[i]/(f+(h[i-1] if i else 0.))
                a=sum(x[:i+1])/sum(x)-sum(y[:i+1])/sum(y)
                b=sum(fx[:i+1])/sum(x)-sum(fy[:i+1])/sum(y)
                self.assertAlmostEqual(b,(1-r)*a+r*prev)
                prev=b

    def test_sign_reversal_and_reuptake(self):
        v,h=[1.]*3,[.5]*3
        x,y=[.8,.01,.19],[.2,.65,.15]
        fx,fy=(p.liquid(arr,v,h)[1] for arr in (x,y))
        self.assertLess(sum(x[:2]),sum(y[:2]))
        self.assertGreater(sum(fx[:2]),sum(fy[:2]))
        self.assertIsNone(p.odds([5,2,.01],[1,1,1],2))
        self.assertIsNone(p.odds([5,2,1],[1,1,1],2,w_floor=1.1))
        self.assertRaises(ValueError,p.odds,[1]*3,[1]*3,0)
        self.assertRaises(ValueError,p.excess,[float('nan')]*3,[1]*3,1)
        self.assertRaises(ValueError,p.liquid,[1,-100,0])
        self.assertRaises(ValueError,p.liquid,[1,2,3],h=[6,0,0])

    def test_all_corners_independent(self):
        # Brute force on measured filtrates and held masses without using
        # p.recover, p.corners or monotonicity. 2^13 worlds per split.
        for k in (1,2):
            w,l=(p.liquid(z)[0] for z in next(p.scenarios())[1:])
            os,rs,ws=[],[],[]
            for signs in product((-1,1),repeat=13):
                v=[5+.02*t for t in signs[:3]]
                h=[.25+.05*t for t in signs[3:5]]+[.25]
                filtrate=[v[0]-h[0],v[1]+h[0]-h[1],v[2]+h[1]-h[2]]
                def mass(z,offset):
                    c=[m/(1+.05*t)/(1+.02*signs[11+(offset==8)])
                       for m,t in zip(z,signs[offset:offset+3])]
                    actual=[a*b for a,b in zip(c,filtrate)]
                    early=sum(actual[:k])+c[k-1]*h[k-1]
                    late=sum(actual[k:])+c[-1]*h[-1]-c[k-1]*h[k-1]
                    return early,late
                a,b=mass(w,5)
                c,d=mass(l,8)
                os.append((a/c)/(b/d))
                rs.append(d-2*b)
                ws.append(a/(a+b))
            for values,limits in [(os,p.odds(w,l,k)),(rs,p.excess(w,l,k)),
                                  (ws,p.shares(w,k))]:
                self.assertAlmostEqual(min(values),limits[0])
                self.assertAlmostEqual(max(values),limits[1])

    def test_effluent_gains_and_lockstep(self):
        for key,w,l in p.scenarios():
            x,y=p.liquid(w)[0],p.liquid(l)[0]
            for k in (1,2):
                a=p.odds(x,y,k)
                b=p.odds([z*7 for z in x],[z*.2 for z in y],k)
                for i,j in zip(a,b):
                    self.assertAlmostEqual(i,j)
                true=p.odds(x,y,k,0,0,0)[0]
                sign=(sum(w[:k])*sum(l[k:])-sum(w[k:])*sum(l[:k]))
                for factor in (0,2,6):
                    z=[li-factor*wi for li,wi in zip(l,w)]
                    self.assertAlmostEqual(sum(w[:k])*sum(z[k:])-sum(w[k:])*sum(z[:k]),sign)
                if 'lockstep' in key or key=='salt_only':
                    self.assertAlmostEqual(true,1.)
            if key=='salt_only':
                lo,hi=p.excess(x,y)
                self.assertTrue(lo<0<hi)
            else:
                self.assertAlmostEqual(sum(l)-2*sum(w),p.R)

    def test_conductivity_alternatives(self):
        rows=list(p.conductivity())
        for start in range(0,len(rows),6):
            a=rows[start:start+3]
            b=rows[start+3:start+6]
            for first,second in zip(a,b):
                self.assertAlmostEqual(first['normalized_signal'],second['normalized_signal'])
                self.assertGreater(min(second['W_net'],second['R_net']),0)
                if first['end_min']<60:
                    self.assertTrue(first['D']>0>second['D'])
            self.assertAlmostEqual(sum(r['W_net'] for r in b),p.W)
            self.assertAlmostEqual(sum(r['Li_net'] for r in b),p.L)

    def test_replacement_counterexample(self):
        data=list(p.pulses())
        for a,b in zip(data[::2],data[1::2]):
            self.assertAlmostEqual(a['net_umol'],b['net_umol'])
            self.assertAlmostEqual(a['mobile_umol'],b['mobile_umol'])
            self.assertGreater(a['p6'],b['p6'])
            for r in (a,b):
                flow=r['mobile_umol']
                uptake=r['I_umol']-flow*(r['p6']-p.P0)/(p.P1-p.P0)
                self.assertAlmostEqual(uptake,r['uptake_umol'])
                self.assertTrue(r['old_low']<=r['old_net_umol']<=r['old_high'])
                self.assertTrue(r['uptake_low']<=uptake<=r['uptake_high'])
            if a['Li_in_mM']==15:
                self.assertLess(a['old_high'],b['old_low'])
                self.assertLess(a['uptake_high'],b['uptake_low'])
            if a['Li_in_mM']==100:
                self.assertLess(a['min_readout_gap'],0)
        self.assertRaises(ValueError,p.li_bounds,10,0,11,.001)

    def test_pulse_ceiling_direct(self):
        for row in p.pulses():
            if row['model']!='replaced':
                continue
            q=row['error_scale']
            a=row['net_umol']+row['carry_umol']
            r=row['uptake_umol']
            for I,gap in [(row['max_dose_mM']*5,0),(row['I_umol'],row['min_readout_gap'])]:
                values=[]
                for u in [0,r]:
                    readings=[((a+u)*(p.P0+x*q*p.D0)+(I-u)*(p.P1+y*q*p.D1))/(a+I)
                              +z*q*p.DREAD for x,y,z in product((-1,1),repeat=3)]
                    values.append(readings)
                self.assertAlmostEqual(min(values[0])-max(values[1]),gap)
        self.assertEqual(round((.4956-p.P0)/(p.P1-p.P0),2),.48)
        self.assertEqual(round((.3104-p.P0)/(p.P1-p.P0),2),.27)
        self.assertLess((.0677-p.P0)/(p.P1-p.P0),0)

    def test_hydration_exact_mimic(self):
        for row in p.labels():
            n=row['H_aim_umol']
            rr=row['label_atom_excess']
            self.assertAlmostEqual(n*(p.M['Li']+p.M['O']/2)/1000-row['matched_water_mg'],
                                   row['element_loss_mg'])
            self.assertAlmostEqual((row['D_signal_umol']-2*row['O18_hydration_umol'])/rr,0)
            self.assertAlmostEqual(3*row['error_each_max_umol_for_midpoint']/rr,n/2)
            self.assertAlmostEqual(2*2*p.N*row['independent_O_exchange_pct_to_midpoint']/100,n/2)

    def test_capture_discriminator(self):
        for row in p.capture():
            e=row['solid_error']
            mx={r['element']:r['feed_umol']*(1+e)-r['product_umol']*(1-e) for r in p.inventory()}
            allowed=2*mx['W']+row['Li_per_TM']*sum(mx[j] for j in p.TM)
            carb=row['carbonate_wt_pct']*1e4/p.M_CARB
            self.assertAlmostEqual(row['Li_solution_low']-allowed-2*carb,row['margin'])
            self.assertEqual(row['margin']>0,e<row['error_to_erase'])

    def test_paired(self):
        for r in p.paired():
            self.assertAlmostEqual(r['margin']+r['sham_upper'],r['sham_tie'])
        self.assertEqual(p.win_prob(12,.5,10),79/4096)
        self.assertEqual(p.win_prob(12,.5,10),sum(sum(x)>=10 for x in product((0,1),repeat=12))/4096)

    def test_decision(self):
        for row in p.yield_gate():
            y=row['ideal_Y']*(1-row['extra_cut_loss'])
            self.assertAlmostEqual(y*row['E_tie_no_wash_Whkg'],595.93340494)
            if row['stop_min']==60:
                self.assertAlmostEqual(row['E_tie_hour_Whkg'],681.83243824)
        r=next(p.graphite())
        d=r['absolute_err_to_tie']
        self.assertAlmostEqual((218.43-d)/(150.46+d),(197.70+d)/(196.31-d))
        self.assertAlmostEqual(r['ratio'],(218.43/197.70)/(150.46/196.31))
        self.assertAlmostEqual(r['ratio']*((1-r['relative_err_to_tie'])/(1+r['relative_err_to_tie']))**2,1)
        q={(r['series'],r['cycle']):float(r['q_mAhg']) for r in s.read('hartmann_graphite.csv')}
        for cycle in s.CYCLES:
            self.assertGreater(q['thin',str(cycle)],q['post',str(cycle)])


if __name__ == '__main__':
    unittest.main()
