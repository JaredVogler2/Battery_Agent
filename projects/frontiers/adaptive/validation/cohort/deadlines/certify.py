"""Independent affine certificates and a delayed-observation lower bound.

F20. No I/O to instruments. Internal units are Ah, A and hours.
All nontrivial comparisons use rational numbers.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"pathcheck"))
from grid import zhang, Window
from crosscheck import pairs
from enumerate_lp import basis, eliminate

TRIALS = (((2, 1, 1, 1), 95), ((2, 2, 2), 97), ((2, 2, 3), 88),
          ((5, 5), 91), ((4, 7), 88))
LAG = F(1, 60)
STAMP = F(1, 120)


@dataclass(frozen=True)
class Line:
    slope: F
    offset: F

    def __call__(self, v):
        return self.offset + self.slope*v

    def inverse(self, y):
        return (y-self.offset)/self.slope

    def then(self, f):
        return Line(self.slope*f.slope, f(self.offset))


@dataclass(frozen=True)
class Step:
    w: Window
    child: Line
    slack: F | None

    @property
    def upper(self):
        w, G = self.w, self.child
        return Line(G.slope-1+w.B, G.offset-w.j-(1-w.B)*w.D)

    @property
    def hit(self):
        w, G = self.w, self.child
        return Line(1-(1-w.A)*G.slope, w.j-(1-w.A)*(G.offset-w.D))

    @property
    def silent(self):
        w = self.w
        return Line(w.A, w.j-(1-w.A)*self.slack)

    @property
    def cap(self):
        return self.w.Y(self.w.b-self.w.d)

    def arms(self):
        options = {"R": self.hit}
        if self.slack is not None:
            options["S"] = self.silent
        return options

    def words(self, k):
        """Expand each possible chain of limiting inequalities independently."""
        paths = {"": Line(F(1), F(0))}
        for _ in range(k):
            paths = {s+label: z.then(self.upper).then(
                        Line(1/arm.slope, -arm.offset/arm.slope))
                     for s, z in paths.items() for label, arm in self.arms().items()}
        return {key: v.then(self.child) for key, v in paths.items()}

    def starts(self, low, high, k):
        starts = []
        for _ in range(k):
            if self.child(low) >= high:
                break
            x = min(self.upper(low), self.cap)
            starts.append(self.w.age(x))
            low = min(arm.inverse(x) for arm in self.arms().values())
        if self.child(low) < high:
            raise ArithmeticError("Insufficient starts")
        return tuple(sorted(starts))


def physical(step):
    """Eliminate two-world counterexamples over *continuous* p, v and y.

    The underlying polygons use actual charge, rate interval, time error,
    specimen variation, speed limits and a stamp in each world. Keep receipt
    time unconstrained on a reported result. Silence uses only its weak floor.
    """
    w, G = step.w, step.child
    g = replace(w.g, eta=STAMP)
    one, p, v, y = basis(4)
    X = one*step.upper.offset + p*step.upper.slope
    common = [(p-one*w.a, False), (v-p, False), (one*w.b-y, False),
              (y-v*G.slope-one*G.offset, True)]
    count = 0
    for x, sign in ((X, 1), (one*step.cap, -1)):
        # v belongs to this action's half-open coverage [p, next).
        tests = common+[((one*step.cap-X)*sign, False)]
        tests.extend((x-v*arm.slope-one*arm.offset, True)
                     for arm in step.arms().values())
        h = one*g.target-x*(1/g.L)
        z1, z2 = v-one*g.mismatch, y+one*g.mismatch
        alternatives = [[(one*c+h*t+z1*d+z2*e, strict)
                         for (c, t, d, e), strict in poly] for poly in pairs(g)]
        if step.slack is not None:
            # A reference with low target z1 cannot exceed z1+s at the
            # decision cutoff. Silent actual demand is at least r_-(t-h-drift).
            t = g.target+step.slack/g.L
            floor = (one*(t-g.meter.drift)-h)*g.meter.slow
            alternatives.append([(z1+one*(g.mismatch+step.slack)-floor, False)])
        for rows in alternatives:
            if eliminate(tests+rows, 0) is not None:
                raise ArithmeticError("Two-world counterexample")
            count += 1
    return count


def positive(order, minutes, verify=True):
    """Certificate for all branches of a fixed group order and spacing."""
    w = zhang(drift_s=F("60.5"))[0]
    G = Line(F(1), w.d)
    cap = w.Y(w.b-w.d)
    slack = w.g.L*(F(minutes, 60)-LAG)-cap-w.j
    if not (slack >= w.d-w.D and cap <= w.lead(w.g.meter.drift)):
        raise ArithmeticError("Insufficient margin")
    details = []
    for i in reversed(range(len(order))):
        step = Step(w, G, None if i == len(order)-1 else slack)
        check = physical(step) if verify else 0
        if not (0 < step.upper.slope and 0 < G.slope <= 1):
            raise ArithmeticError("Nonmonotone step")
        # All inequalities here are affine, so both endpoints suffice.
        for v in (w.a, G.inverse(w.b)):
            if G(v) < v+w.d or max(f(v) for f in step.arms().values()) > min(
                    step.upper(v), step.cap):
                raise ArithmeticError("Insufficient single-step lead")
        lines = step.words(order[i])
        key, candidate = min(lines.items(), key=lambda pair: pair[1](w.a))
        if i:
            for v in (w.a, candidate.inverse(w.b)):
                if any(line(v) < candidate(v) for line in lines.values()):
                    raise ArithmeticError("Need a piecewise envelope")
        elif candidate(w.a) < w.b:
            raise ArithmeticError("Insufficient aggregate reach")
        G = candidate
        details.append((step, key, candidate, check))
    return list(reversed(details))


def upper(w, c, n, rounds):
    """Necessary reach for variable group sizes, unrestricted free feedback.

    At every node allow the next batch size to depend on all prior results.
    A secant majorizes the maximum of the affine candidate lines.
    """
    @lru_cache(None)
    def evaluate(n, depth):
        base = Line(F(1), w.d)
        if not n or not depth:
            return base
        choices = [base]
        for k in range(1, n+1):
            G = evaluate(n-k, depth-1)
            step = Step(w, G, None)
            if step.upper.slope <= 0:
                raise ArithmeticError("Need increasing upper boundary")
            for v in (c, w.b-w.d):
                if G(v) < v+w.d or step.hit(v) > step.upper(v):
                    raise ArithmeticError("Invalid reach over the auxiliary interval")
            choices.append(step.words(k)["R"*k])
        top = w.b-w.d
        lo, hi = (max(f(z) for f in choices) for z in (c, top))
        slope = (hi-lo)/(top-c)
        if not 0 < slope <= 1:
            raise ArithmeticError("Bad continuation envelope")
        return Line(slope, lo-slope*c)
    return evaluate(n, rounds)


def lower(c=F(".684"), M=F(".8878")):
    """Lower bound on any five-test campaign, continuous and exact end clock."""
    w = zhang(drift_s=60)[0]
    five, four = (upper(w, c, count, 3)(c) for count in (5, 4))
    if not (w.a <= c and five < w.b and four < M <= w.b):
        raise ArithmeticError("A relaxed three-round experiment may pass")
    g = w.g
    first = g.target+(c+w.D-M)/g.L+LAG
    step = (c+w.D)/g.meter.fast+LAG
    last = w.age(w.Y(c)+w.j)
    return five, four, first, step, last, first+2*step-last


if __name__ == "__main__":
    for order, minutes in TRIALS:
        rows = positive(order, minutes)
        first, flags, f, _ = rows[0]
        print(order, minutes, flags, "first starts (s)", *(
            round(3600*h) for h in first.starts(first.w.a, first.w.b, order[0])),
            "projections", sum(row[-1] for row in rows))
    a, b, t, e, y, span = lower()
    print("relaxed high endpoints at 684 mAh, five / four", float(a*1000), float(b*1000))
    print("absolute first, increment, last age and origin span bound (min)",
          *(float(z*60) for z in (t, e, y, span)))
