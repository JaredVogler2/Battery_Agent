"""Independent checks on the published-plot arithmetic, using exact fractions."""
from fractions import Fraction as Q
import unittest

import balance as b


def profile(name):
    """Integrate horizontal strips from the highest to the lowest voltage.

    Endpoint contribution is fixed at 2.2 V times endpoint capacity.
    The other readings have a common vertical radius. In the lower sum,
    new capacity appears at the low-voltage side of each reading. In the
    upper sum the next reading's maximum can apply up to the previous
    reading's high-voltage edge.
    """
    ylow, x0, width = (349, 121, 285) if name.endswith('16') else (348, Q('139.5'), 284)
    low, high = Q('2.2'), Q('4.6')
    scale = (high-low)/(ylow-Q('128.5'))
    err = Q(1500, width)
    dy = Q('2.5')*scale
    x, y = [], []
    for r in b.rows('wash_anchors.csv'):
        j = int(r['y_px'])
        if not r[name] or (name == 'C16' and 186 <= j <= 214):
            continue
        x.append(300*(Q(r[name])-x0)/width)
        y.append(low if j == 346 else low+(ylow-j)*scale)
    assert all(p < q for p, q in zip(x, x[1:]))
    lower = low*(x[-1]-err)
    upper = low*(x[-1]+err)
    mid = low*x[-1]
    for i, v in enumerate(y):
        previous = y[i-1] if i else high
        prev_x = x[i-1] if i else 0
        mid += (previous-v)*(x[i]+prev_x)/2
        lower += max(0, x[i]-err)*((v-dy)-max(low,y[i+1]-dy)) if i+1<len(y) else 0
        upper += (x[i]+err)*((previous+dy if i else high)-(v+dy if i+1<len(y) else low))
    return lower, mid, upper


class SourceNumbers(unittest.TestCase):
    def test_energy_steps(self):
        for row in b.rows('wash_bracket.csv'):
            if row['omit_hidden']=='1' and float(row['x_allowance'])==5:
                for k, v in zip(('E_low','E_Whkg','E_high'), profile(row['series'])):
                    self.assertLess(abs(Q(row[k])-v), Q('0.000000006'))

    def test_energy_yield(self):
        a, z = profile('C16'), profile('W16')
        self.assertAlmostEqual(float(a[1]/z[1]), 0.87401739, places=7)
        self.assertAlmostEqual(float(a[2]/z[0]), 0.99949023, places=7)

    def test_charge_interaction(self):
        points = {k: Q(b.END[k]) for k in ('C16','W16','D17','B17')}
        contrast = 300*((points['W16']-points['C16'])/285-(points['D17']-points['B17'])/284)
        self.assertAlmostEqual(float(contrast),77.03113417,places=7)

    def test_tracers_and_rounding(self):
        p,z = b.ICP['coated'], b.ICP['washed']
        def residual(r):
            return p['Li']-r*z['Li']-2*(p['W']-r*z['W'])
        self.assertEqual(residual(1), Q('.0118'))
        self.assertLess(residual(p['Ni']/z['Ni']),0)
        def lowest(e):
            return residual(1)-Q('.0012')-e*(p['Li']+z['Li']+2*p['W']+2*z['W'])
        self.assertGreater(lowest(Q('.0025')), 0)
        self.assertLess(lowest(Q('.005')), 0)


if __name__ == '__main__':
    unittest.main()
