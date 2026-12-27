# A02 · Can a short discharge estimate capacity on a new cell?

2026-12-27 · Protocol recorded before model scoring. We saw the archive inventory, a temperature and efficiency study on related cells and four format examples (001/7804, 046/7962, 081/3961, 091/507). Three of these examples enter the sample. File retrieval began before this record. The task is diagnostic estimation on a partial check-up, not future lifetime forecasting.

## Data and decision

Take the first four distinct MATLAB digests per normalized cell in ascending hexadecimal order (the smallest group has four records). Fetch their matching text exports, using the pinned archive manifest. This avoids weighting longer records more and samples without reading the outcome or taking a time window. The selection may not cover the whole ageing trajectory. No replacement for failed checks. Report every exclusion and repeat the complete analysis on a common set of records across cutoffs. Require all nine protocols and at least 30 serials. If the source structure changes, document any necessary parser amendment before scoring.

Predict total delivered mAh of the first 0.5C reference discharge (Basytec 17 plus 18, constant current and voltage hold) after its preceding charge. Use recorded voltages only, at whole minutes from minute one to the cut, using the last reading no later than each cut (allow 1 ms clock rounding). Require at least 30 minutes on line 17, samples no more than 15 seconds old, mean current magnitude within 2% of 0.625 A on that step and mAh agreement to 0.5% between step totals and integrated current. Verify file labels against measurement serials and report ambiguities. Exclude malformed steps. No future normalization, date, identity, earlier check-up, temperature, charge outcome, end time or channel as model inputs.

## Primary analysis

Evaluate a fixed nearest-neighbor regressor at 15 minutes (Euclidean voltage distance, 1 neighbor, mean tied labels). Compare cell-weighted mean absolute error across the A01 three serial folds against the average of 100 matched record splits. For each seed 0–99 independently permute the existing fold labels within each protocol using NumPy default_rng in sorted protocol order with records ordered by cell and digest. Every check-up is scored out of fold once per partition. This controls training count and protocol mix. Use mean per-cell error, then average cells equally. Report the distribution over shuffles as split sensitivity, not independent experiments. Flag practically relevant optimism if the mean shuffled error is at least 10% below grouped and the direction persists in each leave-one-cell-out summary of paired scores. Do not use that threshold as a significance test.

## Controls

- Repeat for a train-only median, a ridge model (training-set z-scored voltage columns, unpenalized intercept, sum-squared-error penalty coefficient 1) and 5- and 30-minute cuts. Include the 15-minute voltage alone as a one-feature ridge comparator. Report held-out protocol error separately.
- For a duplicate-path stress test, keep the 15-minute grouped nearest-neighbor fit and add one exact training twin for each test record with a curated copy. Compare on identical targets. This intentionally contaminated case illustrates a failure mode, not a random split estimate or deployable performance.
- Assess a practical diagnostic screen. Advance the 15-minute ridge model to **external testing only** if its grouped MAE is below 5% of nominal capacity (62.5 mAh) and at least 20% below the median baseline. Check absolute error tails, bias, per-cell and protocol heterogeneity before recommending any use. Estimate possible time savings on the discharge only. The preceding charge is required. The protocol does not validate a new test that physically stops early.

## Additional sensitivity before model scoring

During parsing we found a complete discharge whose constant-current step lasted only about 25 minutes (001/9123). Retain the original 30-minute eligibility rule for every primary comparison. Also score the 15-minute models alone on the broader population reaching 15 minutes. Mark this exploratory and inspect tail errors because short discharges may be precisely the ones a screen should detect. Compare against the charge Ah recorded on steps 14 + 15 as a separate no-fit proxy, using its value directly. Keep those readings out of all voltage models. The practical diagnostic question requires competing against information already available when discharge begins.
