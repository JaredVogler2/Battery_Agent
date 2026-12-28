# How much of a sodium cell's net charge can represent irreversible loss?

**M11–12 · 28 December 2026 · Exploratory full-cell accounting and profile test**

[Plan and subsequent extensions](PLAN.md) · [Calculation](../../projects/materials/scripts/sodium_inventory.py) · [Offline tests](../../projects/materials/tests/test_sodium_inventory.py) · [Earlier energy reconstruction](../sodium-profiles/)

## Finding

Sodium oxalate in Qin and colleagues' full cell could provide at most **44.48 mAh per gram of sodium vanadium phosphate (NVP)**. The largest extra discharge in the first 103 cycles was 38.87 mAh/g, within this allowance. The first extra charge was 69.17 mAh/g. Assigning all of that charge to the additional sodium would exceed the allowance by **24.70 mAh/g**.

Voltage profiles add a separate constraint. The extra capacity delivered before reaching a given voltage varies substantially with the voltage selected. Even allowing ±20 mV per sample, the range of those differences was at least **25.70 mAh/g in every one of 97 matched discharges**. A horizontal translation plus extra capacity at the ends cannot reproduce the profiles.

A model allowing sodium to redistribute between two electrodes is harder to reject. The profile ranges alone fit its necessary inventory bound. But if the previously accumulated extra net charge is also counted as permanently lost sodium, too little remains to satisfy that bound. In an exploratory test using direct charge endpoints, the smallest shortfall was approximately **7.83 mAh/g** across the matched cycles after the specified allowances. This result challenges the joint interpretation. It does not identify the chemical route responsible or measure sodium loss directly.

## Evidence and comparison

