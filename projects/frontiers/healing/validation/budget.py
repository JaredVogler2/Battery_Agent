"""Offline upper-bound audit for a binary Li + Si negative electrode.

The two reserve specifications use separate as-built specimens. The output
cannot authorize charging, fabrication, or selection for operation.
"""
import json
import math
from argparse import ArgumentParser
from dataclasses import dataclass, asdict
from pathlib import Path

from core import F, LI, SI


def fraction(x):
    return LI * x / (SI + x * LI)


@dataclass(frozen=True)
class Budget:
    anode_mg: float
    mass_error_mg: float
    li_fraction_error: float
    other_mg: float
    discharge_mAh: float
    charge_ce: float
    average_V: float
    energy_Wh_kg: float
    min_ratio: float
    endpoint: float
    inward_utilization: float
    release_fraction: float
    outward_mAh: float
    core_x: float
    cap_x: float

    def __post_init__(self):
        for k, x in asdict(self).items():
            if type(x) not in (int, float) or not math.isfinite(x) or x < 0:
                raise ValueError(f"{k} must be a finite nonnegative number")
        if not (self.mass_error_mg < self.anode_mg and self.core_x < self.cap_x and
                self.discharge_mAh and self.average_V and self.energy_Wh_kg and self.min_ratio
                and self.endpoint and 0 < self.inward_utilization <= 1 and 0 < self.charge_ce <= 1
                and 0 < self.release_fraction <= 1 and self.li_fraction_error < 1):
            raise ValueError("Check positive requirements, material order, masses and fractions")


def bounds(b):
    m = b.anode_mg - b.mass_error_mg
    q = b.discharge_mAh / b.charge_ce
    low = 1000 * b.outward_mAh * LI / (b.release_fraction * m * F)
    high = (b.endpoint / SI - 1000 * q * b.min_ratio / (b.inward_utilization * m * F)) / (
        b.endpoint / SI + 1 / LI)
    low += b.li_fraction_error
    high -= b.li_fraction_error
    W = b.discharge_mAh * b.average_V * 1000 / (b.other_mg + b.anode_mg + b.mass_error_mg)
    f, g = fraction(b.core_x), fraction(b.cap_x)
    a, z = max(f, low), min(g, high)
    ok = a <= z and W >= b.energy_Wh_kg
    result = {"charge_mAh_required": q, "max_mass_case_Wh_kg": W,
              "target_li_fraction_min": low, "target_li_fraction_max": high,
              "inventory_intersection": a <= z, "energy_arithmetic": W >= b.energy_Wh_kg,
              "conditional_intersection": ok}
    if ok:
        result.update({"cap_nominal_mg_min": b.anode_mg * (a - f) / (g - f),
                       "cap_nominal_mg_max": b.anode_mg * (z - f) / (g - f),
                       "midpoint_li_fraction": (a + z) / 2})
    return result


def trials():
    from dataclasses import replace
    from core import HERE
    b = Budget(**json.loads((HERE / "case.json").read_text()))
    fields = ["core_x", "inward_utilization", "charge_ce", "other_mg"]
    yield (*fields, *bounds(b).keys())
    for x in (0, 0.25, 0.5, 1):
        for u in (0.70, 0.75, 0.85, 1):
            for ce in (0.8, 0.921, 0.957, 1):
                for other in (43.5, 48.5):
                    r = bounds(replace(b, core_x=x, inward_utilization=u, charge_ce=ce, other_mg=other))
                    yield (x, u, ce, other, *(r.get(k, "") for k in bounds(b)))


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("case", type=Path)
    cfg = Budget(**json.loads(ap.parse_args().case.read_text()))
    print(json.dumps(bounds(cfg), indent=2, allow_nan=False))
    print("Model arithmetic only. No statement about attainable performance or safety.")
