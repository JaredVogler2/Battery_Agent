"""Synthetic edge cases for the prospective comparison. No trial results."""
from io import StringIO
from pathlib import Path
import json
import unittest

from holdout import score, read_plan


class Holdout(unittest.TestCase):
    def setUp(self):
        self.plan = dict(protocol_id='example', development_preps=['trainA','trainB'],
                         evaluation_blocks=['b1','b2'], practical_ratio='1.1',
                         D1=dict(A_mS_cm='1',B_mS_cm='2'),
                         D3=dict(A_mS_cm='3',B_mS_cm='2'))
        here = Path(__file__).resolve().parent
        self.empty = json.loads((here/'rank-plan.json').read_text())
        self.header = (here/'paired-template.csv').read_text()
        self.pairs = (self.header + 'b1,p1,p2,2,1,qualified,qualified\n'
                      'b2,p3,p4,1.25,1.25,qualified,qualified\n')

    def test_held_pairs(self):
        result = score(self.plan,StringIO(self.pairs))
        self.assertAlmostEqual(result['geometric_A_over_B'],2**.5)
        self.assertEqual((result['A_below_1_25'],result['B_below_1_25']),(0,1))
        self.assertEqual(result['observed_direction'],'A')
        self.assertEqual(result['locked_predictions']['D1']['direction'],'B')
        self.assertEqual(result['locked_predictions']['D3']['direction'],'A')

    def test_exact_margin_and_reverse(self):
        for change, expected in [('1.21,1','within margin'), ('1,1.21','within margin'),
                                 ('1,1.21001','B')]:
            data = self.pairs.replace('2,1,qualified',change+',qualified')
            self.assertEqual(score(self.plan,StringIO(data))['observed_direction'],expected)

    def test_lock_keys(self):
        self.assertEqual(read_plan(json.dumps(self.plan)), self.plan)
        for altered in [
            '{"development_preps":["p1","p2"],'+json.dumps(self.plan)[1:],
            '{"D1":{"A_mS_cm":3,"A_mS_cm":4}}'
        ]:
            with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
                read_plan(altered)

    def test_do_not_score(self):
        with self.assertRaises(ValueError):
            score(self.empty,StringIO(self.pairs))
        for bad in [self.header,self.pairs+self.pairs.splitlines()[1],
                    *(self.pairs.replace(k,v) for k,v in [
                        ('p3','trainA'),('p4','p1'),('b2','b3'),('p4',' '),('A_prep','wrong'),
                        ('qualified','censored'),('1.25','nan'),('1.25',''),('1.25','0')])]:
            with self.assertRaises(ValueError):
                score(self.plan,StringIO(bad))


if __name__ == '__main__':
    unittest.main()
