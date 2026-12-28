# When the nominal start clock rules out a recovery measurement

F20 · 28 December 2026 · [Cohort model](../plan.md) · [Grid results](grid.csv) · [49 obstructions](packing.csv) · [Synthetic histories](replay.csv)

At the Zhang scale, giving every instrument a perfect end timestamp still leaves a **103.1434 mAh** worst-case diameter if nominal starts have to be on whole minutes from a shared origin. The same two plausible histories can give identical results at **every** such start. No number of fresh specimens, even with feedback, guarantees the target of 100 mAh under these assumptions. With integer seconds the target needs **50** specimens. Fully continuous nominal timing needs **49**. Reducing an assumed ±6.8 mA hidden current band to ±1 mA makes whole minutes viable with 30 specimens at zero phase.

This is a stress test of a measurement model. The specimens, histories and tolerances below are simulated. The prior comes from six experimental figure marks. Neither the required number of real cells nor the precision of a physical instrument has been measured here.

## Measurements and assumptions

[T. Zhang et al., Electrochimica Acta 219 (2016), 502–508](https://doi.org/10.1016/j.electacta.2016.10.032) reported a 3.4 Ah Li–S pouch study. We reuse the [audited figures](../../physical/zhang.csv) and [earlier assumptions](../../variation/evidence.md). The five fast second discharges after a 1 C first discharge have ±5 mAh graphical sensitivity. The slow 300-minute result uses 858.788 mAh by subtraction with ±110 mAh sensitivity. The original triangle and subtraction differ. We allow monotone, 0.5 Ah/h Lipschitz histories in [0,3.4] Ah and ±32 mAh individual departures from a reference at every age. At 330 min the reference prior is 416.209–1000.788 mAh. Six old constraints are retained throughout. These sensitivity intervals carry no probability interpretation.

All new specimens share age zero. A nominal age $h$ has to be fixed by $h-\delta$ and the actual start can be anywhere within $h\pm\delta$, with $\delta=60$ seconds. A constant hidden demand in $680\pm6.8$ mA stops at the first equality with that specimen's unspent accessible inventory. Report the true end age and charge with error $\pm e$ in charge only, $e=10$ mAh, after a known lag. There is silence until then. Rate, actual start and meter error can vary separately per trial. We assume a running trial generates no other information, including its true start. There is no limit on concurrent tests. The desired bound concerns the **diameter** of compatible reference charges at 330 min.

For a deterministic grid the allowed nominal ages are $h=\phi+k\Delta\ge\delta$ with integer $k$. Phase $\phi$ is known and fixed, and $\Delta$ is the tick. The ±60 s physical error remains in force around those nominal ages.

| Tick | Zero-phase count at 100 mAh | Best to worst over phases | Zero-phase unlimited-budget diameter, mAh |
|---|---:|---:|---:|
| 0.1 s | 49 | 49–49 | 96.6372 |
| 0.15 s | 49 | 49–50 | 96.6427 |
| 1 s | 50 | 50–50 | 96.7355 |
| 10 s | 55 | 55–55 | 97.7074 |
| 20 s | 66 | 65–66 | 98.7946 |
| 30 s | 68 | 67–68 | 99.8818 |
| 31 s | 67 | 66 to impossible | 99.9993 |
| 32 s | impossible | all impossible | 100.1168 |
| 60 s | impossible | all impossible | 103.1434 |

Counts can move down when a tick grows because the grids need not be nested. At 31 s, **573/3410** of a tick's phase length is impossible. The zero-phase margin is below 0.001 mAh. Treat this as a numerical boundary. The calculated continuous 49-test diameter is 99.992469 mAh. Independently widening the ±60 s radius by 0.034725 s or the ±10 mAh radius by 0.009113 mAh consumes that margin. These sensitivities follow by solving the 49-step affine recurrence below with one radius free and the old prior held fixed.

## Why feedback cannot help on the upper subinterval

Use the [specimen reduction](../../variation/theory.md) and [common-end criterion](../../endpoint.md). Trim a prior $[a_0,b_0]$ to $a=a_0+u,\ b=b_0-u$ and write the desired full width as $2u+d$. Set

$$
A=L/r_-,\quad B=L/r_+,\quad j=L\delta,\quad D=2e,\quad
\rho=L\,\mathrm{lag},\quad x=L(T-h).
$$

Assume $0<B\le A<1$, $e\le r_+\delta$, $T\ge 2\delta+Q/r_-$ and $D\le d<b-a$. Below the meter or specimen floor use the earlier common-pair bound. For a fixed batch, every $v\in[a,b-d)$ needs a hit

$$
Y(v)=A v-(1-A)(d-D)+j\le x\le X(v)=Bv+d-j-(1-B)D .
$$

A pair separated by exactly $d$ inside the trim admits matching reports outside the **open** interval. To guarantee diameter at most $2u+d$, hitting the **closed** intervals excludes every strictly wider pair.

Even a causal policy has to hit all these closed intervals on one path for

$$
v\ge c=\max\{a,(1-A)b+d-\rho-2j-(2-A)D\}.
$$

The final $-D$ beyond a common constant prefix comes from spending the charge error in opposite directions. The following proof keeps the observed silence as well as the reports.

1. Clip constant $c$ between the least and greatest old-prior curves. On this base path take the latest start and slowest rate each time. Report its charge plus $e$. Suppose the resulting finite policy misses $[Y(v),X(v)]$ for some $v\in[c,b-d)$. Enlarge $d$ slightly to $d'$ while keeping every miss strict and $y=v+d'<b$. In this argument recompute $X,Y$ at $d'$ and keep $c$ fixed. The last useful commitment is $T-(Y(v)+j)/L$. Its last visible true end is $z=T-(Y(v)+j+\rho)/L$.
2. Start two specimen curves at $c$, rising at speed $L$ from age $T-(y-c)/L$ to $v$. The high one continues to $y$ at $T$. The low one waits at $v$ until $T$, then catches up at speed $L$ to $y$. Restrict to nonnegative ages. Clip both to the prior band. Shift the low reference down by $u$, the high up by $u$, clipping again. Clipping preserves the inner targets, pointwise mismatch and shape conditions. Up to $z$ both specimens are between base and base plus $D$. Indeed $y+L(z-T)<c+D$, since at $d'=d$ the slack is at least $(1-A)(b-d-v)>0$. Choose the enlargement small enough to keep strict slack. This comparison still holds a little beyond $z$, even for $D=0$.
3. For an early miss $x>X(v)$ let $t_0$ be the base end. If $t_0\le z$, both alternative charges there are between the base charge and that charge plus $D$. Each can reach this end because the base used latest slow demand and $D/r_+\le2\delta$. Both can issue the base report. If $t_0>z$ and the earliest fast high end exceeds $z$, use that fast end for both by the common-end construction. Otherwise pick an end just after $z$ and no later than $t_0$. It is reachable in both worlds. Their earliest ends are at or before $z$, their latest ends at or after $t_0$, and the gap is still at most $D$. Report the midpoint. This last case prevents silence itself from distinguishing the worlds.
4. Through the last useful commitment all visible events thus agree with the base. A nominal start already committed for later can be treated as fixed at its latest legal commitment. Any remaining start after that deadline has $x<Y(v)$. Use the latest slow low end for both, with a common charge reading, by the late case of the common-end construction. All further choices can depend on those new reports. The two alternatives continue to agree with each other. Their reference targets differ by $d'+2u$, a contradiction.

For this fixture $c=a$ even at zero lag. The full fixed-batch count is therefore sharp. The proof only gives a lower bound on a subinterval if $c>a$. An explicit check where the extra $D$ matters uses $L=T=Q=b=1,\ a=.48,\ r=2,\ \delta=.025,\ e=.04$ and zero mismatch and lag. At $d=26/175$ the old constant-prefix threshold is .558571, the new one .48. For the highest pair and $h=411/1400$, both alternatives stop at $391/700$ with charge $391/700$ while the base stops there with charge .48. All read .52.

## Exact finite count and unlimited-budget floor

Given an uncovered left edge $v$, take the largest allowed lead no greater than $X(v)$. Coverage extends to $(x-Y(0))/A$. No other admissible hit at that edge can reach farther. If the extension does not advance, points immediately to the right are uncovered, since there is a gap until the next tick. Repeat to $b-d$. Without ticks this is the affine recurrence $v\mapsto (X(v)-Y(0))/A$. The [packing](packing.csv) uses the continuous 48-test price 100.101877 mAh. Its 49 touching **open** intervals require 49 distinct starts on the base path. At either boundary the corresponding wider pair can still match. All six old constraints are checked in each world.

For phase checks write $g=L\Delta$ in consistent units. The first lead varies over one tick ending at $\min(X(a),L(T-\delta))$. At lead $x$ the next hit advances by the following integer number of ticks, subject to the upper limit on lead.

$$
\left\lfloor\frac{A X(0)-B Y(0)-(A-B)x}{A g}\right\rfloor .
$$

The setting changes only at the integer crossings, target $Y(b-d)$ and earliest admissible age. Project these thresholds modulo $g$ to the first tick. [grid.py](grid.py) checks every cut and each intervening open segment. The impossible fraction is computed by length.

For the unlimited-budget floor let $x,x+g$ be adjacent permitted leads. A single pair with inner targets $v,v+s$, $s>D$, survives all tests when $x\le Y(v;s)$ and $X(v;s)\le x+g$, using $s$ in place of $d$. Eliminating $v$ between $a$, $b-s$ and these two inequalities gives the largest candidate gap

$$
\min\left\{ b-a,\ x+p,\ q-x,\ r+kx\right\},
$$

$$
p=g-Ba+j+(1-B)D,\quad q=Ab+j+(1-A)D,\quad
k=\frac{A-B}{A+B-AB},\qquad
r=\frac{Ag+(A+B)j+(A+B-2AB)D}{A+B-AB}.
$$

Maximize over the lattice and $D$. The increasing terms meet the decreasing term at a peak located at $\max((q-p)/2,(q-r)/(1+k))$, before the constant cap. The two bracketing lattice values suffice. Include the largest permitted lead separately with only $q-x$ and $b-a$, because the preceding nominal age may be too early. Necessity follows by taking the largest lattice lead at most $Y(v;s)$ for any surviving pair. Sufficiency follows from the same physical early and late matches for that one pair. A finite set of all ticks in the relevant lead range attains the floor. No smaller guarantee is possible with feedback or without the shared-origin restriction.

## Independent replay and limits

The minute-grid witness gives reference charges **894.671278 and 997.814688 mAh**. Its only separating nominal ages are strictly between **246 and 247 min**. At 246 min the true charges 926.671278 and 946.671278 mAh both read 936.671278 mAh at age 327.702791 min. At 247 min both read 955.814688 mAh at 332.297209 min. [histories.py](histories.py) solves the continuous first intersections exactly. Substituting $t=h+q/r$ into a rising affine piece divides its value at $h$ by $1-L/r$. Minima and maxima commute with this solution since each piece minus demand strictly decreases. [Replay rows](replay.csv) use decimal display only. Tests check all nominal minutes 1–400, the two adjacent boundary observations against the complete prior update, rational phase boundaries, small grids by exhaustive subset enumeration and competing start, rate and mismatch settings.

The clocks here have a known shared origin. A different origin for each specimen, live rate or start information, a recovery curve altered by demand, or coupled errors require a new analysis. The previous [priority check](../../review/sources.md) includes classical sequential and parallel root search. This study tests a scheduling obstruction in an assumed assay, with no claim of experimental validation or patentability. A useful physical falsification would compare the same-age cutoff response at independently measured rates against the assumed shared curve before spending specimens on the predicted clock effect.

Run in this directory with Python 3.10+ and sibling files, with no external packages.

~~~sh
python3 -B test_pathcheck.py
python3 -B record.py
~~~

Add `--write` to the second command to rebuild the three CSV files.
