# Amendment R4: missing baselines on MATR, and a miss-direction diagnostic on the confirmation sets

Status: written and committed on 2026-12-10, **before** any R4 code was written or run. The
pilot, R1, R2, R3 and confirmatory protocols, results and verdicts stand exactly as recorded;
R4 changes none of them. R4 cannot turn the confirmatory FAIL into a pass, and it does not
revive the void R3 gate.

## Motivation (stated plainly)
The paper calls honest recalibration (iii) "the best calibrated" few-shot method on MATR. It
was compared only with (i), (ii) and (iv). Two standard alternatives were never run:
weighted split conformal for covariate shift (Tibshirani et al., 2019) and simply retraining
the point model with the k labelled cells. R4 adds them as baselines.

**Caveats, recorded before running:**
1. After the R3 addendum, MATR is the development dataset, with "no further method changes"
   made on it. R4 does not change any method used in the paper or in the confirmatory
   protocol. It only adds comparison baselines, so its result is development-set evidence,
   not confirmation.
2. The comparison below was designed **knowing** the R3 results for (iii) at k = 5 (mean
   coverage 0.887, worst batch 0.806 (b3), mean width 0.237, mean Winkler 0.325). It was
   **not** designed knowing anything about (v), (vi) or (vi-w), none of which has been run.
3. Part 2 is a diagnostic with no gate. It re-runs only the confirmatory point models,
   because per-cell predictions were not saved in `results/conf/*/runs.csv` (those hold
   per-draw aggregates only).

## Part 1: setup (unchanged from R3)
S2 batch held out; `results/cells.csv` (169 cells, labels per Deviation 1); R1 feature set
(12 features, no internal resistance; no missing values); in-range pools P_b (b1 39, b2 37,
b3 40, b4 45 cells); alpha = 0.10; everything in log10(cycle life).
* Model seeds s = 0-4. LightGBM hyperparameters as in the pilot (`random_state = s`).
* Calibration split per (b, s) as in R1-R3:
  `default_rng(1000*(100 + batch_index) + s)` chooses round(0.25 * n_source) calibration
  cells from the source cells; the rest form the proper training set.
* k in {1, 2, 3, 5, 8}; the same 20 draws per (b, k) as R2/R3:
  `default_rng(100000 + 1000*batch_index + 10*k + d).choice(P_b, k, replace=False)`.
  Evaluation is on E = P_b \ K.

Results are therefore paired run by run with (a), (i) and (iii). The script recomputes (a)
("none"), (i) and (iii) and **stops** unless they reproduce `results/r3/r3_runs.csv`
(coverage, width and q all within 1e-9).

## Part 1: new methods

**(v) Weighted split conformal (Tibshirani et al., 2019).** k-independent; it uses no labels
from the held-out batch.
1. *Classifier, one per held-out batch b* (it does not depend on the seed): class 0 = all
   source cells (the other three batches, proper training + calibration together); class 1 =
   **all** cells of batch b, out-of-range cells included. Inputs are the 12 R1 features only,
   with no labels. `StandardScaler` is fit on the union of the two classes, then
   `LogisticRegression` with default settings (C = 1.0, L2, lbfgs). The only change is
   `max_iter = 1000`, so it converges.
2. *Weights:* w(x) = p(x) / (1 - p(x)), computed as exp(decision_function(x)), i.e. the
   exact odds, and handled in log space so that very large odds do not overflow. The
   class-size ratio is a constant factor that cancels in step 3.
3. *Per seed s:* the base LightGBM and calibration cells are those of R3 (the (a) model).
   Scores are V_i = |y_i - yhat_i| on the calibration cells. For each test cell x in P_b:
   p_i(x) = w(X_i) / (sum_j w(X_j) + w(x)) for calibration cells i, and
   p_test(x) = w(x) / (sum_j w(X_j) + w(x)).
   q_w(x) = the smallest V_(j) whose cumulative weight (scores sorted ascending, summing
   p_i over V_i <= V_(j)) reaches >= 0.90. The test point's mass sits at +infinity, so
   q_w(x) = +infinity if the calibration mass alone never reaches 0.90.
   Interval: yhat(x) +- q_w(x).
4. *Evaluation:* on the **full** in-range pool P_b, because (v) uses no labelled cells.
   That gives 5 runs (seeds) per batch, reported once per batch, k-independent. In the
   k = 5 comparison, (v) enters with this single value per batch. Its evaluation set is
   therefore P_b, not E (the two differ by the 5 labelled cells).
5. *Also reported (diagnostic):* the classifier's in-sample AUC per batch; the Kish
   effective sample size of the calibration weights, per (b, s); and the share of test cells
   with an infinite interval.

