"""Mass balance of a dry wash. All decisions use rational arithmetic.

See the supplement for admissible species, interval choices and exclusions.
Neither loss fractions nor error radii here are observations of dry yield.
"""
import argparse
import csv
from fractions import Fraction as F
from io import StringIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REDOX = ROOT/'projects/frontiers/oxygen/validation/redox'
M = dict(zip('Li W Mn Ni Co O C H N'.split(), map(F,
         '6.94 183.84 54.938 58.693 58.933 15.999 12.011 1.008 14.007'.split())))
OXIDE = M['Li']+M['O']/2
CARBONATE = M['Li']+(M['C']+3*M['O'])/2
BETA = M['W']+3*M['O']
SALT = BETA+2*OXIDE
APT = 42*M['H']+10*M['N']+12*M['W']+42*M['O']


def rows(file):
    with (REDOX/file).open() as stream:
        return list(csv.DictReader(stream))


ICP = {r['stage']: {k: F(v) for k, v in r.items() if k != 'stage'}
       for r in rows('wash_icp.csv')}
END, = (r for r in rows('wash_anchors.csv') if r['y_px'] == '346')


def endpoints(dx=5):
    """Most favorable pair for unchanged total charge under the reading radii."""
    if not 0 <= dx < 11:
        raise ValueError('require separated capacity intervals')
    return ((F(END['C16'])-121+dx)*F(300, 285), (F(END['W16'])-121-dx)*F(300, 285))


def required(dx=5, scale=F(0)):
    """Smallest required loss, or zero when the capacity readings overlap."""
    a, b = endpoints(dx)
    if not 0 <= scale < 1:
        raise ValueError('scale radius')
    return max(F(0), 1-(1+scale)*a/((1-scale)*b))


def composition(eps, rounding):
    """Relax the unchanged Co and Ni constraints by ignoring their initial values."""
    if not 0 <= eps < 1:
        raise ValueError('assay radius')
    def edge(stage, sign):
        return {k: v if k == 'Mn' else v*(1+sign*eps)+
                sign*rounding*F(1, 20000 if k == 'W' else 2000)
                for k, v in ICP[stage].items()}
    return edge('coated', 1), edge('washed', -1)


def metals(r):
    return sum(v*M[k] for k, v in r.items())


def ceiling(eps=F(0), rounding=False, alpha=CARBONATE, oxygen=F(0)):
    """Upper fraction using a lower bound on retained mass per Mn-normalized unit."""
    c, z = composition(eps, rounding)
    l, w = c['Li']-z['Li'], c['W']-z['W']
    removed = alpha*l+BETA*w
    retained = metals(z)+oxygen*M['O']
    if min(*z.values(), oxygen, l, w) < 0:
        raise ValueError('invalid lower bound')
    return removed/(retained+removed)


def scale_at_tie(f, dx=5):
    """Adverse capacity-scale radius needed for this much mass to suffice."""
    a, b = endpoints(dx)
    return max(F(0), ((1-f)*b-a)/((1-f)*b+a))


def gap(eps, scale=F(0), rounding=True):
    return required(5, scale)-ceiling(eps, rounding)


def breakpoint(joint=False):
    """Assay threshold with rounding. If joint, scale and assay radii coincide."""
    if not joint:
        def excess(e):
            c, z = composition(e, True)
            s = CARBONATE*(c['Li']-z['Li'])+BETA*(c['W']-z['W'])
            return required()*metals(z)-(1-required())*s
        return excess(0)/(excess(0)-excess(F('0.1')))*F('0.1')
    lo, hi = F(0), F('0.03')
    for _ in range(90):
        mid = (lo+hi)/2
        if gap(mid, mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def rendered(values):
    buf = StringIO()
    csv.writer(buf, lineterminator='\n').writerows(
        [f'{float(v):.10f}' if isinstance(v, F) else v for v in row] for row in values)
    return buf.getvalue()


def summary():
    yield ('scenario', 'dx_pixels', 'initial_mAh_g', 'final_mAh_g', 'loss_needed_pct',
           'loss_ceiling_pct', 'remaining_mAh_per_initial_g_at_ceiling',
           'opposing_capacity_error_at_tie_pct')
    c, z = composition(F(0), False)
    salt = (c['W']-z['W'])*SALT
    for dx in (0, 3, 5):
        a, b = endpoints(dx)
        for label, f in [('salt_cations_only', salt/metals(c)),
                         ('salt_two_initial_O', salt/(metals(c)+2*M['O'])),
                         ('dry_oxides', ceiling(alpha=OXIDE)),
                         ('dry_extended', ceiling()),
                         ('dry_extended_rounding', ceiling(rounding=True)),
                         ('dry_extended_rounding_1pct', ceiling(F('.01'), True)),
                         ('dry_extended_rounding_2pct', ceiling(F('.02'), True)),
                         ('dry_extended_two_retained_O', ceiling(oxygen=F(2)))]:
            yield label, dx, a, b, 100*required(dx), 100*f, b*(1-f)-a, 100*scale_at_tie(f, dx)


def frontier():
    yield ('assay_radius_pct', 'loss_ceiling_pct', 'opposing_capacity_radius_at_tie_pct',
           'extra_removed_fraction_pct_at_zero_scale', 'excludes_equal_radii')
    for i in range(101):
        e = F(i, 2000)
        f = ceiling(e, True)
        extra = max(F(0), (required()-f)/(1-f))
        yield 100*e, 100*f, 100*scale_at_tie(f), 100*extra, int(gap(e, e) > 0)


def verify(write=False):
    for filename, data in [('bounds.csv', summary()), ('frontier.csv', frontier())]:
        p = HERE/filename
        t = rendered(data)
        if write:
            p.write_text(t)
        if p.read_text() != t:
            raise ValueError('Stale '+filename)
    t = breakpoint()
    lo, hi = breakpoint(True)
    if gap(t) != 0 or not gap(lo, lo) > 0 >= gap(hi, hi):
        raise ArithmeticError('threshold mismatch')
    print('Thresholds with rounding and ±5 px')
    print('  assay only', t, float(100*t), '%')
    print('  common assay and capacity scale', float(100*lo), '%')
    print('Max salt per 100 g starting oxide', float(6*12*SALT/APT),
          'g. Prewash grams required at most', float(6*12*SALT/(APT*required())))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write', action='store_true')
    verify(cli.parse_args().write)
