# Pilot protocol: group-conditional validity of conformal cycle-life intervals (MATR)

Status: pre-registered. Written and committed **before** any model fitting or interval
evaluation. Anything decided after this commit is marked as a deviation in the report.

## Question
Do 90% conformal prediction intervals for battery cycle life stay valid for individual
groups of cells (collection batch, charging-protocol cluster) under deployment shifts?
The pilot only checks whether a failure exists that is worth studying at scale.

## Data
* Source: BatteryLife processed data, MATR subset only (Zenodo record 19688272,
  `MATR.zip`, 169 cell pickles). Downloaded by HTTP range requests one cell at a time
  (`src/extract.py`); pickles loaded with a restricted unpickler (`src/safeload.py`).
* Per cell we keep: max discharge/charge capacity per cycle (all cycles); for
  `cycle_number <= 100`: Qdlin (1000-point discharge Q(V) on a fixed voltage grid),
  internal resistance, temperature min/mean/max, charge time; metadata including the
  structured `charge_protocol`.
* Batch = prefix `b1`..`b4` of the cell id. Collection dates (from the original
  Severson 2019 / Attia 2020 publications, not stored in the processed files):
  b1 2017-05-12, b2 2017-06-30, b3 2018-04-12, b4 2019-01-24.
* Nominal capacity: the `nominal_capacity_in_Ah` field (1.1 Ah for MATR).

## Label
* Cycle life = the first `cycle_number` whose max discharge capacity is `< 0.8 x nominal`
  (0.88 Ah). No smoothing.
* Cells whose capacity never falls below 0.88 Ah: dropped and logged.
* Cells with cycle life `<= 100`: dropped and logged (features use cycles 1-100, so the
  label would be observed inside the feature window).
* Cells lacking cycle 2, 10 or 100: dropped and logged.
* Agreement with BatteryLife's `MATR_labels.json` is reported (not used).
* Target: `y = log10(cycle life)`.

## Features (cycles <= 100 only)
Computed if the inputs exist; the report records which were possible.
1. `log_var_dQ`: log10(var over V of [Qdlin(cycle 100) - Qdlin(cycle 10)])  (Severson).
2. `log_abs_min_dQ`: log10(|min over V of the same difference|).
3. `Q2`, `Q10`, `Q100`: max discharge capacity at cycles 2, 10, 100.
4. `Qmax_minus_Q2`: max discharge capacity over cycles 2-100 minus `Q2`.
5. `slope_91_100`, `intercept_91_100`: linear fit of discharge capacity vs cycle number
   over cycles 91-100.
6. `chg_time_2_6`: mean charge time (s) over cycles 2-6 (time between first and last
   sample with current > 0.05 A before the first discharge sample).
7. `T_max`, `T_mean`, `T_min`: max of per-cycle max, mean of per-cycle mean and min of
   per-cycle min temperature over cycles 2-100.
8. `IR2`, `IR100_minus_IR2`: internal resistance at cycle 2, and the change to cycle 100.
Non-finite values (e.g. log of 0) become NaN and are imputed with the median of the
proper-training set (elastic net only; LightGBM handles NaN natively).
Charging-protocol parameters are **not** model features.

## Models (predict y)
* Elastic net: `StandardScaler` + `ElasticNetCV(l1_ratio=[.1,.5,.7,.9,.95,.99,1],
  cv=KFold(5, shuffle=True, random_state=seed), max_iter=50000)`.
* LightGBM: 300 trees, learning_rate 0.05, num_leaves 15, bagging_fraction 0.8,
  bagging_freq 1, feature_fraction 0.8, min_data_in_leaf 5, seed = model seed,
  verbosity -1. (`min_data_in_leaf` lowered from the default 20 because there are only
  about 60-90 proper-training cells; fixed here before seeing results.)
* Model seeds 0-4. In each split/fold, model seed `s` also seeds the calibration draw.

## Calibration
From each training set, 25% of cells (`round(0.25 n)`) are drawn at random by cell
(numpy `default_rng(1000*split_rep + s)`) as the calibration set. The rest is the
proper-training set. Miscoverage alpha = 0.10.
Conformal quantile: the `ceil((n+1)(1-alpha))`-th smallest calibration score. If that
rank exceeds n, the interval is infinite (counted as covering, width = inf).

## Interval methods (all in log10 space; coverage is the same in cycle space)
* (a) Split conformal: score `|y - yhat|`; interval `yhat +- q`. Run for both models.
* (b) CQR: LightGBM quantile regressors (alpha 0.05 and 0.95, same hyperparameters,
  `objective="quantile"`), score `max(lo - y, y - hi)`, interval `[lo - q, hi + q]`.
  Lower/upper crossings are not reordered. Model label `lgbm_quantile`.
