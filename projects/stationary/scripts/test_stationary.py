import unittest
from compare import crossover, match
from extract import step


class Tests(unittest.TestCase):
    def test_interpolation(self):
        self.assertEqual(match([(5,8,4),(1,4,2)], 2), [5,2.5])
        with self.assertRaises(ValueError):
            match([(3,1),(4,2)], 2)

    def test_identical(self):
        ref = dict(usable=.9, efficiency=.96)
        self.assertAlmostEqual(crossover(ref,ref,3000,.05,1),100)
        self.assertAlmostEqual(crossover(ref,ref,3000,.05,.75),75)

    def test_energy(self):
        ref = dict(usable=1, efficiency=1)
        other = dict(usable=.8, efficiency=.8)
        self.assertAlmostEqual(crossover(ref,other,1000,.1,1),60)

    def test_integration(self):
        row = [0]*18
        row[3], row[6], row[7], row[12], row[15] = 2, 3, -1, -2, -6
        self.assertEqual(step([row]), (2,-6,-2,0,0))

    def test_prefix(self):
        from boundary import prefix_energy
        curve = [(0,0),(.1,.2),(.3,.8)]
        self.assertAlmostEqual(prefix_energy(curve,.2),.5)
        self.assertIsNone(prefix_energy(curve,-.01))
        with self.assertRaises(ValueError):
            prefix_energy(curve,.4)

    def test_boundary(self):
        from boundary import calculate
        result = calculate((4,3,1.2,1),(3.5,3,1,1),[(0,0),(.2,.5)])
        self.assertGreater(result['gain_pp'],0)
        self.assertEqual(result['shared_input_gap_pp'],0)
        self.assertAlmostEqual(result['trimmed_gap_pp'],0)

    def test_warning_cutoff(self):
        from warning import detect
        self.assertEqual(detect([(0,0,14),(1,.4,10),(2,.59,15)],1), (2,True))
        self.assertEqual(detect([(0,0,10),(1,.61,20)],1), (None,True))
        self.assertEqual(detect([(0,0,10),(1,.5,11)],1), (None,False))

    def test_warning_metrics(self):
        from warning import metrics
        rows = [dict(temp=10,scored=1,flag=i,target=j,lead_minutes=20)
                for i in (0,1) for j in (0,1)]
        self.assertEqual(metrics(rows)['balanced_accuracy'],.5)
        self.assertEqual(metrics(rows, True)['fp'],2)
        self.assertIsNone(metrics(rows[:1])['sensitivity'])

    def test_capacity_allowance(self):
        from balance import excess
        self.assertEqual(excess(10,9),0.)
        self.assertAlmostEqual(excess(20,15),2.85)

    def test_reference(self):
        from reference import change, discharge
        block = [(1,3,1),(.1,.3,.2),(-.95,-2.9,1.9),(-.05,-.1,.3)]
        self.assertEqual(discharge(block,1), (1,3,.05))
        self.assertAlmostEqual(change(1,.8),-20)
        with self.assertRaises(ValueError):
            discharge(block[:3],1)
        with self.assertRaises(ValueError):
            discharge(block,2)

    def test_warm_prediction(self):
        from reference import trend
        groups = [dict(model='Na_HE',temp=t,mean_change_Ah_pct_2=c,mean_efficiency=e)
                  for t,c,e in [(25,-4,.8),(30,-2,.9),(35,-1,.9),(45,2,.95)]]
        self.assertEqual([r['both'] for r in trend(groups)],[True,False,False])

    def test_energy_factors(self):
        from energy import factors
        self.assertEqual(factors(2,1,8,3),(.5,.75))
        with self.assertRaises(ValueError):
            factors(1,0,1,1)

    def test_symmetric_contrast(self):
        from energy import split, compare
        a,b=(.8,.9),(.9,.8)
        q,v=split(a,b)
        self.assertAlmostEqual(q,8.5)
        self.assertAlmostEqual(v,-8.5)
        self.assertAlmostEqual(q,-split(b,a)[0])
        r=compare([a,b],[(1,1)])
        self.assertAlmostEqual(r['gap_pp'],28)
        self.assertAlmostEqual(r['charge_pp'],(r['charge_first_pp']+r['charge_last_pp'])/2)
