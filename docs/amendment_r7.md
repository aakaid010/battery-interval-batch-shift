# Amendment R7: does (iii) beat (i) because batches differ in spread? (pre-registered)

Status: written and committed on 2026-12-24, **before** any R7 code was written or run.

## Designed after R6, and why

R7 was designed **after** seeing the R6 results. R6 and every earlier verdict (pilot,
R1–R5, C1 FAIL, C2 not run, R6 FAIL) stand exactly as recorded. Nothing in R7 can change
them.

What R6 showed, and what motivates R7:
* **Offsets alone.** In R6's pure-offset model, the bias correction delta removes the
  held-out offset exactly. So (iii) and (i) differ only through the quantile:
  * with source offsets set to 0, (iii) − (i) in mean coverage is +0.021 / +0.027 at k = 5,
    −0.002 at k = 8 and +0.012 / +0.014 at k = 15 (Normal / t3);
  * these gaps come from conformal-rank discreteness: the pooled rank ⌈(n+1)(0.9)⌉ picks a
    higher or lower empirical quantile level as n_cal + k changes.
* **On real MATR data the gain is larger.** At k = 5, (iii) − (i) in mean coverage was
  +0.023 (b1), 0.000 (b2), +0.057 (b3) and +0.055 (b4) in R3. In the 10th percentile it
  was up to +0.17 (b3).
* **Hypothesis.** Batches differ in spread as well as in offset (scale shift). (iii)'s
  new-batch scores carry the new batch's own spread into the quantile; (i) keeps the source
  quantile.

R7 asks whether that explains the gain. Part A is a descriptive diagnostic on the real
data. Part B is a simulation that adds batch-specific spread to the R6 model.

Code: `src/r7.py`, which imports the R6 machinery from `src/r6.py`. Outputs:
`results/r7/` (`r7_report.md`, `r7_partA.csv`, `r7_partA_summary.csv`, `r7_summary.csv`,
`r7_gate.csv`, `fig_r7_p10_gain_vs_s.pdf/.png`, `run_log.txt`) and a dated R7 section
appended to `docs/results_summary.md`. Nothing is downloaded.

## Part A: real-data spread diagnostic (descriptive, no gate)

**MATR (R1 setup, unchanged).** S2 batch held out, R1 features, LightGBM, seeds 0–4,
calibration split `default_rng(1000*(100 + batch_index) + s)`, in-range pool P_b (b1 39,
b2 37, b3 40, b4 45). The script re-fits the 20 models and **stops** unless the (a)
intervals match `results/r1/per_cell_runs.csv` within 1e-9, as in R5 and R6. Then, per
(b, s), with residuals r = y − ŷ:
* **held-out SD:** SD of r over P_b after removing its mean, sqrt(Σ(r − r̄)² / (n − 1));
* **source SD:** the pooled within-batch SD of the calibration residuals,
  sqrt(Σ c² / (N − G)), where c = r minus the mean over that instance's calibration cells
  of the same source batch, N = number of calibration cells and G = number of source
  batches present;
* **spread ratio** = held-out SD / source SD.

Per batch, the report gives the mean over seeds of the held-out SD, the source SD and the
ratio.

**Related to R3 at k = 5 (`results/r3/r3_summary.csv`, read only):**
* (i) mean coverage;
* the gain of (iii) over (i) in mean coverage;
* the gain of (iii) over (i) in 10th-percentile coverage.

The report gives one table per batch and the Spearman rank correlations across the four
batches of the spread ratio with each of these three. With n = 4 this is descriptive
only, and no p-values are given.

**Tongji (confirmatory setup).** The three held-out groups, Tongji1, Tongji2 and Tongji3,
are the only Tongji groups with finite (a) intervals.
* Source = the other two groups.
* Calibration split `default_rng(1000*(100 + g) + s)`.
* Features from `results/conf/Tongji/features.json`.
* In-range pool as in R5.

The script **stops** unless ŷ and q_src reproduce `results/r4/parts/diag_Tongji.csv` within
1e-9. The same quantities are computed, here with G = 2 source groups. They are related to
k = 5 results from `results/conf/Tongji/summary.csv` (columns coverage and p10, methods
i_bias and iii_honest), with the Spearman correlation over the three groups.

Caveat: Tongji3 has 9 in-range cells and only 4 evaluation cells at k = 5, so its SD and
its coverages are very noisy.

**Caveats, stated now.**
* The held-out SD is measured on all in-range cells, while the R3 coverages are averaged
  over draws of k = 5 labelled cells. The two use overlapping cells, so this is a
  description, not an out-of-sample test.
* With n = 4 (MATR) and n = 3 (Tongji), a rank correlation is ±1 by chance with
  probability 1/12 and 1/3 respectively.

## Part B: simulation with batch-specific spread

**Base.** R6 exactly: the 20 MATR instances, their real calibration cells and ŷ, the
held-out ŷ drawn with replacement from P_b, sigma = 0.0682 (recomputed by the same code),
methods (a), (i), (ii), (iii) and metrics as in R6. The R6 draw generator
`default_rng(20261224 + j)` (j = 0 Normal, j = 1 t3) is used unchanged, with the same
draws in the same order.

