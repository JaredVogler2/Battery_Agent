"""Read-only DC comparison against a specified efficiency law.

Use either V,J,A,B (branch) or V,J,I,U (terminals) and the same per-channel
error law. All values are positive readings, in volts and amperes. No device I/O.
"""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class ErrorBox:
    gain: float = .0015
    volts: float = .003
    amps: float = .002

    def __post_init__(self):
        if not all(isfinite(x) and x >= 0 for x in (self.gain, self.volts, self.amps)):
            raise ValueError("bad error box")
        if self.gain >= 1:
            raise ValueError("relative error too large")

    def span(self, value, voltage):
        d = self.gain*value + (self.volts if voltage else self.amps)
        if not isfinite(value) or value < d:
            raise ValueError("unresolved magnitude")
        return value-d, value+d

    def crossings(self):
        return (48-self.volts)/(1+self.gain), (48+self.volts)/(1-self.gain)


BOX = ErrorBox()


def watts(v, j, a, b, peer, branch=True, error=BOX):
    """Extrema of predicted surplus W versus a specified peer, incl. bypass."""
    if not 0 < peer <= 1:
        raise ValueError("peer efficiency out of range")
    vl, vh = error.span(v, True)
    jl, jh = error.span(j, False)
    al, ah = error.span(a, False)
    bl, bh = error.span(b, True)
    if (vl+bl if branch else bl) < 48:
        raise ValueError("cannot verify minimum service voltage")
    # For each law segment the contrast is multi-affine, increasing in
    # B and J and decreasing in A (or U, J and I respectively).
    lows, highs = [], []
    for left, right, r in ((vl, min(vh, 48.), peer), (max(vl, 48.), vh, 1.)):
        if right < left or (r < 1 and left >= 48):
            continue
        for x in (left, right):
            if branch:
                lows.append((bl+(1-r)*x)*jl - r*x*ah)
                highs.append((bh+(1-r)*x)*jh - r*x*al)
            else:
                lows.append(bl*jl-r*x*ah)
                highs.append(bh*jh-r*x*al)
    return min(lows), max(highs)


def integrate(observations, peer, overhead_Wh, branch=True, error=BOX):
    """Integrate externally synchronized, constant plateaux with known durations.

    records: (duration_s, pack_V, output_A, auxiliary_A, added_V) for branch.
    For terminals replace last two readings by (pack_A, load_V).
    """
    if not isfinite(overhead_Wh) or overhead_Wh < 0:
        raise ValueError("invalid extra cost")
    lo = hi = -overhead_Wh
    elapsed = 0.
    for duration, v, j, a, b in observations:
        if not isfinite(duration) or duration <= 0:
            raise ValueError("missing or invalid interval")
        x, y = watts(v, j, a, b, peer, branch, error)
        scale = .98 * duration / 3600
        lo += scale*x
        hi += scale*y
        elapsed += duration
    if not elapsed:
        raise ValueError("empty record")
    return lo, hi
