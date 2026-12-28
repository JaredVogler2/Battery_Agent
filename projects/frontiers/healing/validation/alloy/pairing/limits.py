"""Necessary energy and loading conditions on a repeated first-return envelope."""
from dataclasses import dataclass, replace
from pair import Model, raw, shape

EXTRA = .3*96485.33212/3.6 / (.7*6.94+.5*54.938044+.2*58.6934+.3*58.933194+2*15.999)


def truncate(model, m, trial, q):
    """Stop a run at q mAh/cm² or earlier."""
    if q < 0:
        raise ValueError("Negative charge budget")
    if q >= trial.return_mAh:
        return trial
    p = raw()[0][model.positive]
    n = shape(model.negative, model.mode)
    ep = m/1000*p.sample(q*1000/m)[1]+q*model.delta_pos
    en = model.stretch*n.sample(q/model.stretch)[1]+q*model.delta_neg
    net = ep-en-q*model.added_drop
    return replace(trial, return_mAh=q, p_mWh=ep, n_mWh=en, mean_V=net/q if q else 0.,
                   net_mWh=net, Wh_kg=1000*net/trial.mass_mg, stop="budget")


@dataclass(frozen=True)
class Recurring(Model):
    """Later input per cycle at most 'multiple' times first input. 0 cycles denotes limit.

    The net one-time extra is limited by the available positive sites and
    the initial negative dose. This calculation credits active overlap only.
    """
    cycles: int = 100
    multiple: float = 1.

    def __post_init__(self):
        super().__post_init__()
        if not isinstance(self.cycles,int) or self.cycles < 0 or self.multiple < 1 or self.positive != "O2":
            raise ValueError("Requires the O2 model and nonnegative horizon")

    def run(self, m):
        trial = super().run(m)
        extra = min(trial.preload_mAh, EXTRA*m/1000)
        factor = self.multiple
        if self.cycles:
            factor -= (self.multiple-1)/self.cycles
        q = factor*trial.charge_mAh + (extra/self.cycles if self.cycles else 0.)
        return truncate(self, m, trial, q)


def required(model, m, goal):
    """Smallest mean discharge to achieve goal on this monotone energy envelope."""
    if isinstance(model, Recurring) or goal <= 0:
        raise ValueError("Use a positive target with the single-discharge model")
    trial = model.run(m)
    if trial.Wh_kg < goal:
        return None
    lo, hi = 0., trial.return_mAh
    for _ in range(48):
        q = (lo+hi)/2
        if truncate(model,m,trial,q).Wh_kg < goal:
            lo = q
        else:
            hi = q
    return hi


def support(model, m, goal, threshold=3., efficiency=.95):
    """Optimistic direct supply down to threshold, converter loss below threshold."""
    if not (threshold >= model.cutoff and 0 < efficiency <= 1 and goal > 0):
        raise ValueError("Check cutoff, efficiency and target")
    delivered = model.run(m)
    front = replace(model, cutoff=threshold).run(m)
    tail = delivered.net_mWh-front.net_mWh
    extra = (front.net_mWh+efficiency*tail)*1000/goal-delivered.mass_mg
    floor = (goal*delivered.mass_mg/1000-front.net_mWh)/tail if tail > 0 else None
    return (front.net_mWh, tail, extra, floor)


def inversion(t, m, goal, key):
    """Stress one delivery assumption to its break-even value for a fixed cell."""
    if goal <= 0:
        raise ValueError("Invalid target")
    if key == "scale":
        lo, hi, forward = .0001, 1., True
        def score(u):
            return replace(t, stretch=u).run(m).Wh_kg
    elif key == "loss":
        lo, hi, forward = 0., 5., False
        def score(u):
            return replace(t, added_drop=u).run(m).Wh_kg
    else:
        raise ValueError(key)
    if max(score(lo),score(hi)) < goal:
        return None
    for _ in range(43):
        mid = (lo+hi)/2
        if (score(mid) < goal) == forward:
            lo = mid
        else:
            hi = mid
    return hi if forward else lo