Nan Qin, Yifan Li and colleagues, [*Integrating dry-processing and pre-sodiation enables high-energy sodium ion batteries*](https://doi.org/10.1038/s41467-025-66492-3), *Nature Communications* 16, 11474 (2025). We inspected the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12748663/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM1_ESM.pdf) and [Source Data workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx). The authors report presodiation, changes in porosity, ion transport and cycling. We apply the [M05 external charge calculation](../sodium-comparison/) to this different study and derive a separate constraint from the discharge voltages.

Figure 7 and the methods on PDF pp. 9–11 describe cycling at 0.2 C after 0.1 C precycling and a single plotted cell history per arm. Index $n$ is the cycle number in worksheet `Figure 7e`. We read capacity and coulombic efficiency from B–C for control and E–F for the oxalate cell. Each specific charge or capacity is per gram of NVP unless marked otherwise. This interpretation follows the active-material convention and Supplementary Table 14 conversions. The two cells have different masses.

| Cycle-test masses from Supplementary Table 14, p. 51 | NVP, mg | Hard carbon (HC), mg | Sodium oxalate, mg |
|---|---:|---:|---:|
| Control | 59.49 | 31.94 | 0 |
| Oxalate | 61.43 | 32.30 | 6.83 |

We use the [M09 numerical alignment](../sodium-profiles/) of `Figure 7f` profiles, with control column-pair index $n-5$ and treated index $n-3$. The shared evaluation window is $n=7,\dots,103$, or working index $k=n-3=4,\dots,100$. All 194 discharge endpoints in this window match the corresponding 7e capacities at the exported precision. The earlier records contribute to the charge accounting. We keep the rate-test cells and the pouch simulation separate.

## M11 · A charge ceiling independent of the shape of the curves

Grant one electron for each of the two Na atoms in $\mathrm{Na_2C_2O_4}$. Complete conversion gives 400.03 mAh/g of salt. The resulting ceiling is

$$
P=\frac{6.83}{61.43}\frac{2F}{3.6\,M_{\rm salt}}=44.47666\ \mathrm{mAh/g}.
$$

Here $F=96485.33212$ C/mol, $M_{\rm salt}=133.99754$ g/mol and $M_{\rm NVP}=455.761596$ g/mol for $\mathrm{Na_3V_2(PO_4)_3}$. The denominator is the treated cell's NVP mass. We grant full access to the dose regardless of conversion efficiency.

Let $\Delta$ mean treated minus control after normalization. With discharge $D_i$, efficiency $e_i$ in percent and charge $C_i=100D_i/e_i$, define

$$
J_n=\sum_{i=1}^n\Delta(C_i-D_i),\qquad Z_n=J_{n-1}+\Delta C_n,\qquad J_0=0.
$$

$J_n$ is the difference in net external charge through discharge $n$. $Z_n$ evaluates the same difference at the preceding charge endpoint. Neither sums repeated discharge as fresh sodium. If each net electron represents one Na extracted from a fixed stock, the untreated stocks per gram are equal and treatment never increases access to native sodium, then $Z_n\le P$.

The first charges reconstructed from 7e are 110.32 and 179.50 mAh/g. Table 14 also lists 110.32 and 179.48, giving a 69.16 difference. The first discharge difference is 25.15. In 7e, $J_1=44.02$ and $J_2=27.92$. The treated second-cycle efficiency is 115.19%. Its inclusion lowers accumulated net charge. These data alone caution against treating all net charge as permanent loss.

### A second chemical check without control subtraction

A hypothetical NVP reaction taking both vanadium ions from +3 to +4 supplies two electrons per formula, or 117.61 mAh/g. Adding the full oxalate allowance leaves **17.41 mAh/g** of the treated first charge unexplained, equivalent to a total requirement of 2.296 electrons per NVP formula after subtracting the salt. Allowing all three Na per formula instead gives a 176.42 mAh/g host ceiling and removes the deficit. These are stoichiometric scenarios. The [charge calculation](../../projects/materials/results/profiles_inventory_redox.csv) cannot determine actual vanadium valence, accessibility of a third sodium, or how much current went into side reactions.

### Cross-check with the charge branches

The first analysis uses efficiencies throughout. The follow-up keeps that reconstruction for $n=1,\dots,6$ and then uses the final capacity before the blank row separating the two branches in each 7f pair. The discharge branches restart at zero. We find [maximum absolute charge differences](../../projects/materials/results/profiles_inventory_crosscheck.csv) from 7e reconstruction of 0.01246 mAh/g or less for control and 0.01036 or less for treatment. These are alternative exports from the same experiment. The second calculation limits accumulation of efficiency uncertainty.

| Charge source and allowances | $Z_n$ above maximum dose, cycles 1–103 | Smallest lower bound on $Z_n$ | Lower bound on $J_{103}$ |
|---|---:|---:|---:|
| Efficiencies, nominal | 103 | 54.00 | 30.34 |
| Efficiencies, display | 103 | 53.20 | 29.55 |
| Efficiencies, stress | 81 | 38.60 | 14.95 |
| Direct after cycle 6, nominal | 103 | 54.09 | 30.43 |
| Direct after cycle 6, stress | 103 | 50.80 | 27.13 |

[External balances](../../projects/materials/results/profiles_inventory_charge.csv). Display and stress cases allow ±0.005 mg per mass and ±0.005 mAh/g per reported capacity, including each direct endpoint. The capacity origins stay fixed. The efficiency allowances are ±0.005 and ±0.1 percentage points respectively wherever efficiency is used. These are sensitivity choices without instrument certification. The favorable mass corner raises $P$ to 44.51284 mAh/g.

We keep the reported specific capacities on their NVP basis when varying the masses. A systematic error in that normalization would affect several quantities together and is outside these sensitivity cases. For each endpoint we minimize the treated value and maximize the control value. Both charge and net charge decrease as efficiency rises. At fixed efficiency the coefficient multiplying capacity is $100/e$ for charge and $100/e-1$ for net charge. The latter can be negative. For direct data the smallest net difference takes low treated charge, high treated discharge, high control charge and low control discharge. Endpoint lower bounds can use different corners.

## M12 · How much exchangeable inventory must still be present?

For every matched discharge take the first descending crossings of 15 thresholds from 3.6 to 2.2 V in 0.1 V steps. Write $X(V)=q_1(V)-q_0(V)$ for the difference in discharge capacity reached at voltage $V$, and $R=\max X-\min X$ across thresholds. If the profiles differ only by a horizontal shift on this shared voltage interval, $R=0$ even when the shift varies between cycles. Each threshold must lie on the common branch for that prediction.

The nominal crossing uses piecewise-linear interpolation, preserving repeated capacity coordinates. With voltage allowance $d$, use the capacity just before the first sample at or below $V+d$ as the lower bracket, and the first sample at or below $V-d$ for the upper. Expand by half a capacity tick on either side, including for $d=0$. This requires ordered capacities and no hidden between-sample crossing outside those brackets. Subtract opposite endpoints to form $[l_V,u_V]$ for each difference. A conservative lower bound is

$$
R^-= \max(0,\max_V l_V-\min_V u_V).
$$

| Working indices | Count | Nominal $R$ range | Smallest $R^-$ at ±5 mV | Smallest $R^-$ at ±20 mV |
|---|---:|---:|---:|---:|
| 4–20 | 17 | 36.91–41.14 | 36.23 | 34.44 |
| 21–50 | 30 | 31.44–36.72 | 30.81 | 29.26 |
| 51–100 | 50 | 27.78–31.25 | 27.20 | 25.70 |

[Profile results](../../projects/materials/results/profiles_inventory_shape.csv). All 97 pairs exclude a pure shift under these allowances. The largest nominal range, 41.14 mAh/g, is below the initial oxalate allowance. A change of profile shape alone does not exclude redistribution of the added sodium.

### Allow different electrode balances and unknown starting states

Consider a common voltage law within each matched pair, strictly decreasing with positive-electrode sodium $p$ per gram of NVP and strictly increasing with negative-electrode sodium $a$ per gram of HC. It may vary from cycle to cycle. Assume one-for-one sodium transfer on discharge, fixed exchangeable inventory during that discharge and no different polarization between arms beyond the allowed voltage error. Write $r_j$ for HC mass divided by NVP mass. In arm $j$, the positive-electrode amount is $p_j^{\rm start}+q_j(V)$, and total exchangeable inventory is $S_j=p_j+r_j a_j$.

At equal voltage $\Delta p$ and $\Delta a$ must have the same sign, or both vanish. Suppose the treatment provides nonnegative excess inventory $\delta=S_1-S_0$. Because $r_1<r_0$,

$$
\Delta p+r_1\Delta a=\delta+(r_0-r_1)a_0\ge0 .
$$

Both differences must therefore be nonnegative. Allow all three native Na per NVP formula to be available to the control, with no other source of mobile sodium. Then $r_0a_0\le S_0\le S_* =176.42$ mAh/g. Hence

$$
0\le\Delta p\le\delta+\eta,\qquad
\eta=(1-r_1/r_0)S_*,\qquad R\le\delta+\eta .
$$

The last inequality follows because $X(V)$ and $\Delta p$ differ by a constant starting-state offset. This bound allows unknown initial partitioning. The ratio correction is 3.646 mAh/g nominally and at most 3.729 under the mass allowances. We maximize $P$ and $\eta$ separately, which favors compatibility. No pair violates this necessary condition with $\delta$ allowed to reach $P$.

### Can the same sodium already have been lost?

This joint test was added after examining the individual results. Let $L$ be excess irreversibly lost sodium through the prior discharge. If no new relative advantage arises before the current discharge, then $\delta\le P-L$. Combining this with the profile bound gives

$$
J_{n-1}-L\ \ge\ J_{n-1}+R^-_n-P-\eta .
$$

A positive lower bound excludes treating **all** the prior net difference as excess irreversible loss. It can reflect sodium still in the electrodes, charge unrelated to sodium transfer or failure of another assumption. The test does not require that every irreversible loss occurred at the first cycle.

| Charge source, ±20 mV throughout | Positive bounds out of 97 | Smallest bound | Largest bound |
|---|---:|---:|---:|
| Efficiencies, nominal | 97 | 11.10 | 20.50 |
| Efficiencies, display | 97 | 10.22 | 20.31 |
| Efficiencies, stress | 72 | −4.12 | 19.03 |
| Direct after cycle 6, stress | 97 | 7.83 | 19.03 |

[Joint results](../../projects/materials/results/profiles_inventory_joint.csv). In the last row the minimum bounds in the early, middle and late groups are respectively 17.97, 12.95 and 7.83 mAh/g. For example, at $k=4$ the previous net excess is at least 28.621 mAh/g. A crossing range of at least 38.65 requires at least $38.65-3.7281=34.92$ mAh/g of additional exchangeable sodium. At most $44.5128-34.92\approx9.59$ mAh/g could have been lost under this model. That leaves a lower limit of approximately 19.03 mAh/g of the net excess to explain.

**Sensitivity to accumulated error.** In the direct calculation a further allowance $b$ per direct charge or discharge endpoint in the balance reduces the lower bound at $k$ by $4(k-4)b$. This holds the startup and profile tests fixed. There are two arms and two endpoints per preceding directly measured cycle. Dividing each positive bound by this coefficient and taking the minimum for $k>4$ gives **0.020605 mAh/g** at $k=99$ beyond the stress allowance. That much additional adverse error can remove the guarantee at one index. This concerns the calculated guarantee only. Shared calibration, a capacity-scale change and simultaneous shifts of the profile coordinates need separate modeling.

## Decision and limits

Track the net charge carried between endpoints separately from any inferred sodium loss. Assigning the entire balance to irreversible loss conflicts with the discharge profiles under the assumptions above. A single shift of an otherwise fixed discharge curve is also inadequate. The less restrictive inventory explanation remains possible if part of the accumulated charge is still reversible or other assumptions change.

The positive bounds are conditional on the two-electrode voltage law and the initial stocks. Flat electrode potentials, rate-dependent hysteresis, a different charged state, loading or current normalization, and changes in conductivity, transport or accessible active material can all affect the comparisons. Qin et al. report changes in porosity and interfacial behavior. This analysis cannot distinguish those mechanisms from changes in sodium distribution. In particular, the stock argument can fail if more native sodium becomes exchangeable, a further sodium source is available, or the treated cell has less exchangeable sodium than the control. These are repeated observations on one pair of histories, without independent replicate statistics. The profile and charge channels can share integration errors.

The next discriminating evidence would be matched positive and negative electrode potentials, independent measurements of sodium remaining mobile at the discharge endpoint, and original charge integrals with calibration and mass records. Apply the fixed voltage grid and budget to an independent cell pair before generalizing. The current evidence supports a test of charge accounting, without a recommendation on additive dose or operating conditions.

## Reproduction and source rights

Qin et al. retain credit for the primary measurements. The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). This repository provides our calculations and aggregate findings. It does not redistribute the source workbook, adapted source files or traces. Consult the publisher for source reuse conditions.

Python 3.10+ with the standard library. The offline tests include independent enumeration of measurement corners, a crossing with repeated capacity and voltage reversal, a synthetic electrode model and checks against the saved summaries.

~~~sh
python3 -B projects/materials/tests/test_sodium_inventory.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx
python3 -B projects/materials/scripts/sodium_inventory.py --source /tmp/qin.xlsx
~~~

The [shared reader](../../projects/materials/scripts/sodium_profiles.py) verifies workbook SHA-256 `c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d` before parsing. The default replay compares all five outputs byte for byte. Add `--write` to regenerate them. Extra digits enable verification of calculations, without implying that level of physical precision.
