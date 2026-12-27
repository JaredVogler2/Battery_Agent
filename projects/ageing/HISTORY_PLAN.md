# A11 · Does a previous prediction error help estimate available energy?

2026-12-27 · Exploratory secondary analysis. The [A07 predictions](results/voltage_predictions.csv), including all targets below, are known. We saw that cells 038, 039, 044 and 047 have large, persistent errors. The two observations at 3.233 and 3.235 V prompted a separate analysis of the limits of a fixed voltage curve. This record precedes scoring the bias corrections. It does not establish independent validation.

For the 22 serials with both a ninth and a final measurement after four hours of rest, use only first calendar visits of other cells for the A07 voltage table. Compare the following conventional estimates of signed Wh in steps 11 and 12 before recharging.

- The unchanged lookup at the final rested voltage.
- The same cell's measured ninth-visit Wh, carried forward without adjustment.
- The lookup plus that cell's measured ninth-visit residual (measurement minus estimate). Equivalently, add the change in the lookup between visits to the previous measured Wh.
- The lookup plus the mean ninth-visit residual across the other tested cells. Compute each donor residual using the target cell's training pool with the donor also removed. This avoids putting the target serial into the population correction.

Use measured ninth-visit Wh only for the stated comparators. Do not clip errors, tune a coefficient or exclude outliers. Check that all ninth tests precede the final records. Compare absolute error, signed bias, worst overestimate, worst absolute error and per-cell wins. Show results by storage temperature and charge target, and repeat the mean comparisons leaving out each storage condition in turn. Evaluate all 22 including cases of substantial voltage change. Evaluate the four cells that motivated the study separately from the other 18. Neither subgroup is a blind test.

To justify further testing of the per-cell correction require mean absolute error under 0.10 Wh, at least 20% below both unchanged lookup and carry-forward, and no overestimate exceeding 0.25 Wh. Keep all contrary results and report the population comparator even if it beats the per-cell correction. No operational use follows. A true test requires successive visits on other cells with logged rest, current, voltage calibration, elapsed time, temperature and differing initial charge. A previous measured residual costs a prior discharge.

[Source study](https://doi.org/10.1039/D6EB00020G) · [Bahrke et al., TUM dataset](https://doi.org/10.14459/2026mp1840745) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All methods here are ordinary empirical comparisons of public data.
