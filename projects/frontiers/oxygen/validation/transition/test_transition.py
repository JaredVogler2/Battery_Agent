"""Standard library checks. No external downloads."""
import random
import unittest
from controls import TI, TDK, RATING, rows, split, split_limit, pmp, lerp, min_margin
from replay_transition import duty, metrics, comparator, observation_test
from transfer import (load_current, lag_curve, lag_error, allowable_tau, reverse_current,
                      tolerance, outputs, event, LIFT)
from evidence import save


class Evidence(unittest.TestCase):
    def test_rounding(self):
        audit=rows("check_rounding.csv")
        self.assertEqual(sum(int(r["raw_match"]) for r in audit),10)
        self.assertEqual(sum(int(r["shared_match"]) for r in audit),40)
        for r in rows("ti.csv"):
            j=float(r["load_A"])-.005*(float(r["nominal_V"])>42)
            pct=100*j*float(r["Vout"])/(float(r["A"])*float(r["Vin"]))
            self.assertLess(abs(pct-float(r["reported_pct"])),.005)

    def test_support(self):
        for x in (11.7,13.497):
            for v in (42.,45.,48.,49.06):
                loss,lo,hi=pmp(v,x)
                self.assertTrue(lo<=loss<=hi)
        self.assertGreater(min_margin(11.7,1,28),.10)
        self.assertLess(min_margin(11.7,1,26.88),0)
        self.assertLess(min_margin(13.497,.97,28),0)
        self.assertLess(split_limit(48),600.)
        with self.assertRaises(ValueError):
            pmp(40.,11.7)
        with self.assertRaises(ValueError):
            split(46.,13.497)

    def test_matching_envelope(self):
        rng=random.Random(19)
        for key in ("efficiency","loss"):
            a,b=TDK[key,10],TDK[key,24]
            self.assertTrue(all(x==sorted(x) for x in (a,b)))
            count=0
            for _ in range(500):
                v=rng.uniform(32.,48.)
                s=(v/2-10)/14
                p=rng.uniform(a[0][0],a[-1][0])
                q=(v*11.7/2-(1-s)*p)/s
                if b[0][0]<=q<=b[-1][0]:
                    count+=1
                    central,lo,hi=split(v,11.7,key)
                    y=2*((1-s)*lerp(a,p)+s*lerp(b,q))
                    self.assertLessEqual(lo-1e-9,y)
                    self.assertLessEqual(y,hi+1e-9)
                    self.assertTrue(lo<=central<=hi)
            self.assertGreater(count,100)

    def test_scope_and_soa(self):
        lo,mean,hi=rows("cold.csv")
        self.assertLess(float(lo["Q_mC"]),float(mean["Q_mC"]))
        self.assertGreater(float(hi["Q_mC"]),float(mean["Q_mC"]))
        self.assertAlmostEqual(48*float(mean["Q_mC"])/1000,float(mean["rail48_J"]))
        self.assertLess(float(hi["peak_A"]),9.88)
        self.assertGreater(float(rows("soa.csv")[1]["plot_10ms_A"]),40)


class Transfer(unittest.TestCase):
    def test_energy_balance(self):
        calculated=list(outputs())
        save("transfer.csv",calculated,False)
        self.assertEqual(len(calculated),7)
        for r in calculated:
            self.assertLess(abs(r["residual_uJ"]),.20)
            self.assertGreater(r["vertex_floor_V"],48)
            self.assertLess(r["vertex_ceiling_V"],70)
            self.assertGreater(r["vertex_cap_mF"],1)
            self.assertLess(r["vertex_module_W"],60)
            self.assertGreater(r["pass_J"],.05)
        bad=event(49.06,13.497,0,2,cap=.002,samples=120)
        self.assertLess(bad["min_load_A"],0)

    def test_kcl(self):
        for s in (0.,.25,.5,.85,1.):
            j=load_current(38.,11.7,2,1,s,5.,.86)
            aux=(2*j+s*j+1.2*(1-s))*5/(38*.86)
            self.assertAlmostEqual(11.7,j+aux)

    def test_lag(self):
        curve=lag_curve(49.06,13.497,0,2)
        self.assertEqual(curve,sorted(curve))
        self.assertTrue(22e-6<allowable_tau(curve)<23e-6)
        self.assertAlmostEqual(lag_error(curve,allowable_tau(curve)),.1,7)
        self.assertAlmostEqual(lag_error(curve,100e-6),
                               lag_error(lag_curve(49.06,13.497,0,2,1200),100e-6),5)
        self.assertAlmostEqual(lag_error(curve,10e-6),lag_error(curve,100e-6,.0075))

    def test_stuck_return(self):
        for delta in (5,10):
            self.assertAlmostEqual(reverse_current(delta,tolerance(delta,100e-9)),.1)
            self.assertAlmostEqual(reverse_current(delta,LIFT),.5*LIFT*delta/100e-9)
            self.assertGreater(reverse_current(delta,100e-6),10)


class MatchedDuty(unittest.TestCase):
    def test_warmup_penalty(self):
        trace=[(0.,68.),(8.,50.),(10.,32.)]
        s=duty(trace,11.7)
        self.assertLess(s["base_loss_Wh"],s["warm_loss_Wh"])
        self.assertLess(s["warm_loss_Wh"],s["all_ready_loss_Wh"])
        self.assertTrue(any(r["too_late"] for r in observation_test(trace,11.7)))
        c=comparator(s)
        eta=c["low_pivot_pct"]/100
        y=.98*(s["ti_center"]+(1-eta)*s["low_Wh"]-s["warm_loss_Wh"])
        self.assertAlmostEqual(y,s["event_Wh"]+s["extra_Wh"])

    def test_saved(self):
        self.assertEqual(sum(int(r["too_late"]) for r in rows("sampled.csv")),6)
        for r,c,u in zip(rows("readiness.csv"),rows("comparison.csv"),rows("uncertainty.csv")):
            self.assertAlmostEqual(float(r["tail_Wh"]),float(c["high_Wh"])+float(c["low_Wh"]),5)
            self.assertGreater(float(r["min_lead_s"]),8)
            self.assertLess(float(r["always_vs95_Wh"]),-70)
            self.assertLess(float(u["vs98_high"]),0)
            if c["vs_TDK_Wh"]:
                self.assertLess(float(u["vs_TDK_low"]),0)
                self.assertGreater(float(u["vs_TDK_high"]),0)
            else:
                self.assertLess(float(c["TDK_chart_cap_pct"]),90)


if __name__=="__main__":
    unittest.main()