* (c) Mondrian by batch: absolute-residual scores from the point model, quantile
  computed separately within each batch of the calibration set. Applied to a test cell
  only if its batch occurs in the calibration set; otherwise the cell is marked
  "batch unseen" and method (c) is reported as not applicable for it. (In S2 the
  held-out batch is never in calibration, so (c) is N/A for S2.) Run for both models.

## Splits
* S1 random: 70/30 split by cell, repeats r = 0..9 (`default_rng(r)` permutation;
  test size `round(0.3 N)`).
* S2 batch-held-out: hold out each of b1..b4 in turn.
* S3 protocol-cluster-held-out: each cell's charge protocol is converted to a 4-vector
  of SOC-weighted mean C-rate over the SOC windows 0-20, 20-40, 40-60, 60-80%. The
  stages of `charge_protocol` are taken in order: stage i spans from its `start_soc` to
  the next stage's `start_soc`; the last listed stage spans to 80% SOC. (`start_soc` is in
  percent for b1-b3 and a fraction for b4; if all of a protocol's `start_soc` values are
  `<= 1` they are multiplied by 100. Checked on protocol metadata only: b1-b3 have 2
  stages, b4 has 4 stages starting at 0/20/40/60%. 77 distinct stage lists exist; the
  MATR README says 81 protocols.) Unique protocol vectors (one point per distinct protocol, not per
  cell) are clustered with `KMeans(n_clusters=5, random_state=0, n_init=10)` on the
  unscaled C-rates (all features share the same unit). Each cluster is held out in turn.
  If the stage list of any protocol cannot be mapped this way, that is logged and the
  protocol is mapped using its stage rates only (stages split SOC 0-80% equally).

## Metrics (per split, model, method)
Unit of analysis: test cell. For each split instance (repeat or held-out group) and seed:
* pooled coverage = fraction of test cells with `y` in the interval;
* group coverage = coverage restricted to a group (S2/S3: the held-out group; S1: each
  batch and each protocol cluster inside the random test set);
* mean width in log10 units and median width in cycles (finite widths; number of
  infinite intervals reported);
* per-cell coverage = fraction of the 5 seeds (S2/S3) or of all (repeat, seed) runs in
  which the cell was a test cell (S1) where it was covered. Per group we report the mean
  per-cell coverage and the number of cells with per-cell coverage `< 0.5`.
Aggregates:
* S1 mean pooled coverage = mean over 10 repeats x 5 seeds.
* Group coverage for S2/S3 = mean over 5 seeds of the held-out group's coverage.
* Worst-group coverage = minimum over held-out groups of that seed-averaged coverage.
  Group sizes (number of test cells) are always reported next to group coverages.
Secondary diagnostic (not gate): one-sided exact binomial p-value of seeing at most the
observed number of covered cells (seed-averaged, rounded) out of n if true coverage were
0.90.

## Gate (fixed; not changed after results)
PASS if BOTH hold for method (a) with LightGBM:
1. S1 mean pooled coverage within [0.87, 0.93].
2. In S2 or S3, worst-group coverage < 0.80.
Otherwise FAIL. Methods (b) and (c) and the elastic net are reported as secondary.

## Outputs
`results/pilot_runs.csv` (one row per split instance x model x method x seed x group),
`results/per_cell.csv`, `results/pilot_report.md`, `figures/coverage_by_group.png`,
`results/data_summary.md`, `results/dropped_cells.csv`.

## Deviations (logged before any model fitting or coverage was computed)

### Deviation 1 — end-of-life tolerance (2026-12-10)
*Found:* running the label step with the strict rule (`capacity < 0.88 Ah`) dropped all
81 cells of b1 and b3. Their recordings end exactly at the threshold: the last (and
lowest) max discharge capacity is 0.8800–0.8834 Ah for every one of them (cycle 2–10
capacity 1.05–1.10 Ah), i.e. testing stopped at end of life. BatteryLife's labels for
these cells are within a few cycles of the last recorded cycle.
*Change (approved by the PI):* cycle life = first `cycle_number` with max discharge
capacity `<= 0.8 x nominal + 0.005 Ah` (0.885 Ah). Everything else unchanged.
*Status at the time of the change:* no model had been fit and no interval or coverage
had been computed; only labels, features and the data summary had been generated.
*Side effect (measured before evaluation):* the tolerance also moves labels of b2/b4
cells, which already crossed 0.88 Ah, to the first cycle at or below 0.885 Ah. Versus
BatteryLife labels: median shift -3 to -4 cycles in every batch (median -0.46%), largest
-53 cycles (-2.9%, one b1 cell); at most 0.013 in log10 units. Agreement 2/169 identical.
