import csv
import unittest
from collections import Counter
from itertools import product
from audit import index, report, ROOT


class Checks(unittest.TestCase):
    def test_conflicts(self):
        base=('h','All_Cells','p','001','a')
        for other in [('h','Good_Cells','p','002','b'),('i','Good_Cells','p','001','b'),
                      ('i','All_Cells','q','001','b'),base]:
            with self.assertRaises(ValueError):
                index([base,other])

    def test_overlap_by_enumeration(self):
        # Condition on the first path being in test. Enumerate four train slots and one test slot.
        for copies in (1,2,3):
            outcomes=list(product(range(5),repeat=copies-1))
            exact=sum(any(a) for a in outcomes)/len(outcomes)
            r=report([dict(copies=copies,cell='x',protocol='p')])[-1]
            self.assertAlmostEqual(r['expected_duplicate_overlap'],exact)

    def test_release(self):
        with (ROOT/'folds.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len({r['sha3_512'] for r in rows}),818)
        self.assertEqual(len(rows),818)
        self.assertEqual(Counter(r['copies'] for r in rows),{'1':567,'2':185,'3':66})
        self.assertEqual(len(set((r['protocol'],r['fold']) for r in rows)),27)
        cells={(r['cell'],r['fold']) for r in rows}
        self.assertEqual(len(set(c for c,f in cells)),33)
        self.assertEqual(Counter(f for c,f in cells),{'0':11,'1':11,'2':11})
        for row in rows:
            row['copies']=int(row['copies'])
        with (ROOT/'coverage.csv').open() as f:
            self.assertEqual(list(csv.DictReader(f)),[{k:str(v) for k,v in d.items()} for d in report(rows)])
