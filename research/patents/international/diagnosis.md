# F16 · Prior claims on diagnosing leakage from charge history

28 December 2026 · [Measured bypass challenge](../../../projects/frontiers/diagnosis/validation/) · [Unknown inventory extension](../../../projects/frontiers/diagnosis/validation/extension/)

**The core estimator has a close published predecessor.** A US patent already describes dividing the difference between charged and discharged capacity by the sum of the two durations, then using a representative voltage to calculate short resistance. Reporting conductance, integrating the actual voltage trace or removing curve alignment gives little technical basis by itself for a broad novelty claim. The more useful research question is when imperfect measurements rule out a sustained load even without equal endpoint charge.

## The closest equation and what the claims require

[US-10908227-B2](https://patents.justia.com/patent/10908227), 2 February 2021, claim **1** requires a capacity–voltage characteristic, point alignment against a comparator, a normality decision using the alignment or coulombic efficiency and resistance calculation from aligned information on abnormality. Claim **4** specifies shifting a curve to align a coordinate. Claims **11** and **12** separately specify historical comparators and opposite charge/discharge characteristics. **The decisive equation is in the description accompanying Figs. 4D–4E.** For corresponding voltage intervals it gives, in simplified notation,

$$I_{\rm isc}=(\Delta Q_c-\Delta Q_d)/(\Delta t_c+\Delta t_d), \qquad R_{\rm isc}=V_{\rm isc}/I_{\rm isc}.$$

Either endpoint or their average can supply $V_{\rm isc}$. The [USPTO scan](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10908227), PDF p. 28, col. 18, confirms an apparent repeated equals sign on the discharge-time line. The next line explicitly uses the sum of durations in the current denominator. [F16](../../../projects/frontiers/diagnosis/validation/METHODS.md) uses the signed net charge $z$ over two recorded legs divided by $J=\int V\,dt$ across those legs. It checks voltage cutoffs, omits gaps and does no characteristic-point alignment or prior abnormality decision. On identical windows and for nonzero imbalance, choosing the time mean $J/H$ over duration $H$ as representative voltage makes the two readings reciprocals. More generally, partitioning the same history and weighting each local $z_k/J_k$ by $J_k$ gives exactly $z/J$.

**Retrospective control.** On the same 50 external-bypass cycles from ten [Cui et al.](https://doi.org/10.1016/j.patter.2023.100732) NCM811 cells, mean absolute errors were **17.059, 5.161 and 4.826 mS** using the nominal low, midpoint and high cutoff voltages. A single development-set voltage gave **2.742 mS** versus **2.588 mS** by integrating the trace. This replaces the denominator only. It does not reproduce the patented alignment method or test internal faults. The mean gain over calibration was 0.155 mS before rounding the two scores, yet only **four of ten cells** benefited on average. Individual gains ranged from −0.287 to +1.091 mS. Each cell contributed five cycles. [Inputs](../../../projects/frontiers/diagnosis/validation/features.csv) · [Calibration](../../../projects/frontiers/diagnosis/validation/exposure.csv)

Run in this directory with Python 3.

~~~python
import csv
from statistics import mean

with open("../../../projects/frontiers/diagnosis/validation/features.csv") as f:
    rows = [r for r in csv.DictReader(f) if r["group"] == "CC811"
            and r["shunt"] == "1" and 10 <= int(r["slot"]) <= 100]
assert len(rows) == 50 and len({r["cell"] for r in rows}) == 10
def error(r, v):
    j = float(r["volt_hours"]) if v is None else v * float(r["active_h"])
    return abs(float(r["net_mAh"]) / j - 1000 / int(r["slot"]))

for v in (2.75, 3.475, 4.20, 3.79981074, None):
    print(v, round(mean(error(r, v) for r in rows), 3))
gains = []
for k in sorted({r["cell"] for r in rows}):
    cell = [r for r in rows if r["cell"] == k]
    assert len(cell) == 5
    gains.append(mean(error(r, 3.79981074) - error(r, None) for r in cell))
print(sum(x > 0 for x in gains), mean(gains), min(gains), max(gains))
~~~

## Other claims that change the comparison

| Document and selected claims | Overlap and remaining difference |
|---|---|
| [US-11456610-B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11456610), 27 September 2022, **1, 3–7** | Claim 1 thresholds the charge–discharge capacity difference between repeated visits to a reference state of charge. Claim 3 tests elapsed time. The chain 4–7 includes capacity heights and voltage, current, temperature and interval checks. F16's two terminal cutoffs do not establish a return to equal stored charge. |
| [US-11215679-B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11215679), 4 January 2022, **1, 9–10** | A highest-voltage reference cell at charge end, changes in relative capacity over time, leakage current, mean voltage, resistance threshold and a specific sampled filter. [US-11867765-B2](https://patents.justia.com/patent/11867765), **1, 2, 4**, uses an updateable virtual cell, voltage-derived remaining capacity and changes in the model discrepancy. Its description explicitly gives average voltage divided by leakage current. F16 needs neither reference. |
| [US-2026235681-A1](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20260235681), 13 August 2026, **1, 4–6, 9, 13, 17** | The system compares charging data with a reference. Claim 4 divides excess integrated current by a time difference, then average voltage by the inferred current. Claim 6 uses the **difference** of test and reference durations. Method 9 divides module impedance by $N^2$ to estimate a minimum for one cell. Claim 17's separate dependency branch uses endpoint voltages. These differ from two measured legs on one cell. |
| [US-12656400-B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12656400), 16 June 2026, **1, 3, 8, 11–13** | Select a window with nearly zero net charge and specified absolute throughput. Use energy loss to estimate charge loss rate and indicate a possible short. In claim 13 the denominator is $\int(v+iR)\,dt$. At exact balance with constant $R$ this is precisely $J$. The numerator is energy, so the quotient has units of current. Claim 12 separately specifies a resistive loss correction. Repeated windows already appear in 3. |
| [EP-4585947-A1](https://data.epo.org/publication-server/rest/v1.2/publication-dates/20250716/patents/EP4585947NWA1/document.pdf), 16 July 2025, **1–4, 8** | Adjust supply current until voltage stabilizes. Use current as self-discharge under those conditions, combine experimental results with Arrhenius modeling for storage prediction and screen twice. This is an active measurement and storage model. F16 replays recorded cycling. |


## Where a narrower comparison remains open

The [bounded history test](../../../projects/frontiers/diagnosis/validation/extension/METHODS.md) checks **every contiguous interval** with unknown entering inventory in $[0,C]$, upper net input $A^+$ and lower voltage integral $J^-$. A constant conductance $g$ must satisfy $gJ^-_{ij}\le C+A^+_{ij}$. At zero-load infeasibility the records and assumptions conflict. Otherwise the minimum resulting upper bound is sharp for that checkpoint model. None of the selected dependencies above specifies this whole test, its one-sided exclusion or the separate minimum-event calculation under a cap on background loss.

The combination argument is strong. [Reichl and Hrzina](https://doi.org/10.1016/j.est.2017.12.006) studied capacity-based short detection. [Movassagh et al.](https://doi.org/10.3390/en14144074) treat integration errors. [Wang and Ramírez-Mendoza](https://doi.org/10.37394/23202.2022.21.1) use bounded-error battery state estimation. For fixed $g$, the storage deficit updates as $d'=\max(0,d+gJ^--A^+)$. This is the familiar [sequent peak recurrence](https://doi.org/10.1016/0022-1694%2886%2990146-0) applied to the battery balance.

**Decision.** Retain an instrument audit that reports the limiting interval and distinguishes a meter/model conflict from exclusion of a proposed sustained bypass. Require independent branch-current measurements, blinded intervention order and calibrated uncertainty. Beat the simpler first-charge-end to any discharge-end check on predefined partial histories before advancing hardware. Both excluded ≥10 mS on 48 of 50 ordinary CALCE transfer files. Those data cannot certify the absence of internal shorts.

**Coverage.** The [screen](screen.py) matched 943 F16 publications across [five rules](motifs.py). Of 695 US records 694 carried claim text. The 147 EP and 101 WO records were title-only. We separately checked the EP PDF, US images including 11,456,610 p. 13, 11,215,679 p. 20, 2026/0235681 pp. 12–13 and 12,656,400 p. 15, and selected linked descriptions. Check the original equations where text flattening loses division signs. WO-2021258472-A1 remains a title lead on quantitative diagnosis by capacity estimation. Term gates can miss uncued disclosures and combine elements from different claims. This selected technical comparison leaves family coverage, status, amendments, prior public disclosures, patentability and clearance unresolved.
