# Amendment R4 results (pre-registered in docs/amendment_r4.md)

MATR, S2 batch held out, R1 features, in-range cells. (a), (i), (iii) were recomputed and reproduce results/r3/r3_runs.csv run by run (see run log). (vi), (vi-w): 5 seeds x 20 draws = 100 runs per (batch, k), evaluated on E = P_b minus the k labelled cells. (v) uses no labels: 5 runs (seeds) per batch on the full in-range pool P_b, k-independent.

## Pre-registered comparison at k = 5: "(iii) is the best calibrated few-shot method"

| method | mean coverage | worst batch (ordinary) | worst batch, finite intervals only (criterion 1) | mean width | mean Winkler | in [0.85, 0.95] | share infinite intervals |
|---|---|---|---|---|---|---|---|
| (iii) honest recal. | 0.887 | 0.806 (b3) | 0.806 | 0.237 | 0.325 | yes | 0.000 |
| (v) weighted split conformal (k-independent) | 0.959 | 0.913 (b1) | no finite interval in some batch | inf | inf | no | 0.882 |
| (vi) refit | 0.821 | 0.734 (b4) | 0.734 | 0.218 | 0.389 | no | 0.000 |
| (vi-w) refit, weight 5 | 0.828 | 0.720 (b4) | 0.721 | 0.217 | 0.377 | no | 0.000 |

* **Criterion 1** (highest worst-batch coverage among (iii), (v), (vi), (vi-w)): **met**. (iii) 0.806; highest is (iii) honest recal. 0.806.
* **Criterion 2** (lowest mean Winkler among methods with mean coverage in [0.85, 0.95]): **met**. In band: (iii) honest recal.

### **R4 VERDICT: the claim HOLDS**

**Sensitivity of criterion 1 to the pre-registered infinite-interval rule (not part of the verdict).** The rule (finite intervals only, for criterion 1) was added in the amendment to resolve how infinite intervals enter a worst-batch comparison; it is not in the original request. With ordinary coverage (infinite intervals counted as covering), the worst-batch coverages are (iii) honest recal. 0.806, (v) weighted split conformal 0.913, (vi) refit 0.734, (vi-w) refit, weight 5 0.720, so criterion 1 would be NOT met and the claim would NOT hold. (v)'s coverage comes mostly from infinite intervals (88.2% of cells; every cell in b2).

## Verdict under both readings

| reading | criterion 1: worst-batch coverage used | (iii) | (v) | (vi) | (vi-w) | criterion 1 | criterion 2 | verdict |
|---|---|---|---|---|---|---|---|---|
| **(A) as committed in docs/amendment_r4.md (PRE-REGISTERED)** | finite intervals only; a method with no finite interval in some batch cannot exceed (iii) | 0.806 | none in b2 | 0.734 | 0.721 | met | met | **HOLDS** |
| (B) (v) as a competitor on raw coverage (NOT pre-registered) | ordinary coverage, infinite intervals count as covering | 0.806 | 0.913 | 0.734 | 0.720 | NOT met | met | **DOES NOT HOLD** |

Reading (A) is the pre-registered one: the rule was in `docs/amendment_r4.md` at commit db1bd8a (2026-12-10 23:28:03 +06:00), before `src/r4.py` was written (23:28:52) and before the first R4 result file (results/r4/parts/diag_SNL.csv, 23:29:01; first Part 1 file runs_b1.csv, 23:29:45); results were committed in 5024e16 (23:32:52). The rule was written by the analyst when drafting the amendment; it was not part of the request that specified the comparison. Criterion 2 is the same under both readings: (v)'s mean coverage (0.959) is outside [0.85, 0.95] either way.

Secondary (not part of the verdict): with (i) and (iv) added to criterion 2 (R3 values), criterion 2 would be met; in band: (iii) honest recal., (i) bias correction.

## All methods at k = 5 (means over the four held-out batches)

