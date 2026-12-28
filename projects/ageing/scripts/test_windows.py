"""Reproducibility and edge cases for A39–45."""
import itertools
import unittest

import cutoff
import order
import voltage_windows as windows
from voltage import table


def curve(*v):
    w = 0.
    out = [(0.,0.,v[0])]
    for i,z in enumerate(v,1):
        w += z
        out.append((float(i),w,z))
    return out


class Windows(unittest.TestCase):
    def test_matched(self):
        old,new = curve(3.45,2.6905,2.50),curve(3.50,2.50)
        row = windows.compare((old,3,old[-1][1]),(new,2,6))
        self.assertAlmostEqual(row['common_mV'],-70.25)
        self.assertTrue(windows.flag({k:str(v) for k,v in row.items()})['robust_5'])
        row = windows.compare((new,2,6),(new,2,6))
        self.assertFalse(row['always_shorter'])
        self.assertTrue(windows.flag({k:str(v) for k,v in row.items()})['ties'])

    def test_confirmation(self):
        seq = [dict(base_start='0',start=str(i),base_cycle=0,cycle=i) for i in (1,2,3,4)]
        a = windows.event(seq,[.79,.8,.78,.77])
        self.assertEqual([a[k+'_cycle'] for k in ('first','prior','cross','known')],[1,2,3,4])
        self.assertEqual(windows.event(seq,[.7]*4)['prior_cycle'],0)
        self.assertFalse(windows.event(seq,[.79,.8,.8,.79])['confirmed'])

    def test_replay(self):
        windows.run('sodium_window')
        windows.run('duque')
        order.run()
        cutoff.run()

    def test_pairing(self):
        rows = table('sodium_window_audit')
        self.assertEqual(len(rows),1636)
        self.assertEqual(sum(bool(r['excluded_pair']) for r in rows),50)
        for a,b in zip(rows[::2],rows[1::2]):
            self.assertEqual((a['arm'],b['arm']),('1','2'))
            for k in ('start','cell','record','excluded_pair'):
                self.assertEqual(a[k],b[k])
        pairs = table('sodium_window_agreement')
        self.assertTrue(all(sum(int(r[k]) for k in ('both','left_only','right_only','neither'))==760
                            for r in pairs))

    def test_lead(self):
        rows = table('duque_life')
        self.assertEqual(len(rows),54)
        self.assertTrue(all(r['order']=='Wh_first' for r in rows))
        self.assertTrue(all(r['counter_ok']=='True' for r in table('duque_audit')))
        scores = {(r['cohort'],r['cell']):(r['separate'],r['joint']) for r in table('duque_order')}
        self.assertEqual(len(scores),18)
        self.assertTrue(all(r['no_later']=='True' and float(r['pair_margin_Wh'])>.048
                            for r in table('duque_order')))
        self.assertEqual(scores['complete','CC2'],('False','True'))
        witnesses = {(r['cohort'],r['cell']) for r in table('duque_witness')
                     if r['Ah_first_pair']==r['Wh_first_pair']}
        self.assertEqual(witnesses,{k for k,v in scores.items() if v[1]=='False'})

    def test_joint_bound(self):
        # Independently enumerate all corners of a two-reading box and
        # interior values. Check the upper envelope when an Ah event is possible.
        def inputs(i,v):
            return dict(right_Ah=sum(i),duration_s=7200,right_Wh=sum(a*b for a,b in zip(i,v)),
                        right_Vh=sum(v),last_V=min(v),max_V=max(v),max_A=-min(i))
        def variants(i,v):
            for a,b,x,y in itertools.product((-1,0,1),repeat=4):
                m,n = i[0]+a*.1,i[1]+b*.1
                yield m+n,m*(v[0]+x*.02)+n*(v[1]+y*.02)
        base,test = ((1,1),(4,3)),((.85,.78),(3.2,2.5))
        b,s = [order.bounds(inputs(*k),.1,.02) for k in (base,test)]
        upper = order.conditional(b,[s,s,s],1)
        seen = False
        for q0,w0 in variants(*base):
            for q,w in variants(*test):
                if q<.8*q0:
                    seen = True
                    self.assertLessEqual(w-.8*w0,upper[1])
                    self.assertLessEqual(s.whi-.8*w0,upper[0])
        self.assertTrue(seen)
        self.assertIsNone(order.conditional(b,[b,b],0))


class Cutoff(unittest.TestCase):
    def test_changed_stop(self):
        old,new = curve(3.45,2.6905,2.50),curve(3.50,2.50)
        for mode,status in [('fixed','certified'),('moving','failed')]:
            pair = [cutoff.options(x,2.690,1,mode) for x in (old,new)]
            self.assertEqual(cutoff.certify(*pair,0)['status'],status)
        unsupported = cutoff.options(old,2.50,1,'moving')
        self.assertEqual(cutoff.certify(unsupported,unsupported,0)['status'],'unsupported')

    def test_rebound_and_boundary(self):
        d = curve(3.,2.501,2.8,2.5,2.499,2.4)
        self.assertEqual(cutoff.stops(d,2.5,.001,True),([2,4,5],True))
        low,high = cutoff.bounds(d,4,2.5,.001,True)
        self.assertEqual(low[2][2],2.5)
        self.assertEqual(high[4][2],2.5)
        self.assertEqual(cutoff.stops(d,2.5,.001,False),([4],True))
        self.assertEqual(cutoff.stops(d,2.3,0.,True),([],False))

    def test_alignment(self):
        old = curve(3.,2.)
        new = curve(2.,3.,2.)
        self.assertEqual(cutoff.margin((old,old),(new,new),1)[2],'longer')
        self.assertEqual(cutoff.margin((old,old),(old,old),0)[2],'equality')
        self.assertEqual(cutoff.extreme(curve(3.,1.,4.),2,1.3,min),(2.,2.))

    def test_recover_a38(self):
        rows = [r for r in table('cutoff_summary') if r['cell']=='all']
        self.assertEqual(len(rows),48)
        def count(mode,mv,gain,key):
            return [int(r[key]) for r in rows if r['mode']==mode and
                    int(r['mV'])==mv and int(r['gain_pct'])==gain]
        self.assertEqual(count('fixed',0,0,'certified'),count('moving',0,0,'certified'))
        self.assertEqual(count('fixed',0,0,'certified')[0],117)
        self.assertEqual(count('fixed',1,1,'certified')[0],88)
        self.assertEqual(count('moving',1,1,'unsupported'),[220,0,0,0,0,0])
        self.assertEqual(count('moving',1,1,'certified'),[0,88,86,84,73,18])


if __name__=='__main__':
    unittest.main()
