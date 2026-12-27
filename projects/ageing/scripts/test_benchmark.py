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
