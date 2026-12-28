import csv
import os
import unittest
from pathlib import Path
import numpy as np

from contrast import HERE, WINDOWS, GROUPS, bounds, pixels, extract, table


class SpectrumTest(unittest.TestCase):
    def test_source_gaps(self):
        p = pixels()
        self.assertEqual([x for x in p if p[x]['S1'] is None],[530,531,532])
        self.assertTrue(all(p[x]['G1'] for x in p))

    def test_independent_shift(self):
        p = pixels()
        for n in (0,4,8,9,10,15):
            limits = []
            for g in GROUPS:
                traces = []
                for d in (-1,1):
                    signal = np.array([float(p[x][g])-86 if p[x][g] else np.nan for x in p])
                    a,b = [np.nan_to_num(signal+2*j,nan=(64 if j<0 else 100))
                           for j in (d,-d)]
                    def sums(v,w):
                        return np.convolve(v,np.ones(len(w)),'valid')[
                            w.start-min(p)-n:w.start-min(p)+n+1]
                    traces.extend(sums(a,WINDOWS[0])/sums(b,WINDOWS[1]))
                limits.extend([min(traces),max(traces)])
            out = bounds(p,n)
            np.testing.assert_allclose(limits,list(map(float,out[:4])),atol=1e-13)
            self.assertEqual(out[-1]>0,n<10)

    def test_saved_table(self):
        with (HERE/'contrast.csv').open() as f:
            self.assertEqual(list(csv.reader(f)), [list(map(str,r)) for r in table()])

    @unittest.skipUnless(os.getenv('FOSS_SOURCE'),'set FOSS_SOURCE')
    def test_source(self):
        with (HERE/'spectra.csv').open() as f:
            self.assertEqual(list(csv.reader(f)),[list(map(str,r)) for r in
                             extract(Path(os.environ['FOSS_SOURCE']))])


def load_tests(loader, tests, pattern):
    import test_throughput
    tests.addTests(loader.loadTestsFromModule(test_throughput))
    return tests


if __name__=='__main__':
    unittest.main()
