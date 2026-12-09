# Amendment R1: robustness round (pre-registered before running)

Status: written and committed **before** any R1 code was run. The pilot gate (PASS,
`results/pilot_report.md`) stands as recorded and is not re-evaluated by this round.

## Motivation (stated plainly)
This round was **motivated by the pilot results**, i.e. it is post hoc with respect to the
pilot. Two pilot findings could each explain part of the batch-shift failure:
1. **b2 out-of-range lifetimes.** When b2 is held out, its shortest lives (min 144
   cycles) lie below every training cell (training min 440 cycles), so part of the
   failure may be extrapolation in the label, not batch shift as such.
2. **b4 internal resistance stored as 0.** All 45 b4 cells have internal resistance 0 in
   cycles 1-100 (missing data stored as 0), so the two IR features act as a b4 flag.

## Changes (both applied together for the primary result)
* **R1.** Drop `IR2` and `IR100_minus_IR2` for **all** cells. The remaining 12 features
  are unchanged: `log_var_dQ, log_abs_min_dQ, Q2, Q10, Q100, Qmax_minus_Q2,
  slope_91_100, intercept_91_100, chg_time_2_6, T_max, T_mean, T_min`.
* **R2.** For S2 (batch held out), also report coverage on the **in-range** subset:
  held-out cells whose true cycle life lies in `[min, max]` of the cycle lives of the
  training cells of that fold (all cells not in the held-out batch, i.e. proper
  training + calibration; this set does not depend on the seed). The complement is the
  **out-of-range** subset. n is reported for each subset.

Everything else is unchanged from `docs/protocol.md` including Deviation 1: same cells
(169) and labels, models and hyperparameters, seeds 0-4, calibration draws, splits
S1/S2/S3, clusters, and methods (a), (b), (c). S1 and S3 are rerun with the R1 feature
set; R2 applies only to S2.

## Gate for this round (fixed now)
Evaluated for **method (a) split conformal with LightGBM** (the same method as the pilot
gate). PASS if BOTH hold:
1. S1 mean pooled coverage (10 repeats x 5 seeds) within [0.87, 0.93] under R1.
2. Under R1 + R2, at least one held-out batch has **in-range coverage < 0.80** with
   **in-range n >= 15**. In-range coverage = covered in-range cell-runs / in-range
   cell-runs over the 5 seeds (equal to the mean over seeds, as the in-range set is fixed
   per fold).
Otherwise FAIL.
* PASS = the batch-shift failure is not just label extrapolation or the b4 data bug.
* FAIL = it mostly was.

## Secondary (not gate)
* Per held-out batch: in-range vs out-of-range coverage and n, for (a) LightGBM,
  (a) elastic net and (b) CQR. (c) is not applicable in S2, as in the pilot.
* Per held-out batch: mean signed error in log10 units, (interval midpoint - true y),
  where > 0 means life is over-predicted, overall and for the in-range subset. Also the
  share of misses where the true value is above vs below the interval.
* S1 and S3 coverage and width under R1 next to the pilot values.

## Outputs
`results/r1/` (pilot_runs.csv, per_cell_runs.csv, per_cell.csv, gate_and_tables.md,
r1_inrange.csv, r1_report.md) and `figures/r1/` (coverage_by_group.png,
inrange_coverage.png).
