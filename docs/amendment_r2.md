# Amendment R2: recalibration with a few labelled cells from the new batch (pre-registered)

Status: written and committed **before** any R2 code was run. The pilot gate (PASS) and
R1 gate (PASS) stand as recorded. This round is motivated by the pilot and R1 results:
under batch shift the split-conformal intervals keep their width but are off-centre
(R1 in-range signed error per held-out batch -0.106, +0.148, -0.100, +0.091 log10).

## Question
How many labelled cells from a new batch are needed to restore valid 90% intervals?

## Base (unchanged from R1)
* S2 batch-held-out, R1 feature set (12 features, no internal resistance), 169 cells,
  labels per Deviation 1.
* LightGBM point model and split conformal (a), exactly as in R1: model seeds s = 0-4,
  same calibration draws (`default_rng(1000*inst + s)`), same hyperparameters. The R2
  script refits these deterministically and first checks that its base intervals match
  `results/r1/per_cell_runs.csv` exactly; if they do not, it stops.
* Pool P_b for held-out batch b = its **in-range** cells (true cycle life within
  [min, max] of the cycle lives of all cells not in b; R1 definition): b1 39, b2 37,
  b3 40, b4 45 cells.

## Procedure
For each held-out batch b, k in {1, 2, 3, 5, 8}, draw d = 0..19:
`K = default_rng(100000 + 1000*batch_index + 10*k + d).choice(P_b, k, replace=False)`
(batch_index 0-3 for b1-b4; the same K is used for all 5 model seeds).
Evaluation set E = P_b \ K (the k labelled cells are never evaluated).
With yhat = base LightGBM prediction, q_src = base conformal quantile of the source
calibration scores |y - yhat| (n_cal = 31-32):
* (0) **none** (reference): interval yhat +- q_src on E.
* (i) **bias correction**: delta = mean over K of (y - yhat); interval
  (yhat + delta) +- q_src.
* (ii) **recalibration**: delta as in (i); scores = source calibration scores together with
  the k in-sample scores |y_j - (yhat_j + delta)|, j in K; q_new = the
  `ceil((n+1)(1-alpha))`-th smallest of these n = n_cal + k scores (infinite if the rank
  exceeds n); interval (yhat + delta) +- q_new.
alpha = 0.10. All in log10(cycle life).

**Known caveat, kept as specified:** the k new-batch scores are in-sample
(the same cells set delta), so they are biased low. For k = 1 the score is exactly 0, and for
k = 2 both scores are equal. With n_cal around 31, the k scores can move q_new only a little.

## Metrics on E (per batch, k, method; aggregated over 5 seeds x 20 draws)
* coverage (fraction of E covered; mean over the 100 seed x draw runs);
* mean width (log10);
* mean Winkler (interval) score at alpha = 0.10:
  `W = (hi - lo) + (2/alpha)*(lo - y)*[y < lo] + (2/alpha)*(y - hi)*[y > hi]` (log10);
* spread: 10th-90th percentile of per-run coverage.
Across batches: mean in-range coverage = unweighted mean of the four batch coverages.

## Gate (fixed now)
PASS if, for method (ii), **some k <= 5** (k in {1, 2, 3, 5}) gives mean in-range
coverage **>= 0.85** across the four held-out batches **and** no batch below **0.75**
at that same k. Otherwise FAIL. k = 8 is reported but cannot satisfy the gate.

## Secondary (not gate): Gaussian-process regression
* `GaussianProcessRegressor(kernel = ConstantKernel(1.0) * RBF(length_scale=1.0) +
  WhiteKernel(noise_level=0.1), normalize_y=True, n_restarts_optimizer=5,
  random_state=s)` on the same 12 R1 features, standardised (`StandardScaler` fit on
  the training cells), target log10(cycle life). Isotropic RBF. No missing values exist
  (all 169 cells have all 12 features).
* Trained on **all** training cells of each split (no calibration split; GPR intervals
  are not conformalised). Native 90% interval: mean +- 1.645 x predictive sd (the sd
  includes the fitted white-noise term).
* S1 (10 repeats x seeds 0-4) and S2 (4 batches x seeds 0-4); for S2 coverage is
  reported on all held-out cells and on the in-range subset. Coverage, mean width,
  Winkler score, signed error.
* Motivation: the PI notes a published study reporting that GPR intervals stayed valid
  under a one-year shift on this data. This pilot has not verified that claim.

## Outputs
`results/r2/` (r2_runs.csv: one row per batch x k x draw x seed x method;
r2_summary.csv; gpr_runs.csv; r2_report.md) and `figures/r2/coverage_vs_k.png`.
