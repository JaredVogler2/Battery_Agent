"""Core numerical tests are offline and use only the Python standard library."""
from hashlib import sha256
from itertools import combinations
import os
from pathlib import Path
import unittest

import dose
import inventory as inv
import pouch
import profiles as pr
from retrieve import HERE,GEOM,read,verify,sources
import study


def floats(file,**conditions):
    matching=[r for r in read(file+'.csv') if all(r[k]==str(v) for k,v in conditions.items())]
    if len(matching)!=1:
        raise ValueError((file,conditions,len(matching)))
    return {k:float(v) for k,v in matching[0].items()
            if v and k!='basis' and not v[0].isalpha()}


class Profiles(unittest.TestCase):
    def test_nonmonotone_capacity(self):
        points=[(4.1,10),(4.,9),(3.,17)]
        c=pr.center(points)
        self.assertEqual(c[2][1],10)
        for pts in ([],[(2,3)],[(2.5,-1)],points[::-1],[(4,0)]):
            with self.assertRaises(ValueError):
                pr.center(pts)

    def test_linear(self):
        c=[(4.6,0),(2.2,120)]
        for cut,qty,expected in [(2.2,100,100),(3.6,100,50),(3.6,25,25),(2.2,None,120)]:
            q,e,v=pr.discharge(c,qty,cut)
            self.assertAlmostEqual(q,expected)
            self.assertAlmostEqual(v,4.6-.02*q)
            self.assertAlmostEqual(e,q*(4.6-.01*q))
        with self.assertRaises(ValueError):
            pr.discharge(c,121)
        with self.assertRaises(ValueError):
            pr.discharge(c,cut=1.5)

    def test_area_vs_voltage_integral(self):
        for (key,n),pts in pr.profiles().items():
            c=pr.center(pts)
            q,e,_=pr.discharge(c)
            alt=2.2*q+sum((v-w)*(x+y)/2 for (v,x),(w,y) in zip(c,c[1:]))
            self.assertAlmostEqual(e,alt)
            b=pr.bounds(pts,*pr.widths(key))
            self.assertLess(b['E_lo'],e)
            self.assertGreater(b['E_hi'],e)
            self.assertLess(b['avg_lo'],e/q)
            self.assertGreater(b['avg_hi'],e/q)
            for cut in (2.2,3.5,3.65,3.7):
                lo,hi=study.cut_bounds(pts,key,cut)
                actual=pr.discharge(c,cut=cut)[1]
                self.assertLessEqual(lo,actual)
                self.assertGreaterEqual(hi,actual)

    def test_equal_energy_at_deletion_extrema(self):
        # Discrete survival of any 3 of 5 one-unit packets.
        voltages=[4.2,4.,3.8,3.4,2.8]
        c=[(4.6,0.)]
        for j,v in enumerate(voltages):
            c.extend(((v,j),(v,j+1)))
        c.append((2.2,5.))
        for cut in (2.2,3.5):
            energies=[sum(v for v in group if v>=cut) for group in combinations(voltages,3)]
            lo,hi=study.conditional_work(c,3.,cut)
            self.assertAlmostEqual(lo,min(energies))
            self.assertAlmostEqual(hi,max(energies))

    def test_mismatch(self):
        a=floats('service',panel='KB',cycle=500,cut=3.5)
        b=floats('service',panel='KW',cycle=500,cut=3.5)
        self.assertGreater(a['E'],b['E'])
        self.assertLess(a['E_rescaled'],b['E_rescaled'])
        self.assertLess(a['E_edit_lo'],b['E_edit_hi'])
        self.assertGreater(a['E_edit_hi'],b['E_edit_lo'])
        gap=floats('integrated',reading='core',stress=1,panel='KB',cycle=500)
        self.assertGreater(gap['gap_lo'],8)
        for row in read('fade.csv'):
            f={k:float(v) for k,v in row.items() if k!='panel'}
            self.assertAlmostEqual(f['mean_fade_mV_cycle'],
                                   f['at_final_Q_mV_cycle']-f['tail_offset_mV_cycle'])
            self.assertAlmostEqual(f['energy_loss'],f['initial_tail_loss']+f['common_capacity_loss'])

    def test_integrated_prediction(self):
        data=pr.metrics()
        track=pr.capacities()
        for k in GEOM:
            t=study.sums(k,40,200,data,track)
            self.assertLess(t['interval_lo'],t['kWh_kg'])
            self.assertGreater(t['interval_hi'],t['kWh_kg'])
            self.assertLess(t['free_lo'],t['interval_lo'])
            self.assertGreater(t['free_hi'],t['interval_hi'])
            self.assertAlmostEqual(t['W_kg']*t['discharge_h'],t['kWh_kg']*1000)
            if k[0]=='Y':
                total=0.
                for n in range(40,201):
                    i=n//40*40
                    j=min(200,i+40)
                    total+=track[k,n]*((40-n+i)*data[k,i]['avg']+(n-i)*data[k,j]['avg'])/40
                self.assertAlmostEqual(total,t['kWh_kg']*1000)
        with self.assertRaises(ValueError):
            study.sums('YW',1,200,data,track)

    def test_process_gate(self):
        a=floats('cases',comparator='YB',offset_V=0,YW_yield=.95740594,ref_yield=1.)
        self.assertGreater(a['ratio'],1.30)
        self.assertLess(a['power_ratio'],1.)
        b=floats('cases',comparator='KW',offset_V=0,YW_yield=.95740594,ref_yield=1.05)
        self.assertLess(b['ratio'],1.)
        self.assertAlmostEqual(b['ratio']*1.05,b['critical_yield_ref'])
        self.assertAlmostEqual(b['inherited_current_YW_mAg']*b['YW_yield'],100.,5)
        self.assertGreater(floats('wash_gate',wash_yield=1.)['first_lo'],0.)
        self.assertLess(floats('wash_gate',wash_yield=.98)['first_lo'],0.)


