# Frozen confirmatory protocol

Status: written and committed **before** any cell file of the confirmatory datasets was
downloaded. No cycle-life value, capacity curve or label of these datasets has been seen.
MATR is the development dataset; nothing here is tuned on the confirmatory data. Any
change after data loading is a logged deviation, with the frozen version also reported
where it can be computed.

## Datasets and groups (from `docs/inventory_confirmatory.md`, metadata only)
| dataset | grouping | groups (cells in zip) |
|---|---|---|
| SNL | temperature | 15C 9, 25C 34, 35C 18 |
| Tongji | cell series (chemistry) | Tongji1 66, Tongji2 55, Tongji3 9 |
| ZN-coin | package (coin format) | package1 98, package2 31, package3 11 |
Membership: `data/conf/groups.csv`.

## Data handling
* Each cell is streamed from the Zenodo zip (record 19688272), one at a time, by HTTP range
  request, and loaded with the restricted unpickler (`src/safeload.py`; plain builtins and
  numpy arrays only). If a file needs any other global, it is not loaded; the cell is
  dropped and logged.
* Per cell, the same summary as MATR is kept: max discharge/charge capacity per cycle
  (all cycles); for `cycle_number <= 100`, Qdlin if present, temperature min/mean/max, and
  charge time.
* **Charge time** (generalised from MATR because ZN-coin is discharge-first): time from
  the first to the last sample in the cycle with current `> 0.045 x nominal` A (equal to
  MATR's 0.05 A at 1.1 Ah). No ordering assumption. NaN if there is no such sample.
* Nominal capacity: the cell's `nominal_capacity_in_Ah` field. If it is missing or `<= 0`,
  the cell is dropped and logged.

## Label (same rule as MATR after Deviation 1, scaled to nominal)
* Cycle life = first `cycle_number` with max discharge capacity
  `<= 0.8 x nominal x (0.885 / 0.880)` (MATR's +0.005 Ah tolerance at 1.1 Ah, expressed
  relative to nominal: 80.45% of nominal). No smoothing.
* Drop and log: cells that never reach it; cycle life `<= 100`; cells missing cycle 2, 10
  or 100.
* Target `y = log10(cycle life)`.
* Diagnostics only (labels are not changed): (1) agreement with BatteryLife's
  `<dataset>_labels.json`; (2) the number of cells whose crossing is isolated, i.e. the
  median capacity of the next 5 recorded cycles is above the threshold.

## Features (R1 set, 12 features, cycles <= 100 only)
`log_var_dQ, log_abs_min_dQ` (ΔQ100-10(V) from Qdlin) **only if** Qdlin is present and
finite at cycles 10 and 100 for >= 90% of a dataset's kept cells; otherwise both are
dropped for that dataset (capacity-fade features only). Always:
`Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6,
T_max, T_mean, T_min`. A feature that is NaN for every kept cell of a dataset is dropped
for that dataset. Other NaNs stay NaN (LightGBM handles them). No internal resistance.
Capacity features are in Ah, as in MATR (not normalised).

## Model and calibration (as MATR R1-R3)
LightGBM: 300 trees, learning_rate 0.05, num_leaves 15, bagging_fraction 0.8,
bagging_freq 1, feature_fraction 0.8, min_data_in_leaf 5, verbosity -1,
`random_state = s`, s = 0-4. For held-out group index g (0-based, groups sorted by name):
calibration = `round(0.25 n_train)` training cells drawn with
`default_rng(1000*(100+g) + s)`; the rest is proper training. q_src = conformal 90%
quantile (`ceil((n+1)(0.9))`-th smallest; infinite if the rank exceeds n) of |y - yhat| on
calibration.

## Split
Leave-one-group-out. Every group with **>= 8 kept cells** after drops is held out in
turn. Smaller groups are never held out but stay in training. If fewer than 2 groups can
be held out, the dataset is **not evaluable** and counts as not passing.
**In-range** pool P_g: held-out cells whose cycle life lies within [min, max] of all
training cells of that fold. Evaluation uses in-range cells only; n is reported for the
pool and for every evaluation set.

## Few-shot draws
k in {2, 3, 5, 8}; d = 0..19:
`K = default_rng(100000 + 1000*g + 10*k + d).choice(P_g, k, replace=False)`, and the
same K is used for all 5 seeds. E = P_g \ K. (g, k) is evaluated only if
`|P_g| >= k + 3`; otherwise it is n/a.

## Methods (definitions exactly as in `docs/amendment_r2.md` / `docs/amendment_r3.md`)
* (a) no correction: yhat +- q_src on E.
* (i) bias correction: delta = mean over K of (y - yhat); (yhat + delta) +- q_src.
* **(iii) honest recalibration [PRIMARY]:** delta as in (i); each j in K is scored
  `|y_j - (yhat_j + delta_(-j))|`, with delta_(-j) estimated from the other k-1 cells;
  q_iii = conformal quantile of the source calibration scores together with these k scores;
  (yhat + delta) +- q_iii.
* (iv) batch-effect conformal [secondary]: leave-one-source-group-out LightGBM residuals,
  centred within each source group (groups with >= 2 training cells), q_w = conformal
  quantile of |e|, sigma_w = sqrt(sum e^2 / (N - #groups)); point model on all
  training cells; (yhat + b_hat) +- (q_w + 1.645 sigma_w / sqrt(k)).
alpha = 0.10, all in log10 units. Infinite intervals count as covering, and their number is
reported.

## Metrics
Per dataset x held-out group x k x method: coverage, mean width, mean Winkler score
(alpha = 0.10), 10th-90th percentile of per-run coverage; means over 5 seeds x 20 draws
= 100 runs; n pool, n eval, and number of infinite intervals.

## Gate per dataset (method (iii), k = 5; ALL of)
1. mean in-range coverage across the evaluable held-out groups (unweighted mean of group
   coverages) is within **[0.85, 0.95]**;
2. **every** evaluable held-out group has coverage **>= 0.80**;
3. mean width of (iii) **<= 1.3 x** mean width of (a), each the unweighted mean over the
   evaluable groups of the group's mean width at k = 5, using only runs where both (a)
   and (iii) intervals are finite. If no such runs exist, criterion 3 fails.
A dataset with fewer than 2 groups evaluable at k = 5 fails the gate.

"(a) fails" in a dataset: some evaluable held-out group has (a) coverage < 0.80 on the
k = 5 evaluation sets.

## Overall verdict
**PASS** if the gate holds in **at least 2** of the 3 qualifying datasets **and** (a) fails
in each of those same datasets. Otherwise **FAIL**.

## Caveats stated in advance
* Several groups are small (SNL 15C 9 cells, Tongji3 9, ZN-coin package3 11 before drops;
  k = 5 leaves at most 4-6 cells to evaluate). Coverage on such groups is very noisy: one
  cell moves it by 0.17-0.25. Counts are reported everywhere.
* The groupings are temperature (SNL), chemistry (Tongji) and coin format (ZN-coin). These
  are different kinds of shift from MATR's batch shift.
* ZN-coin is a Zn-ion chemistry whose nominal capacity is the cycle-10 capacity (README),
  so its 80% label means something different from the Li-ion datasets.

## Outputs
`results/conf/<dataset>/` (cells.csv, dropped_cells.csv, data_summary.md, runs.csv,
summary.csv), `results/conf/confirmatory_report.md`, `figures/conf/coverage_vs_k.png`.
