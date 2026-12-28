"""M09–10. Offline checks using independent small examples and saved summaries."""
import csv
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sodium_profiles as m


def saved(key):
    with (m.OUT/f'profiles_{key}.csv').open() as stream:
        return list(csv.DictReader(stream))


class Profiles(unittest.TestCase):
    def test_alignment(self):
        with self.assertRaises(ValueError):
            m.check(Path(__file__))
        actual = {1:8,2:6,3:5}
        reference = {1:9,2:9,3:8,4:6,5:5}
        self.assertEqual(m.align(actual,reference,3),((0,2,3),2))
        with self.assertRaises(ValueError):
            m.align({1:1,2:1},{1:1,2:1,3:1},2)
        rows = saved('alignment')
        self.assertEqual([(int(r['e_minus_f']),int(r['g_minus_f'])) for r in rows],[(5,3),(3,0)])
        for r in rows:
            self.assertEqual(float(r['max_gap_mAh_g']),0)
            self.assertGreater(float(r['next_max_gap_V']),float(r['max_gap_V']))
            self.assertLess(float(r['max_gap_Wh_kg_NVP']),.019)

    def test_energy(self):
        curve = ([0,1,1,2],[44000,36000,34000,20000])
        self.assertEqual(m.work(curve),(.078,.067,.056))
        self.assertEqual(m.work(curve,1),(.044,.04,.036))
        with self.assertRaises(ValueError):
            m.work(([0,2],[31000,30000]))
        with self.assertRaises(ValueError):
            m.work(curve,3)

    def test_box_with_duplicate_capacity_and_uncertain_end(self):
        # Exhaust the feasible capacity and voltage corners independently.
        for q in ([0,0,1,2,2],[0,1,1,1,2],[0,1,2,2,3]):
            v = [36100,35700,35800,29300,25600]
            means = []
            for d in product((-1,0,1),repeat=4):
                u = [0]+[2*x+y for x,y in zip(q[1:],d)]
                if sorted(u)!=u:
                    continue
                for dv in product((-1,1),repeat=5):
                    w = [(2*x+y)/20000 for x,y in zip(v,dv)]
                    means.append(sum((u[i]-u[i-1])*(w[i]+w[i-1])/2 for i in range(1,5))/u[-1])
            lo,hi = m.voltage_box((q,v))
            self.assertAlmostEqual(lo,min(means),places=13)
            self.assertAlmostEqual(hi,max(means),places=13)

    def test_shared_anchor_conflict(self):
        # Both missing points separately fit. They force opposite, incompatible
        # choices of the same anchor at index 3.
        boxes = {1:(6,7),2:(3,3),3:(2,5),4:(4,4),5:(0,1)}
        trial = m.compatibility(boxes,(1,3,5))
        self.assertEqual(trial['individually_forced'],0)
        self.assertFalse(trial['joint_feasible'])
        boxes[2] = (3,4)
        self.assertTrue(m.compatibility(boxes,(1,3,5))['joint_feasible'])
        for r in saved('rounding'):
            self.assertEqual(r['joint_feasible']=='True',r['source']=='profiles')

    def test_index_sensitivity(self):
        rows = saved('index')
        self.assertEqual([r['voltage_misses'] for r in rows],['17 19 21 49','5 99'])
        for row in rows:
            self.assertEqual(row['joint_feasible'],'False')
            self.assertTrue(float(row['energy_lower_Wh_kg'])<float(row['reported_Wh_kg'])<
                            float(row['energy_upper_Wh_kg']))

    def test_withheld_values_and_accounting(self):
        q = {n:1 for n in range(5)}
        w = {0:5,1:6,2:4,3:2,4:3}
        a = m.envelope(q,w,(0,2,4))
        self.assertEqual(a['misses'],2)
        self.assertEqual((a['missing_low'],a['missing_high']),(7,9))
        self.assertLessEqual(a['direct']+a['missing_low'],a['observed'])
        self.assertGreaterEqual(a['direct']+a['missing_high'],a['observed'])
        moments = saved('anchors')
        self.assertEqual([r['miss_indices'] for r in moments if r['method']=='trap'],['5 19','21'])
        self.assertEqual([r['miss_indices'] for r in moments if r['method']=='mean_voltage'],['19','21'])
        rows = saved('gains')
        self.assertEqual(len(rows),20)
        for r in rows:
            value = 100*(float(r['oxalate_Wh_kg'])/float(r['control_Wh_kg'])-1)
            self.assertAlmostEqual(value,float(r['actual_pct']))
            self.assertTrue(float(r['lower_pct'])<value<float(r['upper_pct']))
        a,b = [float(r['trap_NVP_Wh_kg']) for r in saved('work')]
        ratio = b*61.43/(61.43+32.30+6.83)/(a*59.49/(59.49+31.94))
        self.assertAlmostEqual(100*(ratio-1),45.77538509)


if __name__=='__main__':
    unittest.main()
