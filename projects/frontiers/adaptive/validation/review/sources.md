# F20 prior work and measurement audit

28 December 2026 · [Results](README.md) · [Earlier international review](../../../../../research/patents/international/recovery.md) · [Claim-screen records](screen.csv)

## The strongest challenges to priority

**Sequential and parallel search are classical even for this specific slope model.** Shmuel Gal and Willard Miranker, [Journal of Combinatorial Theory A 23, 1–14 (1977)](https://doi.org/10.1016/0097-3165%2877%2990074-7), solve both forms of search for a zero on an interval with divided differences between $m>0$ and $M$. Their [IBM Research abstract](https://research.ibm.com/publications/optimal-sequential-and-parallel-seach-for-finding-a-root) reports sequential contraction $[(1-m/M)/2]^n$ and a logarithmic sequential equivalent of a parallel round. This review verified the abstract and bibliographic record. The full article was unavailable here. Priority for the parallel search itself should be presumed elsewhere.

With fixed rate $r$, exact timing, no charge error and no specimen variation, writing $q(h)$ for the cutoff charge gives the observable $f(p)=p-q(T-p/r)$. Its zero is $F(T)$. As $p$ increases, $q$ decreases by between zero and $[L/(r-L)]\Delta p$. Thus $m=1$ and $M=1/(1-L/r)$ recover that sequential factor exactly. The one-batch result below our more general formula also has logarithmic sequential equivalence. [Chernous'ko (1968)](https://www.mathnet.ru/eng/zvmmf7252), already checked [in F20](../design.md#5-what-might-be-new), handles bounded value errors with slope limits.

Further mathematical comparisons warrant care.

* [Hasani Balyani, Movahhedrad and Mousavi Davoudi, arXiv 2611.19563](https://arxiv.org/abs/2611.19563) characterize feasible first hits from Lipschitz depth data, including joint feasibility, a critical slope and sharp diameters. This preprint concerns camera rays and sampled fields. It makes first-hit ambiguity and cone envelopes weak differentiators by themselves.
* [Walz et al., Computers & Chemical Engineering](https://doi.org/10.1016/j.compchemeng.2017.12.016) discuss bounded-error experimental design via constrained min–max optimization. This is a bibliographic lead only. Priority for general worst-case design is implausible.
* The [batch proof](theory.md) uses ordinary greedy interval hitting and backward induction. Its prospective mathematical contribution is the exact transition in the **combined** model with independent fresh-specimen departures, a hidden interval of demand rates, a nonlinear first cutoff and a separately bounded end-age reading. We have no priority finding for this combination.

**Battery teams already use channels in successive batches.** [Attia et al., Nature 578, 397–402 (2020)](https://doi.org/10.1038/s41586-020-1994-5), [accepted manuscript](https://www.osti.gov/servlets/purl/1647088), pp. 2–3, use early prediction and Bayesian optimization. The text describes 48 first-round batteries and four successive closed-loop rounds, 185 batteries in all. The task is selecting long-lived fast-charging protocols. This is strong prior physical evidence for the feasibility of batch iteration in a different measurement problem.

## US claims beyond the earlier screen

[claims.py](claims.py) applies three additional English document-level queries to the 470,163 US technical records with claims retained in the [pinned cache](../../../../../research/patents/international/README.md). The data originate with IFI CLAIMS Patent Services and Google, through patgr-data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We retained publication identifiers, dates, record signatures and normalized titles and added query labels. A title or separate claims in a document can supply different terms. There were 29 plan hits, 6 trial hits and 2 bounds hits, 37 documents overall. The plan rule combines experimental choice with repetition, the trial rule combines testing, rest, capacity, timing and cutoff, and the bounds rule combines an uncertainty or search term with discharge, measurement, timing and either cutoff or rest.

The following examples were selected by technical relevance. Check both independent claims and their dependencies. The record index drops a leading zero after the year in some US applications. Dates identify publications, without legal priority analysis.

| Source and checked locations | Technical overlap and limits |
|---|---|
| [US20190115778A1](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20190115778), 18 April 2019, claims 1, 4, 7–8, PDF pp. 6–7. [US10992156B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10992156), 27 April 2021, pp. 7–8, claims 1, 4–10, 13 | The strongest addition. Grant claim 1 selects charging policies, tests cells and applies optimal experimental design for subsequent experiments to optimize lifetime. Claim 4 explicitly uses available channels and batch count. Claims 5 and 7 treat repeated-policy spread and intrinsic cell variation, claim 8 shrinks a preliminary set with confidence, claim 9 classifies lifetime groups before a second phase, claim 10 samples multiple cells per policy and claim 13 validates to failure. The application already included the two-phase concept in claim 8. These are serious precedents for adaptive scheduling and replication. The found claims lack F20's worst-case common-age interval target and uniform per-history deviation bound. |
| [US11874333B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11874333), 16 January 2024, claim 1, p. 11 | Training and characterization sequences, controlled current, relaxation periods and voltage endpoints build a correction chart between fast and slow discharges for wear assessment. Claim 1 explicitly measures each characterization discharge time to deduce capacity from current and time. This anticipates combining rests and timed rate controls. |
| [US12411181B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12411181), 9 September 2025, claims 1, 20–21, 24–26, pp. 9–10 | Simultaneous channels, executing a stored test schedule, programmed current, measurement acquisition, controller instructions and capacity appear explicitly. Claim 1 specifies a particular hybrid circuit. Generic scheduling software is only one element. |
| [US12092699B1](https://patents.justia.com/patent/12092699), 17 September 2024, claims 1, 15, 22, indexed text and HTML | Rest duration before and after charging contributes to uncertainty in a second state-of-health estimate. Distinct from an independent clock correcting the age at which charge collection stops. |
| [US12474238B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12474238), 18 November 2025, claim 2, p. 21 | An active-learning planner specifies a next batch of films. It concerns material screening involving direct ink writing. |

A strong combination challenge joins the formation-testing planner and cell-spread calibration of US10992156B2 with the cutoff-time validation in [US11526639B2, claims 8–9](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11526639) and established parallel root search. Our queries also returned this last patent and its application, which are positive controls. Those references make a broad equipment or workflow claim especially weak. A deterministic theorem with a falsifiable verification experiment is a stronger publication direction.

This is a relevance screen. The initial text gates miss general numerical methods, control and metrology patents, and the present rerun excludes foreign documents. It omits descriptions outside the selected primary checks, non-English variants, prosecution histories, legal status and family or priority resolution. We did not search all claims manually. A failure to retrieve language establishes no novelty, validity or freedom to operate.

## A measured countercheck on the endpoint definition

[D. I. Suryanti et al., Aviation (2026)](https://doi.org/10.3846/aviation.2026.27048), [full article](https://journals.vilniustech.lt/index.php/Aviation/article/download/27048/13474), ``2.2–2.3 and Table 2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), report nine cycles in a 19.2 Ah Li-ion pack. At C/20 the rows labeled 0.5, 1 and 2 hours have 17.607, 17.727 and 17.553 Ah for integrated capacity, with voltage recoveries 1.78, 2.07 and 2.28 V. The protocol includes rest before discharge and again **after** discharge. The tabulated Ah integrate the main discharge to 20 V. There is no second post-cutoff discharge measuring the returned charge.

Suppose one misread the three Ah numbers as post-cutoff returns. At 0.96 A the putative end ages $h+q/r$ increase, yet the last charge falls by 174 mAh. With exact readings, a common monotone reference would require at least 87 mAh of mismatch each way. The midpoint constant fits all three with that allowance. That calculation diagnoses the risk of using the wrong endpoint. It gives no mismatch estimate for the actual pack. The paper reports current accuracy relative to full scale, so these values also cannot calibrate the assumed F20 coulometer.

## Search and source replay

The literature review used Crossref title searches for parallel root search under slope constraints, bounded-error design, batch battery testing, recovery and rest capacities, plus OpenAlex citation links for Gal and Miranker. Selected papers were checked against the links above. This was a targeted review. The publisher's full text for Gal and Miranker could not be checked. The IBM abstract is sufficient to treat the underlying sequential/parallel search problem as prior work.

For the optional patent replay use the [international cache instructions](../../../../../research/patents/international/README.md) with zstandard and run `python3 -B claims.py CACHE > /tmp/F20_claims.csv` here, then compare to [screen.csv](screen.csv). The original US PDFs were checked using official page images or OCR. SHA-256 pins for independently retrieved copies follow.

```text
20190115778 ae315abef5b79df89bec4d05fc005f962da9b6afc3385d8f6beaa6602f29f5f0
10992156    f0a48d387262b302d1fc14125958c87c41b01ba289fc8117c85da662836c648e
11874333    fcf0801ac00087234427e6743fea41f2ad5017d742bc1182012010568c1f8279
12411181    86cc4a84385a203d4abc94727a641a844d34ac3dce6b1f62fd8a3b8d85427c74
12474238    44e84020c0dc5050c2ded6647b3d6c4756509135e2cedc9faf4a921217d2287c
Attia       322b305eb39468c59e9fd64c9d597f92744cf020f3cca19427084ca13ddfbe9c
Suryanti    e30b90c076a251fa5f6b8c20135852cdc7512eaf81cf7e4942ccfa1130131417
First-hit   496dba5c3fbb13f72963a02ab5c8b96214ee04b45185de44d105c793f9540328
```