class Stoichiometry(unittest.TestCase):
    def test_ratio(self):
        expected=(.132/.142)*88.289995/85.723711
        self.assertAlmostEqual(inv.maximum()[0],expected,6)
        self.assertAlmostEqual(inv.maximum(chain=False)[1],.132/.140)
        self.assertAlmostEqual(inv.maximum()[1],.132/.142)
        self.assertLess(inv.maximum(.01)[0],1.)
        self.assertGreater(inv.maximum(.02)[0],1.)

    def test_attaining_witnesses(self):
        for r in read('route.csv'):
            f={k:float(v) for k,v in r.items()}
            e=f['ratio_error']
            R=int(f['rounding'])
            chain=f['intermediate']
            a=f['a_at_cap']
            self.assertTrue(0<a<=1)
            self.assertLess(f['W_utilization'],1)
            self.assertAlmostEqual(f['Y_cap'],f['output_g']/f['feed_g'])
            for k in inv.HOST:
                raw=f['feed_'+k]
                out=f['output_'+k]
                m=inv.C if chain else inv.P
                r0=0 if k=='Mn' else R*.0005
                w=0 if k=='Mn' else e
                self.assertLessEqual(abs(raw-inv.F[k]),inv.F[k]*w+r0+1e-7)
                self.assertLessEqual(abs(out/a-inv.P[k]),inv.P[k]*w+r0+1e-7)
                self.assertGreaterEqual(raw+1e-7,max(out,a*(m[k]*(1-w)-r0)))
                self.assertLessEqual(out,a*(m[k]*(1+w)+r0)+1e-7)

    def test_matched_feed(self):
        for recipe,cap in [('nominal',.13/.135),('carbonate',.8/6/.135)]:
            y,h,a,_,_=inv.feed_limit(recipe)
            self.assertAlmostEqual(h,cap)
            self.assertAlmostEqual(a,h*.132/.142)
            self.assertAlmostEqual(y,a*88.289995/85.2839)
            self.assertGreater(inv.feed_limit(recipe,.005)[0],y)
        f=floats('equivalent',recipe='nominal',ratio_error=0,rounding=0,O_error=0)
        self.assertGreater(f['critical_K_yield'],1.)
        self.assertLess(f['critical_K_yield_alt'],1.)

    def test_tungstate(self):
        t=floats('kong_basis',basis='5g_per100LRMO',W_held_for_other_fraction=0)
        self.assertAlmostEqual(t['max_layered_units'],.05*85.2839/261.716/.03)
        self.assertLess(t['max_layered_units'],.55)
        self.assertGreater(floats('kong_basis',basis='5mol_per100LRMO',
                                  W_held_for_other_fraction=0)['mol_LWO'],.03)