| method | source | mean coverage | worst batch | mean width (log10) | mean Winkler |
|---|---|---|---|---|---|
| (a) no correction | R3 | 0.492 | 0.146 (b2) | 0.221 | 0.830 |
| (i) bias correction | R3 | 0.853 | 0.750 (b3) | 0.221 | 0.341 |
| (ii) in-sample recal. | R3 | 0.872 | 0.786 (b3) | 0.229 | 0.331 |
| (iii) honest recal. | R4 (= R3) | 0.887 | 0.806 (b3) | 0.237 | 0.325 |
| (iv) batch-effect conformal | R3 | 0.982 | 0.958 (b1) | 0.356 | 0.364 |
| (v) weighted split conformal (k-independent) | R4 | 0.959 | 0.913 (b1) | inf | inf |
| (vi) refit | R4 | 0.821 | 0.734 (b4) | 0.218 | 0.389 |
| (vi-w) refit, weight 5 | R4 | 0.828 | 0.720 (b4) | 0.217 | 0.377 |

## New methods by k (mean coverage / worst batch / mean width / mean Winkler)

| method | k | mean cov. | worst batch | b1 | b2 | b3 | b4 | mean width | mean Winkler |
|---|---|---|---|---|---|---|---|---|---|
| (iii) honest recal. | 2 | 0.845 | 0.750 (b3) | 0.826 | 0.983 | 0.750 | 0.821 | 0.232 | 0.371 |
| (iii) honest recal. | 3 | 0.867 | 0.787 (b3) | 0.841 | 0.983 | 0.787 | 0.857 | 0.235 | 0.349 |
| (iii) honest recal. | 5 | 0.887 | 0.806 (b3) | 0.866 | 0.987 | 0.806 | 0.887 | 0.237 | 0.325 |
| (iii) honest recal. | 8 | 0.871 | 0.805 (b3) | 0.854 | 0.977 | 0.805 | 0.846 | 0.214 | 0.310 |
| (vi) refit | 1 | 0.590 | 0.462 (b2) | 0.637 | 0.462 | 0.654 | 0.609 | 0.215 | 0.609 |
| (vi) refit | 2 | 0.693 | 0.652 (b2) | 0.742 | 0.652 | 0.706 | 0.672 | 0.221 | 0.505 |
| (vi) refit | 3 | 0.743 | 0.697 (b4) | 0.754 | 0.796 | 0.724 | 0.697 | 0.219 | 0.454 |
| (vi) refit | 5 | 0.821 | 0.734 (b4) | 0.826 | 0.946 | 0.779 | 0.734 | 0.218 | 0.389 |
| (vi) refit | 8 | 0.857 | 0.766 (b4) | 0.875 | 0.973 | 0.812 | 0.766 | 0.219 | 0.354 |
| (vi-w) refit, weight 5 | 1 | 0.633 | 0.629 (b2) | 0.634 | 0.629 | 0.636 | 0.633 | 0.214 | 0.553 |
| (vi-w) refit, weight 5 | 2 | 0.722 | 0.671 (b4) | 0.697 | 0.839 | 0.683 | 0.671 | 0.216 | 0.463 |
| (vi-w) refit, weight 5 | 3 | 0.771 | 0.684 (b4) | 0.745 | 0.937 | 0.718 | 0.684 | 0.215 | 0.422 |
| (vi-w) refit, weight 5 | 5 | 0.828 | 0.720 (b4) | 0.841 | 0.979 | 0.769 | 0.720 | 0.217 | 0.377 |
| (vi-w) refit, weight 5 | 8 | 0.854 | 0.746 (b4) | 0.893 | 0.974 | 0.801 | 0.746 | 0.217 | 0.352 |
| (v) weighted split conformal | any | 0.959 | 0.913 (b1) | 0.913 | 1.000 | 0.960 | 0.964 | inf | inf |

## (v) diagnostics (per held-out batch; means over 5 seeds)

