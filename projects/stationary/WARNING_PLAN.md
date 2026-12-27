# Early thermal warning test · 2026-12-27

Question — Can surface temperature early in a charge flag large input/output charge imbalance in a commercial high-energy sodium model?

Development observations include the original 10 and 25 °C rate sweeps and the temperature rise in cold cell 001. Before scoring, we inspected the later command numbers and sample 25 °C currents. Test the rule on previously unscored later blocks (lines 110–111 and 114–115) in the same 10 and 25 °C HAKADI records and both sweep and later blocks in the four new 20 °C HAKADI files. Report these separately. The later blocks change discharge rate at nominally fixed charge settings, so they stress the interpretation of the label.

- Flag a cycle if T1 has risen at least 5 °C from its running minimum during charging by the time 60% of nominal Ah has been added. Use samples up to that point only. A short charge without a crossing cannot be scored. Report missing or incomplete records.
- Target net charge input minus discharge greater than 15% of nominal Ah in the same pair. This is an analysis threshold, with no safety or manufacturer significance.
- Compare with the simpler rule of flagging every 10 °C record. Require at least 90% sensitivity and at most 10% false positives across the combined test records plus better balanced accuracy than the temperature-only rule to prioritize a trial. If either class is missing, report undefined rates. Preserve failures. Report warning time before charge ends and breakdowns by cell.
- No inference of internal fault or causal heating. Measurements are clustered by cell and protocol. Do not tune the thresholds after scoring.