**(vi) Refit.** For each (b, s, k, d): LightGBM (seed s, R3 hyperparameters) is fit on the
proper training cells plus the k labelled cells K, all with sample weight 1. Split conformal
then uses the **same calibration cells** as (a), with scores recomputed by the refit model
(those cells are not in its training set, so the scores are valid split-conformal scores):
q = `conf_q(|y_cal - yhat_refit(cal)|)`. Interval on E: yhat_refit +- q. No bias shift.

**(vi-w) Weighted refit.** The same as (vi), but the k labelled cells get sample weight 5
(proper training cells keep weight 1).

(vi) and (vi-w) are run for every k in {1, 2, 3, 5, 8}.

## Metrics (as in R3)
On the evaluation cells: coverage, mean width (log10) and mean Winkler score
(alpha = 0.10), per run. Per (method, b, k), the mean over runs (100 runs; 5 for (v)), with
10th-90th percentiles of coverage. Mean coverage = the unweighted mean of the four batch
means; worst-batch coverage = the minimum of the four batch means; mean width and mean
Winkler = unweighted means of the four batch means.

**Infinite intervals (fixed now).** As everywhere in this study, an infinite interval
counts as covering in the reported coverage, and its width and Winkler score are infinite
(so the run, batch and overall means of width and Winkler become infinite). The share of
infinite intervals is reported next to every (v) result. Only (v) can produce per-cell
infinite intervals; (a), (i), (iii), (vi) and (vi-w) use n_cal = 31-32 >= 9 source scores.

## Pre-registered comparison (fixed now; reported exactly as computed)
At **k = 5**, the claim **"(iii) is the best calibrated few-shot method"** HOLDS if and only
if both of the following are true:

1. **Worst-batch coverage.** Among (iii), (v), (vi) and (vi-w), (iii) has the highest
   worst-batch coverage. Comparisons use unrounded values; (iii) satisfies this if no other
   method's value is strictly greater.
   *Infinite-interval rule, for criterion 1 only:* an infinite interval cannot miss, so
   counting it as covering would let an uninformative method win. For criterion 1, a
   method's coverage in a batch is therefore computed over **finite** intervals only
   (cell-level, pooled over that batch's runs). If a method has no finite interval in some
   batch, it cannot exceed (iii) on criterion 1. For methods without infinite intervals this
   equals the ordinary coverage.
2. **Winkler among calibrated methods.** Among (iii), (v), (vi) and (vi-w), restricted to
   those whose mean coverage (the ordinary definition above) lies in **[0.85, 0.95]**,
   (iii) has the lowest mean Winkler score. If (iii) itself is outside [0.85, 0.95], the
   criterion is not met. A method with infinite mean Winkler cannot beat a finite one.

Otherwise the claim DOES NOT HOLD. The verdict is reported as computed, whatever it is,
together with which criterion failed. As **secondary information only** (not part of the
verdict), the report also shows how criterion 2 would come out if (i) and (iv) were added to
the comparison set.

## Part 2: diagnosis on the confirmation sets (diagnostic only, no gate)
For SNL, Tongji and ZN-coin, the existing confirmatory setup is re-run **for the method (a)
point model only**, exactly as in `src/conf_eval.py`:
* leave-one-group-out over groups with >= 8 kept cells;
* calibration cells from `default_rng(1000*(100 + group_index) + s)`;
* LightGBM (seed s) on the proper training cells;
* seeds 0-4;
* q_src = `conf_q` of the source calibration scores.

Nothing else is changed. **Reproduction check:** for every stored `a_none` row of
`results/conf/<dataset>/runs.csv`, the recomputed q_src and the signed error over that
draw's E must match within 1e-9, or the script stops.

Per group, over all in-range cells of the group (the pool P_g; (a) uses no labelled cells)
and all 5 seeds (cell x seed pairs), report:
* n (cells in P_g);
* mean signed error (centre minus truth, log10);
* mean |error|;
* the interval half-width q_src (mean over seeds, if finite in all seeds; otherwise the
  number of seeds in which it is infinite);
* miss rate;
* the fraction of misses **above** the interval (truth > upper end, i.e. life
  under-predicted) vs **below** it (truth < lower end, i.e. life over-predicted).

Where the interval is infinite, there are no misses, and the miss fractions are reported as
n/a. Groups with fewer than 10 in-range cells are flagged. SNL 15C (4 in-range cells) is
reported but flagged as not evaluable in the confirmatory test.

## Memory and resumption (8 GB laptop)
Part 1 saves one file per held-out batch (`results/r4/parts/runs_<b>.csv`) and Part 2 one
file per dataset (`results/r4/parts/diag_<dataset>.csv`). A finished part is skipped on
restart. Each part is computed independently of the others, so a resumed run gives the same
numbers.

## Outputs
`results/r4/`: `r4_runs.csv`, `r4_summary.csv`, `r4_report.md`, `diag_confirmatory.csv`
(and `parts/`, `r4_v_diag.csv` for the (v) classifier diagnostics). A dated R4 section is
appended to `docs/results_summary.md`.
