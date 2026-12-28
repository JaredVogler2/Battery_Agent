"""Offline model tests, independent algebraic checks and optional full-source validation."""
from itertools import permutations, product
from pathlib import Path
import math
import os
import unittest

import numpy as np
import chemistry as chem
import electro, replay, source, wash, ying


def rows(name):
    return source.read(name+'.csv')


class TestRedox(unittest.TestCase):
    def test_saved(self):
        replay.derive()
        self.assertEqual(len(rows('grants')),8)
        self.assertEqual(sum(int(r['checked_against_full_text']) for r in rows('grants')),1)

    def test_grant_timestamps(self):
        fake=b'%PDF-1.2 /Title (8557440) endobj changed xref'
        self.assertFalse(source.same_source(source.PATENT,fake))
        self.assertFalse(source.same_source(source.JIN,fake))

    def test_independent_energy(self):
        p=np.array([[0.,4.5],[4.,3.5],[6.,2.5]])
        d=electro.Discharge(p)
        for cut in (2.,2.5,2.6,3.5,4.,4.5,5.):
            u=max(0,min(1,4.5-cut))
            w=max(0,min(1,3.5-cut))
            q=4*u+2*w
            e=4*u*(4.5-u/2)+2*w*(3.5-w/2)
            self.assertTrue(np.allclose(d.output(cut,.62),[q,e-.62*q]))
            self.assertTrue(np.allclose(electro.above(p,cut),[q,e]))
            x=np.array([2.5,3.5,4.5])
            qx=np.array([6.,4.,0.])
            if 2.5<=cut<=4.5:
                qb,a=ying.delivered(x,qx,cut)
                self.assertAlmostEqual(e,cut*qb+a)
        # Flat segment and upward recrossing. Reject as a first-stop profile.
        z=np.array([[0.,3.],[2.,4.],[3.,4.],[5.,3.]])
        self.assertTrue(np.allclose(electro.above(z,3.5),[3.,11.5]))
        with self.assertRaises(ValueError):
            electro.Discharge(z)
        with self.assertRaises(ValueError):
            electro.Discharge(p[::-1])

    def test_windows(self):
        # Deliberate crossover between knots.
        a=electro.Discharge(np.array([[0.,4.],[2.,3.]]))
        b=electro.Discharge(np.array([[0.,4.5],[1.5,3.]]))
        q,=electro.roots(a,b,0)
        e,=electro.roots(a,b,1)
        self.assertAlmostEqual(q,3.5)
        self.assertAlmostEqual(e,math.sqrt(2*4**2-4.5**2))
        self.assertAlmostEqual(float(rows('windows')[1]['lower_stop_vsLi_V']),3.262095,6)
        stress=[r for r in rows('stress') if float(r['offset_allowance_V'])==.005]
        for r in stress:
            a,b=float(r['low_with_scale_Whkg']),float(r['high_with_scale_Whkg'])
            self.assertLess(a,b)
            if float(r['stop_vsLi_V'])==3.65:
                self.assertGreater(a,6.)
            if float(r['stop_vsLi_V'])==2.5:
                self.assertLess(a,0.)
                self.assertGreater(b,0.)

    def test_profiles(self):
        for r in rows('profiles'):
            q,e,v=[float(r[k]) for k in ('discharge_mAhg','discharge_vsLi_Whkg','mean_vsLi_V')]
            self.assertAlmostEqual(q*v,e,5)
            self.assertAlmostEqual(q*(v-.62),float(r['discharge_vsLiIn_Whkg']),5)
            self.assertGreaterEqual(e,float(r['above3p5_vsLi_Whkg']))
            self.assertAlmostEqual(float(r['charge_mAhg']),sum(float(r[k]) for k in
                ['charge_above4p4_mAhg','charge_below4p4_mAhg']),6)
        for r in rows('energy_parts'):
            self.assertAlmostEqual(float(r['dE_Whkg']),float(r['capacity_term_Whkg'])+
                                   float(r['voltage_term_Whkg']),6)
        for r in rows('clocks'):
            self.assertAlmostEqual(float(r['fit_mAg']),35.,3)
            self.assertLess(float(r['max_error_at35_mAhg']),.00025)
            self.assertGreater(float(r['max_error_at37p5_mAhg']),6.)
        for r in rows('pulses'):
            self.assertGreater(float(r['predicted_0p1C_mV'])-float(r['observed_0p1C_mV']),39.)
        self.assertLess(float(rows('loading')[-1]['high_max_mAhcm2']),
                        float(rows('loading')[-1]['low_min_mAhcm2']))

    def test_intervals(self):
        # Independently integrate linear, decreasing synthetic Q(V) with bounded knot drift.
        v=[2.2,2.6,3.4,3.8,4.1]
        q=[200.,175.,107.,89.,28.]
        u=[3.]*len(v)
        r=wash.bounds(v,q,u,.02)
        for error in product((-1,1),repeat=5):
            moving=np.array(v+[4.6])+np.array([0.,*error[1:],0.])*.02
            qm=np.array(q+[0.])+np.array([*error,0])*3.
            e=float(np.trapezoid(moving[::-1],qm[::-1]))
            self.assertLess(r['E_low'],e)
            self.assertGreater(r['E_high'],e)
        with self.assertRaises(ValueError):
            wash.bounds(v,q[::-1],u,.01)
        for r in rows('wash_effect'):
            if r['series']=='interaction':
                self.assertGreater(float(r['dE_min']),139.)
            if r['series']=='coated':
                self.assertGreater(float(r['dE_min']),0.)
            if r['series']=='plain':
                self.assertLess(float(r['dE_max']),-139.)
        # Main figure independently digitized from a web image, SI controls from PDF.
        for sample,key in [('LRMO','B16'),('W_spin','W16')]:
            s=wash.measurements()[key]
            for r in rows('ying_profiles'):
                if r['series']==sample and float(r['cut_vsLi_V'])==2.2:
                    self.assertLess(abs(float(r['E_Whkg'])-s['E_Whkg']),3.)
                    self.assertLess(abs(float(r['q_mAhg'])-s['q_mAhg']),1.)
        self.assertTrue(all(int(r['tested'])==int(r['supported']) for r in rows('wash_check')))

    def test_assay(self):
        c,z=wash.icp()['coated'],wash.icp()['washed']
        for r in rows('wash_assay'):
            m=float(r['r_Mn'])
            eps=float(r['relative_error'])
            values=[]
            for a,b,d,e in product((-eps,eps),repeat=4):
                li=c['Li']*(1+a)-m*z['Li']*(1+b)
                w=c['W']*(1+d)-m*z['W']*(1+e)
                values.append(li-2*w)
            self.assertAlmostEqual(min(values),float(r['minimum_unassigned_Li']),7)
        self.assertAlmostEqual(float(rows('wash_chemistry')[0]['Li_per_W']),.021/.0046)
        self.assertLess(float(rows('wash_chemistry')[2]['unassigned_Li']),0.)
        for r in rows('wash_null'):
            self.assertGreater(float(r['charge_conserving_mass_loss_min']),.07)
            self.assertLess(float(r['Li2WO4_mass_fraction']),.021)
        for r in rows('wash_stress'):
            if r['model']=='dry':
                self.assertGreater(float(r['remaining_gain_mAh_per_g_input']),10.)
        self.assertLess(float(rows('wash_stress')[-1]['remaining_gain_mAh_per_g_input']),0.)

    def test_substitution_independent_Ni_ceiling(self):
        # Necessary under mixed substitution. Sufficiency follows from the
        # pure Mn witness when Li and Co intervals also overlap there.
        p=wash.icp()['pristine']
        for row in rows('substitution_error'):
            if row['constraints']!='three':
                continue
            t=wash.icp()[row['sample']]
            h=.0005*int(row['add_half_digit'])
            def check(e):
                w=t['W']*(1+e)+h/10
                s=1+w/.540
                def gap(k,loss=0):
                    maximum=s*(p[k]*(1+e)+h)-loss
                    minimum=s*(p[k]*(1-e)-h)-loss
                    return min(maximum-(t[k]*(1-e)-h),t[k]*(1+e)+h-minimum)
                return gap('Ni'),gap('Li',2*w),gap('Co')
            star=float(row['minimum_symmetric_error_pct'])/100
            self.assertLess(check(star-1.e-7)[0],0.)
            self.assertGreater(min(check(star+1.e-7)),0.)
        r=rows('substitution')[1]
        self.assertAlmostEqual(float(r['apparent_Li_removed_per_W']),4.54963,5)
        self.assertAlmostEqual(float(r['Ni_normalized_expected']),.132*(1+.0125/.54),7)

    def test_balance(self):
        p=next(r for r in rows('lithium_balance') if tuple(float(r[k]) for k in
            ('yield_g_g','f0','f2'))==(1.,.023,.102))
        li=3*(.102-.023)/chem.SPINEL
        self.assertAlmostEqual(li*1000,float(p['Li_release_mmol']),7)
        self.assertAlmostEqual(float(p['Li_after_S_mg']),1000*(li-.04/chem.THIO)*chem.LI,7)
        self.assertAlmostEqual(float(p['gap_saved_mAh']),6.83)
        for r in rows('electron_test'):
            if r['dose_pct']=='1' and r['branch']=='charge':
                self.assertGreater(float(r['LIC_stress_shortfall_mAhg']),6.)
        # Each grant row can be recomputed using reported discharge and efficiency.
        for r in rows('sulfate'):
            q=float(r['discharge_mAhg'])
            n=q*float(r['mass_g_mol'])/chem.F
            self.assertAlmostEqual(n,float(r['discharge_e']))
            self.assertAlmostEqual(n*(100/float(r['ICE_pct'])-1),float(r['gap_e']))
        m=next(r for r in rows('sulfate_rounding') if r['reference']=='Z' and
               r['compared']=='D4' and r['quantity']=='max_post_Li')
        self.assertLess(float(m['rounding_max']),-.014)
        self.assertAlmostEqual(float(m['nominal']),.933-1.197+.24813855)

    def test_cumulative_charge(self):
        for k in ['Fig.2','S31']:
            f=[r for r in rows('ledger') if r['source']==k]
            self.assertEqual(len(f),6)
            gap=lambda j:float(f[j]['gap_mAhg'])
            self.assertAlmostEqual(gap(2),gap(0)+gap(1),6)
            self.assertAlmostEqual(gap(2),gap(3)+gap(4),6)
            self.assertGreater(gap(2),0.)
            self.assertLess(float(f[4]['high_round_mAhg']),-60.)
            for r in f:
                self.assertLess(float(r['low_round_mAhg']),float(r['gap_mAhg']))
                self.assertGreater(float(r['high_round_mAhg']),float(r['gap_mAhg']))

    def test_registration(self):
        for r in rows('graphic_axis'):
            self.assertAlmostEqual(float(r['apparent_offset_eV']),2.,delta=.06)
        pair={(r['panel'],r['block']):float(r['rms_px']) for r in rows('assignment')}
        score=lambda s:sum(pair[k,u]**2 for k,u in zip('abcd',s))
        self.assertEqual(''.join(min(permutations('abcd'),key=score)),'abdc')
        for r in rows('perturbations'):
            self.assertEqual(r['best'],'abdc')
            self.assertEqual(r['curvature_best'],'abdc')
            self.assertGreater(float(r['runner_up_px'])-float(r['rms_px']),15.)
        for r in rows('O1s'):
            a,b,c,d=(float(r[f'p{k}_area']) for k in range(4))
            self.assertAlmostEqual(100*b/(a+b+c+d),float(r['all_pct']))
        self.assertLess(float(rows('swing')[6]['extra_swing_pp']),0)
        self.assertGreater(float(rows('swing')[-1]['extra_swing_pp']),4)
        for r in rows('alignment'):
            d=float(r['In_minus_Cl_shift_eV'])
            if r['sample']=='bare200':
                self.assertLess(d,-.4)
            else:
                self.assertLess(abs(d),.1)

    @unittest.skipUnless(os.environ.get("F19_REDOX"),"F19_REDOX unset, external files optional")
    def test_original_sources(self):
        root=Path(os.environ["F19_REDOX"])
        replay.replay(root)
        b=(root/source.PATENT).read_bytes()
        i=b.index(b'/CreationDate')+14
        self.assertTrue(source.same_source(source.PATENT,b[:i]+b'!'+b[i+1:]))
        i=b.index(b'endobj')+25
        self.assertFalse(source.same_source(source.PATENT,b[:i]+b'!'+b[i+1:]))


if __name__=='__main__':
    unittest.main()