**New: batch spread.** For each of the four batches in a replicate (3 source + held-out),
z_g ~ N(0, 1). These are drawn from a **separate** generator,
`numpy.random.default_rng(20261234 + j)`, as a 2,000 × 4 array, redrawn for every replicate
and shared across all scenarios (common random numbers). The model is

  y_sim = ŷ + b_g + sigma_g · e,   with sigma_g = sigma · exp(s · z_g).

Note: E[sigma_g²] = sigma² · exp(2s²), so the average noise variance rises with s
(1.13× at s = 0.25, 1.65× at s = 0.5). This is accepted as specified.

**Grid:**
* s ∈ {0, 0.25, 0.5};
* tau/sigma ∈ {0, 1, 2};
* noise ∈ {Normal, t3};
* n_eval = 40;
* k ∈ {3, 5, 8, 15}.

That is 72 scenarios per variant, with 2,000 virtual held-out batches each.

**Variants.**
* **Primary:** source batches have **no** offsets (b_g = 0 for the three source batches),
  because the model is assumed to absorb its training batches' offsets. The held-out batch
  has b_g ~ N(0, tau²).
* **Secondary:** random source offsets b_g ~ N(0, tau²), as in R6's main model. It is
  reported only and is not used for the gate.

**Stated before running (algebra).** In the primary variant, delta cancels the held-out
offset exactly, so (i)–(iii) **do not depend on tau**; only (a) does. The three tau
values therefore give identical (i)–(iii) results. They are kept because the request
specifies them.

**Reproduction check.** At s = 0, the primary variant must reproduce R6's
`src_offsets_0` rows (n_eval = 40, tau/sigma ∈ {0, 1, 2}, k ∈ {3, 5, 8, 15}), and the
secondary variant R6's `main` rows. All four metrics for all four methods must match
within 1e-12. The script **stops** otherwise.

## Gate (primary variant only; fixed now; checked for reachability)

All three conditions must hold for **PASS**. Otherwise **FAIL**. The verdict is reported
exactly as computed, together with every check that fails.

1. **No advantage without scale shift.** At s = 0, for every tau/sigma ∈ {0, 1, 2},
   noise ∈ {Normal, t3} and k ∈ {5, 8, 15} (18 checks):
   |(iii) mean coverage − (i) mean coverage| ≤ **0.03**.
2. **The p10 advantage grows with scale shift.** For k ∈ {5, 8}, each tau/sigma and each
   noise type (12 checks), let G(s) = 10th percentile of coverage of (iii) minus that of
   (i). Each check requires G(0) ≤ G(0.25) ≤ G(0.5) **and** G(0.5) > G(0).
3. **Calibrated under scale shift.** At s = 0.5, for every tau/sigma, noise type and
   k ∈ {5, 8, 15} (18 checks): (iii) mean coverage lies in **[0.85, 0.95]** (inclusive).

Comparisons use the computed values without rounding. The 10th percentile uses
`numpy.percentile` with default linear interpolation over the 2,000 replicates.

**Reachability check, done before committing (from `results/r6/r6_summary.csv`,
`src_offsets_0`, n_eval = 40).** These s = 0 values are exact predictions, because the
s = 0 primary variant reproduces those R6 rows.

* **Condition 1** as first requested (tolerance 0.01) was **unreachable**. The s = 0 gaps,
  (iii) − (i), are the same for every tau:

  | k | Normal | t3 |
  |---|---|---|
  | 5 | +0.0208 | +0.0271 |
  | 8 | −0.0022 | −0.0019 |
  | 15 | +0.0116 | +0.0136 |

  The k = 5 and k = 15 gaps exceed 0.01. They are a rank-discreteness effect: with
  n_cal = 31–32, the pooled rank picks the 0.944–0.946 level at k = 5 and 0.935–0.936 at
  k = 15, against 0.935–0.938 for q_src alone. On seeing this, the PI set the tolerance to
  **0.03** before this amendment was committed. The 0.03 was chosen knowing these values.
  **Expected: condition 1 holds in 18 of 18**, with the largest gap 0.0271 (t3, k = 5),
  a margin of 0.0029. The values are exact, so no simulation noise applies.
* **Condition 2** needs s = 0.25 and 0.5, which R6 did not run. The expected G(0) values
  (identical for every tau) are:
  * k = 5: Normal +0.0275 (p10 0.8000 vs 0.7725), t3 +0.0500 (0.8250 vs 0.7750);
  * k = 8: Normal +0.0250 (0.8000 vs 0.7750), t3 +0.0250 (0.8000 vs 0.7750).

  With n_eval = 40, coverage moves in steps of 0.025, so ties between s values are
  possible. On seeing this, the PI chose the non-decreasing form with an overall rise
  (G(0.5) > G(0)) over strict increase. Not known in advance. In the primary variant the
  three tau checks for each (k, noise) are identical, so condition 2 effectively has 4
  distinct checks.
* **Condition 3** needs s = 0.5. Not known in advance. For reference, at s = 0 (iii) is
  0.889–0.914 for k ≥ 5. At s = 0.5 the average noise variance is 1.65× larger in every
  batch, held-out and source alike, so the direction of change is not obvious.

## Compute

As in R6: no refitting inside the simulation, vectorised numpy. Part A re-fits 20 + 15
small LightGBM models once. Expected run time: well under a few minutes.
