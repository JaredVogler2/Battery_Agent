import unittest
import numpy as np
from benchmark import nearest, ridge, predict, shuffled, by_cell
from prefix import voltage_at
from checkups import sample
from collections import Counter


class Tests(unittest.TestCase):
    def test_no_future(self):
        self.assertEqual(voltage_at([0,55,61],[9,7,0],60),7)
        with self.assertRaises(ValueError):
            voltage_at([0,61],[9,0],60)

    def test_sampling(self):
        self.assertEqual(Counter(r['cell'] for r in sample()).most_common()[0][1],4)
        self.assertEqual(len(sample()),132)

    def test_ties(self):
        x=np.array([[1],[2],[3.]])
        y=np.array([3.,5.,9.])
        self.assertEqual(list(nearest(x,y,np.array([[2.5],[3.]]))),[7,9])
        self.assertAlmostEqual(ridge(x*0,y,x)[0],y.mean())

    def test_matched(self):
        p=np.repeat(['a','b','c'],6)
        f=np.arange(18)%3
        for i in range(10):
            self.assertEqual(Counter(zip(p,f)),Counter(zip(p,shuffled(f,p,i))))
        self.assertEqual(list(by_cell(np.array([2,0,4]),np.array(['a','a','b']))),[1,4])

    def test_no_label_access(self):
        x=np.arange(90).reshape(6,15)
        y=np.arange(6,dtype=float)
        f=np.array([0,0,1,1,2,2])
        a=predict(x,y,f,[15],np.full(6,2))
        y[:2]+=99
        b=predict(x,y,f,[15],np.full(6,2))
        for m in ('median','nn15','ridge15','single15'):
            np.testing.assert_equal(a[m][:2],b[m][:2])
        np.testing.assert_equal(b['twin15'],y)

    def test_relative_offset(self):
        from transfer import relative
        v=np.array([[3.2,3.4,3.5],[3.3,3.4,3.6]])
        np.testing.assert_allclose(relative(v),relative(v+np.array([[.25],[-.4]])))

    def test_cohort(self):
        from audit import ROOT
        import csv
        def read(name):
            with (ROOT/name).open() as f:
                return list(csv.DictReader(f))
        included=read('prefixes.csv')
        excluded=read('exclusions.csv')
        self.assertEqual(len(included),130)
        self.assertEqual(len({r['text_sha3_512'] for r in included+excluded}),132)
        self.assertEqual(len({(r['cell'],r['start']) for r in included}),130)
        self.assertEqual({r['record']+'.mat' for r in included+excluded},
                         {r['path'].split('/')[-1] for r in sample()})
        ext=read('transfer_inputs.csv')
        self.assertEqual(len({(r['cell'],r['position'],r['chamber']) for r in ext}),24)
        self.assertFalse(set(r['cell'] for r in ext)&set(r['cell'] for r in included))

    def test_release_errors(self):
        import csv
        from audit import ROOT
        with (ROOT/'predictions.csv').open() as f:
            rows=list(csv.DictReader(f))
        with (ROOT/'benchmark.csv').open() as f:
            for result in csv.DictReader(f):
                if result['model'] not in ('nn15','ridge15','twin15','charge','median'):
                    continue
                obs=[r for r in rows if r['cohort']==result['cohort']]
                cells={r['cell'] for r in obs}
                errors=[np.mean([abs(float(r[result['model']])-float(r['target']))
                                 for r in obs if r['cell']==c]) for c in cells]
                self.assertAlmostEqual(np.mean(errors),float(result['cell_mae']),places=6)
