# R2: notes on suspicious or fragile findings (written by hand after the run)

All numbers are from `results/r2/r2_report.md` / `r2_summary.csv` / `gpr_runs.csv`.

1. **The PASS is narrow.** At k = 3, method (ii) has mean in-range coverage 0.854,
   0.004 above the 0.85 threshold. Method (i) at k = 3 is 0.843 and would not pass. At
   k = 5, (ii) gives 0.872 with minimum 0.786 (b3).
2. **The mean hides one batch that never recovers.** b3 never reaches 0.80 for any k or
   method; its best is 0.786 ((ii), k = 5). The gate passes because b2 over-covers
   (0.968-0.987 after correction) and that offsets b3 in the unweighted mean. A single
   source quantile is too wide for b2 (a narrow spread of short lives) and too narrow for
   b3 (long lives, more spread), so shifting the centre fixes bias but not scale.
3. **For small k, recalibration is just bias correction.** (ii) changed the quantile in
   0% of runs at k = 1 (the one in-sample score is exactly 0) and in 0-7% at k = 2,
   so (i) and (ii) are identical there. That follows from the pre-registered caveat.
4. **k = 8 is worse than k = 5 for (ii)** (mean 0.856 vs 0.872; b4 0.821 vs 0.863). At
   k = 8 the quantile changed in 67-98% of runs and widths shrank (b2 0.205 -> 0.184,
   b4 0.222 -> 0.201 log10). This is what in-sample, downward-biased scores would do
   once there are enough of them to move the conformal rank. Before scaling up, (ii)
   should use held-out (cross-fitted) new-batch scores.
5. **Coverage varies a lot from one deployment to the next.** Even when the mean is
   fine, the 10th percentile of per-run coverage at k = 5, (ii), is 0.60 for b3 and 0.70
   for b4. A single real deployment with 5 labelled cells can easily land well below 0.90.
6. **The 100 runs are not 100 independent draws:** 20 draws x 5 model seeds, with the
   same 20 draws for every seed. The 10th-90th percentile spread mixes the two sources.
7. **Under the same S2 shift, GPR is better than split-conformal LightGBM but not
   valid.** On S1 its native intervals are calibrated and narrower (coverage 0.898, width
   0.192 vs 0.896 / 0.228). On S2 it covers 0.707 / 0.349 / 0.750 / 0.733 (b1-b4; pooled
   0.633) and is off-centre in the same direction per batch (signed error -0.069, +0.156,
   -0.062, +0.072). This does not reproduce the reported "GPR stays valid under a one-year
   shift" in this batch-held-out setup. The shifts may differ (batch vs time), and that
   study was not checked here.
8. **The 5 GPR seeds are not independent replicates.** The optimiser reaches the same
   fitted kernel for every seed within a split instance, so the GPR results are effectively
   one run per split instance.
