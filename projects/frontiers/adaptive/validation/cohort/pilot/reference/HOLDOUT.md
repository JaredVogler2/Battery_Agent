# An external falsification target without reusing the fitted response

[Measured study](README.md) · [Five versus fifty](AUDIT.md) · [Proposed pilot](../validation.md)

The latent charge at 330 minutes is not itself a meter reading. Two independent checks answer different questions. The first predicts an **observable pair of endpoint directions**. The second obtains reference bounds using **only monotonicity and independent measurements at stops**. Neither can validate all possible future specimens. These are hypothetical validation designs. They require validated cutoffs and laboratory oversight, and do not authorize cell operation.

## 1 · Opposed endpoint predictions

Freeze the pilot interval $[\ell,h]$ before unblinding any hold-out outcomes. Reserve two fresh matched specimens outside both calibration and estimation. A direct endpoint recorder independent of the controller must provide actual cutoff age and status, with separately calibrated clock and demand. Score its timestamps even if telemetry fails. Preregister whether a fixed pair is chosen in advance or its command ages follow a frozen rule from the completed pilot. The latter requires new recovery origins and adds real elapsed time and specimens.

Use seconds and mAh. Let $T=19800$, mismatch $u=32$, actual start tolerance $j=60$ s, stop stamp tolerance $\eta=30$ s, current bounds $r_-=673.2,\ r_+=686.8$ mA. Choose a desired stamp margin $m\ge0$. Choose the latest integer age passing the early-stop test and earliest integer age passing the late-stop test

$$h_E<T-m-\eta-j-3600(h+u)/r_-,$$

$$h_L>T+m+\eta+j-3600(\ell-u)/r_+.$$

For $h_E$, even the smallest virtual uninterrupted demand delivered by $T-m-\eta$ exceeds $h+u$. The inventory there is no greater than its value at $T$. The true first equality must therefore be earlier. For $h_L$ the highest demand by $T+m+\eta$ is below $\ell-u$, and the inventory is at least its value at $T$. By the model's strict demand advantage there can have been no earlier crossing. Continue no demand past cutoff in interpreting this comparison. The virtual continuation is purely algebraic. The stamps must lie strictly below $T-m$ and strictly above $T+m$, respectively. Both strict thresholds incorporate the possibility that the true start and the timestamp err in the adverse directions.

For a hypothetical 650–750 mAh result, at zero extra margin the two integer ages are 15,528 and 16,651 s. For the [pilot's synthetic snapshot](../synthetic_snapshot.csv) rounded outward to 684.066–708.935 mAh they are 15,747 and 16,473 s. [Computed thresholds](holdout.csv) include a 60-second sensitivity. If either observed endpoint is on the wrong side after independent verification of the experimental conditions, the joint premise is false for those specimens. Possible causes include the forecast, rate-dependent recovery, cell mismatch or unmodeled drift. The rule does not use the controller's inferred clock readings or its undisclosed charge estimate as reference data.

**A pair passing the sign test alone is weak evidence.** Retaining only these stamp directions, even the pilot's full slope assumption and the zero-margin synthetic pair give a simple outer interval of about **573.3–822.4 mAh**. For the late stamp, true end $t>T+m-\eta$ gives delivered charge at least $r_-(t-h_L-j)/3600$. Subtract $u$ and $L(t-T)_+$, then evaluate at the earliest allowed end since $r_-/3600>L$. For the early stamp use the latest end $T-m+\eta$, largest current and earliest start, adding $u+L(T-t)_+$. To assess width independently, retain the actual charge and timestamp.

## 2 · A check using a weaker model

[Independent checker](bracket.py) · [Synthetic examples](brackets.csv)

Independently log each fresh specimen's actual end $t_i\pm\eta_i$ and delivered charge $q_i\pm e_i$. The checker has no historical Zhang data, no readout rate, no nominal start, no slope bound, no command or occupancy model, and no assumption about silence. Ask only whether there is a continuous nondecreasing reference $F$ in $[0,Q]$ within $u$ of the true delivered charge **at each observed stop**. This retains a specimen premise, isolated from the stronger response law. Use separate measurement boxes. For each row clip the charge endpoints into the capacity range first, rejecting an empty interval. Write $p_i=t_i+\eta_i,\ s_i=t_i-\eta_i,\ l_i=\max(0,q_i-e_i-u),\ h_i=\min(Q,q_i+e_i+u)$.

A reference is consistent with a row iff $F(p_i)\ge l_i$ and $F(s_i)\le h_i$. Necessity follows from monotonicity. Sufficiency follows from continuity, since at some allowed age the reference must pass through the allowed interval. Across rows test $l_i\le h_j$ whenever $p_i\le s_j$. For sufficiency, at each endpoint take the largest lower constraint with due time at or before that endpoint, or zero. Connect those ordered heights linearly and extend constantly. This continuous nondecreasing curve meets every upper constraint. Adding a specified value at $T$ as both a lower and an upper constraint gives the **sharp interval**

$$\left[\max\left(0,\max_{p_i\le T} l_i\right),\
          \min\left(Q,\min_{s_j\ge T} h_j\right)\right].$$

Thus two readings whose end boxes straddle the target can leave the full 0–3400 mAh interval. A trusted earlier stop and a trusted later stop, each with 10 mAh charge error and 32 mAh mismatch, have width $q_{\rm later}-q_{\rm earlier}+84$ mAh away from clipping. To match 100 mAh the reading difference must be **at most 16 mAh**. If those readings are 695 and 705 mAh the bracket is 653–747 mAh. At 760 and 770 mAh the bracket is 718–812 mAh, excluding the synthetic pilot result. These are invented examples for verification only.

For a real independent campaign, set replication and acceptance criteria before opening results. Retain every eligible row, failed execution and unresolved time ordering. A disjoint reference bracket falsifies at least one premise. An overlapping wide bracket cannot establish calibration, and a narrow bracket still relies on exchangeability at observed stops. A physically measured rate-dependent capacity trajectory outside the common-reference model could pass a finite collection of tests.

~~~sh
python3 -B bracket.py --logs independent.csv
~~~

Supply fields `id,end_s,stamp_s,q_mAh,error_mAh` in the indicated units. There must be one distinct identifier per independently tested specimen.
