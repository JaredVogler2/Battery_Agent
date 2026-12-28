"""Offline vetoes for a candidate spinel return. No device I/O or charge-control functions."""
from dataclasses import dataclass
from math import isfinite
import numpy as np

integral = getattr(np, 'trapezoid', None) or np.trapz


def validate(axis, signal, left, right, max_step):
    x = np.asarray(axis, dtype=float)
    y = np.asarray(signal, dtype=float)
    if (x.ndim != 1 or y.shape != x.shape or len(x) < 3 or
            not np.isfinite(x).all() or not np.isfinite(y).all() or
            x[0] > left or x[-1] < right or not np.all(np.diff(x) > 0)):
        raise ValueError('incomplete, nonfinite or unsorted data')
    overlap = (x[1:] > left) & (x[:-1] < right)
    if not 0 < max_step or not left < right or max(np.diff(x)[overlap]) > max_step:
        raise ValueError('invalid window or excessive sampling gap')
    return x, y


@dataclass(frozen=True)
class Peak:
    area: float
    position: float
    centroid: float
    sigma: float
    height: float


def profile(axis, signal, left, right, strip=.025, max_step=.01):
    """Subtract a linear background set by robust edge bands. Integrate positive residuals."""
    x, y = validate(axis, signal, left, right, max_step)
    if not 0 < 2*strip < right-left:
        raise ValueError('invalid edge band')
    u = np.linspace(left, right, 601)
    z = np.interp(u, x, y)
    base = np.interp(u, [left+strip/2, right-strip/2],
                     [np.median(z[u < left+strip]), np.median(z[u > right-strip])])
    z = np.maximum(0., z-base)
    return u, z


def peak(axis, signal, left, right, strip=.025, max_step=.01):
    u,z = profile(axis, signal, left, right, strip, max_step)
    area = float(integral(z, u))
    if not isfinite(area) or area <= 0:
        raise ValueError('nonpositive or invalid area')
    center = float(integral(u*z, u)/area)
    sigma = float(np.sqrt(integral((u-center)**2*z, u)/area))
    return Peak(area, float(u[z.argmax()]), center, sigma, float(z.max()))


def bands(q, intensity, trim=0., strip=.025, max_step=.01):
    """Two broad windows in inverse angstroms. A ratio is not a phase fraction."""
    ref = peak(q, intensity, 2.39+trim, 2.66-trim, strip, max_step)
    test = peak(q, intensity, 2.78+trim, 3.22-trim, strip, max_step)
    return test.area/ref.area, ref, test


def white_line(energy, mu, window, radius=.8, max_step=.5):
    """Local quadratic around the measured maximum within the specified element window, eV."""
    left, right = window
    x, y = validate(energy, mu, left, right, max_step)
    if not 0 < 2*radius < right-left:
        raise ValueError('invalid fit interval')
    grid = np.linspace(left, right, 1201)
    z = np.interp(grid, x, y)
    maxima = grid[z==z.max()]
    center = (maxima[0]+maxima[-1])/2
    if center-radius < left or center+radius > right or maxima[-1]-maxima[0] >= radius:
        raise ValueError('edge maximum or unresolved plateau')
    u = np.linspace(-radius, radius, 501)
    a, b, _ = np.polyfit(u, np.interp(center+u, x, y), 2)
    if a >= 0 or abs(b/(2*a)) >= radius:
        raise ValueError('no stable local maximum')
    return float(center-b/(2*a))


def radial_mean(r, amplitude, left=1., right=1.25, max_step=.01):
    """Mean magnitude on a radial window, exact integration of the interpolant."""
    x, y = validate(r, amplitude, left, right, max_step)
    if np.min(y) < 0:
        raise ValueError('expected magnitude')
    u = np.r_[left, x[(x > left) & (x < right)], right]
    return float(integral(np.interp(u, x, y), u)/(right-left))


def fraction_bound(deficit, joint_error, gap_lower):
    """Upper bound on transformed absorber weight, under the calibrated endpoint model only."""
    if not all(map(isfinite, (deficit, joint_error, gap_lower))) or joint_error < 0 or gap_lower <= 0:
        raise ValueError('no calibrated separation')
    if deficit+joint_error < 0:
        raise ValueError('observed amplitude inconsistent with the endpoint model')
    return min(1., (deficit+joint_error)/gap_lower)


def veto(ratio, shift_eV, area_error=0., energy_error=0.):
    """Ratio relative to starting ratio. Errors bound each single area or energy reading."""
    if (not all(map(isfinite, (ratio, shift_eV, area_error, energy_error))) or
            ratio <= 0 or not 0 <= area_error < 1 or energy_error < 0):
        raise ValueError('invalid comparison')
    factor = ((1+area_error)/(1-area_error))**2
    if ratio/factor > 1.5 or ratio*factor < 2/3 or abs(shift_eV)-2*energy_error > .5:
        return 'departure'
    if ratio*factor <= 1.5 and ratio/factor >= 2/3 and abs(shift_eV)+2*energy_error <= .5:
        return 'check_full_pattern'
    return 'inconclusive'


def compare(reference, sample, window, area_error, energy_error):
    """Read matched (q, intensity, energy, mu) arrays. Bad channels cannot authorize a return."""
    try:
        if len(reference) != 4 or len(sample) != 4:
            raise ValueError('expected four arrays for each scan')
        rr, a, _ = bands(*reference[:2])
        ss, b, _ = bands(*sample[:2])
        shift = white_line(*sample[2:],window)-white_line(*reference[2:],window)
        return dict(status=veto(ss/rr, shift, area_error, energy_error),
                    area_ratio=ss/rr, peak_shift_pct=100*(b.position/a.position-1), shift_eV=shift)
    except (TypeError, ValueError, FloatingPointError) as exc:
        return dict(status='inconclusive', reason=str(exc))


def demo(amplification=1., drift=0.):
    q = np.linspace(2.3,3.3,501)
    energy = np.linspace(6550.,6570.,401)
    xrd = .1+np.exp(-((q-2.5)/.03)**2)+amplification*np.exp(-((q-3.0)/.04)**2)
    xas = np.exp(-((energy-6560-drift)/2)**2)
    return q, xrd, energy, xas


if __name__=='__main__':
    for args in [(1.,0.), (1.5,.5), (2.2,-1.)]:
        print(compare(demo(), demo(*args), (6555.,6564.), .03, .1))