| batch | classifier AUC (in-sample) | Kish ESS of calibration weights (n_cal) | share of infinite intervals | median finite q_v | q_src (split conformal) | coverage | coverage, finite intervals only | signed error |
|---|---|---|---|---|---|---|---|---|
| b1 | 0.952 | 7.41 (32) | 0.831 | 0.090 | 0.118 | 0.913 | 0.485 | -0.106 |
| b2 | 1.000 | 5.71 (32) | 1.000 | inf | 0.102 | 1.000 | n/a | +0.148 |
| b3 | 0.967 | 6.35 (32) | 0.760 | 0.114 | 0.111 | 0.960 | 0.833 | -0.100 |
| b4 | 0.985 | 5.60 (31) | 0.938 | 0.080 | 0.111 | 0.964 | 0.429 | +0.091 |

## (v) separability of each held-out batch (post-hoc diagnostic, NOT pre-registered; added 2026-12-11)

Same classifier as (v) (standardised features, logistic regression, max_iter 1000; class 1 = all cells of the held-out batch, class 0 = all source cells), scored out of fold: 5-fold stratified CV, scaler fit within folds, shuffle seeds 0-4 (mean, min-max). ESS = Kish effective sample size of the calibration weights, per seed (mean, min-max over 5 seeds). Source: results/r4/r4_v_separability.csv (src/r4_v_separability.py).

| held-out batch | cells (target / source) | share of infinite (v) intervals | CV AUC mean (min-max) | in-sample AUC | ESS mean (min-max) | n_cal |
|---|---|---|---|---|---|---|
| b1 | 41 / 128 | 0.831 | 0.920 (0.900-0.928) | 0.952 | 7.41 (6.35-8.87) | 32 |
| b2 | 43 / 126 | 1.000 | 1.000 (1.000-1.000) | 1.000 | 5.71 (3.03-7.62) | 32 |
| b3 | 40 / 129 | 0.760 | 0.940 (0.935-0.949) | 0.967 | 6.35 (1.96-10.78) | 32 |
| b4 | 45 / 124 | 0.938 | 0.974 (0.973-0.976) | 0.985 | 5.60 (4.29-6.77) | 31 |

## Part 2: method (a) on the confirmation sets (diagnostic only, no gate)

Leave-one-group-out, in-range cells of the held-out group (P_g), 5 seeds; signed error = centre minus truth (log10); 'above' = truth above the interval (life under-predicted), 'below' = truth below it (over-predicted). Fractions of misses are over finite intervals.

| dataset | group | n | mean signed err. | mean abs. err. | half-width | miss rate | misses above | misses below | flag |
|---|---|---|---|---|---|---|---|---|---|
| SNL | 15C | 4 | +0.074 | 0.152 | 0.326 | 0.050 | 1.000 | 0.000 | not evaluable in confirmatory test (4 in-range cells) |
| SNL | 25C | 24 | +0.069 | 0.271 | inf (5/5 seeds; n_cal 6) | n/a | n/a | n/a |  |
| SNL | 35C | 13 | -0.113 | 0.136 | inf (5/5 seeds; n_cal 8) | n/a | n/a | n/a |  |
| Tongji | Tongji1 | 29 | +0.076 | 0.099 | 0.149 | 0.241 | 0.029 | 0.971 |  |
| Tongji | Tongji2 | 35 | -0.019 | 0.059 | 0.136 | 0.086 | 0.800 | 0.200 |  |
| Tongji | Tongji3 | 9 | -0.204 | 0.204 | 0.111 | 0.889 | 1.000 | 0.000 | n < 10 |
| ZN-coin | package1 | 50 | +0.033 | 0.118 | inf (5/5 seeds; n_cal 6) | n/a | n/a | n/a |  |
| ZN-coin | package2 | 12 | +0.101 | 0.210 | 0.419 | 0.167 | 0.400 | 0.600 |  |
| ZN-coin | package3 | 10 | -0.049 | 0.104 | 0.395 | 0.020 | 1.000 | 0.000 |  |
