# Amendment R3: batch-effect conformal and honest recalibration (pre-registered)

Status: written and committed **before** any R3 code was run. The pilot, R1 and R2 gates
stand as recorded (all PASS).

## Motivation (stated plainly)
This round was **motivated by the R2 results**, whose PASS is not trusted:
1. the margin was 0.004 (method (ii), k = 3: mean in-range coverage 0.854 vs 0.85);
2. b3 never reached 0.80 for any k or method (best 0.786);
3. R2's recalibration (ii) scored the new-batch residuals on the same k cells used to
   estimate the bias (in-sample, so the scores are too small): it changed the quantile in 0%
   of runs at k = 1, and coverage fell from k = 5 to k = 8.

## Setup (unchanged from R2)
S2 batch-held-out; R1 feature set (12 features, no internal resistance); 169 cells,
labels per Deviation 1; in-range pools P_b (b1 39, b2 37, b3 40, b4 45 cells);
k in {1, 2, 3, 5, 8}; the same 20 draws per (b, k)
(`default_rng(100000 + 1000*batch_index + 10*k + d).choice(P_b, k, replace=False)`)
and the same model seeds s = 0-4; evaluation only on E = P_b \ K. alpha = 0.10; all in
log10(cycle life). LightGBM hyperparameters as in the pilot (`random_state = s`).

## Methods
(0), (i), (ii) are re-run exactly as in R2. The script checks that (i) and (ii) reproduce
`results/r2/r2_runs.csv` and stops if they do not. Base for (0)-(iii): R2's LightGBM
trained on the proper-training cells, with source calibration scores
|y - yhat| (n_cal = 31-32) and q_src.

**(iii) honest recalibration** (k >= 2; reported as n/a for k = 1).
delta = mean over K of (y - yhat), as in (ii), and the prediction is yhat + delta.
For each j in K: delta_(-j) = mean over K \ {j} of (y - yhat), and the honest score is
s_j = |y_j - (yhat_j + delta_(-j))|.
q_iii = conformal quantile (`ceil((n+1)(1-alpha))`-th smallest; infinite if the rank
exceeds n) of the n_cal source scores together with the k honest scores.
Interval: (yhat + delta) +- q_iii.

**(iv) batch-effect conformal.** For held-out batch b, let S = the three source batches
(all their cells, proper training + calibration together).
1. *Out-of-fold residuals:* **leave-one-source-batch-out.** For each source batch
   c in S, fit LightGBM (seed s) on the cells of the other two source batches, predict c,
   and set r = y - yhat_oof. (Chosen because it mimics deployment, where the model has
   not seen the batch; a random K-fold would let the model learn each batch's offset
   and understate the noise.) For each c, e = r - mean_c(r).
2. q_w = conformal 90% quantile of |e| over all source cells (n = 124-132), same rank
   rule.
3. sigma_w = pooled within-batch SD: sqrt(sum over c, i of e^2 / (N - 3)), N = number of
   source cells.
4. *Prediction model:* LightGBM (seed s) fit on **all** source cells. For the k labelled
   cells, b_hat = mean over K of (y - yhat). Interval:
   (yhat + b_hat) +- (q_w + 1.645 * sigma_w / sqrt(k)).

**Known differences and caveats (fixed now, not tuned later):**
* (iv)'s prediction model is trained on all source cells, (i)-(iii)'s on 75% of them. So
  (iv) vs (i) mixes the interval rule with a slightly different point model. The
  no-correction coverage of the (iv) model is also reported, as "(0-iv)", to show this.
* The OOF models in (iv) are trained on two source batches, the prediction model on three.
  That likely makes the within-batch residuals somewhat larger (conservative).
* The bias-uncertainty term is added linearly to q_w, not in quadrature, as specified.
* (iv) assumes the new batch has the same within-batch noise as the source batches.
  R2 suggested b2 is narrower and b3 wider, so this may not hold.

## Metrics (as in R2)
On E: coverage, mean width (log10), mean Winkler score (alpha = 0.10); mean over
5 seeds x 20 draws = 100 runs per (method, b, k), with 10th-90th percentiles. Mean
in-range coverage = unweighted mean of the four batch coverages. For (iv) also report
q_w, sigma_w and the half-width.

## Gate (fixed now)
PASS if, for method **(iv)**, **some k <= 5** (k in {1, 2, 3, 5}) gives mean in-range
coverage **>= 0.85** across the four held-out batches **and every batch >= 0.80** at
that same k. Otherwise FAIL. k = 8 is reported but cannot satisfy the gate.

## Outputs
`results/r3/` (r3_runs.csv, r3_summary.csv, r3_report.md, r3_notes.md) and
`figures/r3/` (coverage_vs_k.png).

## Addendum (2026-12-10, after the R3 run): the R3 PASS does not count
Recorded at the PI's direction. The R3 gate set only **lower** bounds on coverage
(mean >= 0.85, every batch >= 0.80) and no bound on width or over-coverage. Method (iv)
passed by over-covering: mean in-range coverage 0.977-0.996 (b2 1.000 at every k), with
mean width 0.502 log10 at k = 1 and 0.356 at k = 5, against 0.221 for (i) (about 1.5-2.3x
wider). This was a flaw in the gate design, not evidence that (iv) is calibrated. The R3
results stay recorded as run, but the R3 gate verdict is **void**.

From this point MATR is the **development** dataset; no further method changes are made
on it. Confirmation moves to new BatteryLife datasets under a frozen protocol
(`docs/protocol_confirmatory.md`), whose gate bounds coverage from above and below and
caps width.