class MatchedAndPouch(unittest.TestCase):
    def test_dose_bound(self):
        for p in dose.curves().values():
            c=pr.center(p)
            for qty in (90.,125.,140.,180.,210.):
                hot=dose.prefix_max(c,qty)
                self.assertLess(hot,4.6*qty)
                self.assertGreaterEqual(dose.generous(p,qty,1),hot-1e-9)
        self.assertLess(floats('dose_comparison',S15_label=6)['max_abs_gap_vs_YW'],2.)

    def test_pouch_mass(self):
        self.assertAlmostEqual(pouch.ACTIVE,.548856)
        self.assertAlmostEqual(pouch.SI,.189)
        first=floats('pouch_integrated',panel='E1',stress=1)
        self.assertTrue(first['Q_lo']<125.2<first['Q_hi'])
        self.assertTrue(first['E_lo']<543*(pouch.ACTIVE+pouch.SI)<first['E_hi'])
        self.assertLess(first['E_hi'],543*pouch.FILMS)
        self.assertAlmostEqual(first['two_films_Whkg'],first['E_mWh']/1.224)
        stressed=floats('pouch_integrated',panel='F0333',stress=1)
        self.assertGreater(stressed['Q_lo'],float(read('pouch_cycles.csv')[0]['Q_mAh'])+1.5)

    def test_pouch_integral(self):
        data=read('pouch_cycles.csv')
        self.assertEqual([int(r['cycle']) for r in data],list(range(1,101)))
        q=[float(r['Q_mAh']) for r in data]
        p=floats('pouch_total',stress=1)
        self.assertAlmostEqual(sum(q)/1000,p['total_Ah'])
        d=floats('pouch_integrated',panel='F0333',stress=1)
        self.assertAlmostEqual(p['scaled_Wh'],p['total_Ah']*d['Vbar'],6)
        self.assertGreater(p['remove_low_Wh'],p['scaled_Wh'])
        self.assertGreater(p['scaled_Wh'],p['remove_high_Wh'])
        self.assertGreater(p['last_coupled_best'],p['last_best_retained'])
        self.assertLess(floats('pouch_total',stress=2)['last_coupled_best'],.75)
        self.assertGreater(floats('pouch_total',stress=4)['last_coupled_best'],.80)

    def test_nested_subsets(self):
        v=[4.15,3.72,3.45,2.84,2.35,1.7]
        c=[(4.4,0.)]
        for j,w in enumerate(v):
            c.extend(((w,j),(w,j+1)))
        c.append((1.5,6.))
        for k in (1,2,3):
            best=max(sum(L)/sum(A) for A in combinations(v,4) for L in combinations(A,k))
            h,t=pouch.subset(c,4,k)
            self.assertAlmostEqual(best,h/(h+t))
        with self.assertRaises(ValueError):
            pouch.subset(c,7,3)
        self.assertLess(floats('nested',stress=2)['max_retained'],.76)
        self.assertGreater(floats('nested',stress=2)['min_gain_after_100mV_V'],.1)

    def test_coupled_extremes(self):
        for key,pts in pouch.profiles().items():
            c=pr.center(pts,1.5,4.4)
            q,e,_=pr.discharge(c,cut=1.5)
            fstar=pouch.need_fraction(c)
            self.assertAlmostEqual(pr.discharge(c,q*fstar,cut=1.5)[1]/e,.8)
            for s in (1,2):
                dx,dv=pouch.widths(key,s)
                for f in (.3,.5,.7,.95):
                    upper,gain=pouch.coupled(pts,dx,dv,q-dx,q+dx,f)
                    hot=pr.discharge(c,q*f,cut=1.5)[1]
                    self.assertGreaterEqual(upper,hot/e)
                    self.assertLessEqual(gain,max(0,(.8*e-hot)/(f*q)))


class Replay(unittest.TestCase):
    def test_pins(self):
        for r in read('pins.csv'):
            if r['file'].endswith('.csv'):
                self.assertEqual(r['sha256'],sha256((HERE/r['file']).read_bytes()).hexdigest())

    def test_all_results(self):
        verify(study.outputs())

    @unittest.skipUnless(os.getenv('F19_YIELD'),'optional pinned source files')
    def test_sources(self):
        verify(sources(Path(os.environ['F19_YIELD'])))


if __name__=='__main__':
    unittest.main()
