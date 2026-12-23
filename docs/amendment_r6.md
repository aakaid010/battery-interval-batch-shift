# Amendment R6: semi-synthetic simulation of few-shot recalibration (pre-registered)

Status: written and committed on 2026-12-24, **before** any R6 code was written or run.

**What R6 is.** A simulation study grounded in MATR. It changes no earlier method, result or
verdict: the pilot, R1–R5, the confirmatory test (C1, FAIL) and the C2 record (not run) stand
exactly as recorded. R6 has its own gate, which applies only to the simulation. A pass would
show that honest recalibration (iii) behaves as intended when the batch shift is a pure
additive offset. It would not turn any earlier failure on real data into a pass. R6 was
designed knowing all earlier results.

Code: `src/r6.py`. Outputs: `results/r6/` (`r6_report.md`, `r6_summary.csv`,
`r6_property.csv`, `fig_r6_iii_coverage_vs_k.pdf/.png`, `run_log.txt`) and a dated R6 section
appended to `docs/results_summary.md`. Nothing is downloaded.

## 1. Fixed MATR ingredients

**Setup (R1, unchanged).** S2 batch held out; `results/cells.csv`; R1 feature set (12
features); LightGBM as in the pilot, seeds s = 0–4; calibration split per (b, s) from
`default_rng(1000*(100 + batch_index) + s)`, round(0.25 · n_source) cells (n_cal = 31–32);
alpha = 0.10; log10(cycle life). That gives 20 instances (4 held-out batches × 5 seeds).

**Predictions.** R1 saved ŷ only for held-out cells, not for the source calibration cells. So
the script re-fits the 20 R1 models **once**, to recover ŷ on each instance's calibration
cells and on its held-out in-range pool P_b (b1 39, b2 37, b3 40, b4 45). As in R5, the script
**stops** unless its (a) interval bounds match `results/r1/per_cell_runs.csv` (S2, lgbm,
a_split) for every in-range cell within 1e-9. No model is fitted inside the simulation.

**Scales (computed once from the real data; not tuned).**
* **sigma** (within-batch noise SD): pooled SD of the within-batch centred calibration
  residuals, as in R5 Part A. For each instance and source batch g, c_i = r_i − mean of r over
  that instance's calibration cells from g. Then sigma = sqrt(Σ c_i² / (N − G)) over all 20
  instances, where N = number of (instance, calibration cell) pairs and G = number of
  (instance, source batch) groups.
* **tau_MATR** (batch-offset SD): the observed R1 offsets m_b = mean of (y − ŷ) over P_b,
  averaged over seeds for each of the four batches; tau_MATR = sqrt(mean over b of m_b²). This
  is the RMS about zero, because a correct model has zero expected offset. The request expects
  about 0.12 log10.
* tau_MATR / sigma is reported as MATR's position on the grid. **The grid below sets
  tau = ratio × sigma.** tau_MATR is not used in the simulation itself.

## 2. Generative model

For every cell, y_sim = ŷ + b_g + e, where g is the cell's batch.
* **Offsets:** b_g ~ Normal(0, tau²), independently for each of the **four** batches in a
  virtual replicate: the three source batches and the virtual held-out batch. All four are
  drawn afresh in each replicate. This is the literal reading of the request ("each cell's
  label", "b_g is the offset of the cell's batch g").
* **Noise:** e ~ Normal(0, sigma²), or sigma · T₃ / sqrt(3) with T₃ Student-t with 3 df (so
  Var e = sigma²), independent across cells.
* **One virtual replicate:**
  1. pick an instance (b, s) uniformly from the 20;
  2. the source calibration cells are that instance's real calibration cells, each with its
     real ŷ and real source batch (so n_cal = 31–32 and the per-batch counts are MATR's);
  3. the virtual held-out batch has k labelled cells and n_eval evaluation cells. Their ŷ
     values are drawn **with replacement** from that instance's in-range pool P_b. (k + n_eval
     reaches 55, more than any P_b.)

**Stated before running (algebra, not a result).** Under this model every residual is
y_sim − ŷ = b_g + e. Coverage, width and Winkler score therefore do not depend on the ŷ values
at all. The MATR grounding enters only through sigma, tau_MATR, n_cal and the split of
calibration cells across source batches. ŷ is carried through the code anyway, as specified.
Also, delta = mean over K of (y − ŷ) removes the held-out offset exactly, so for (i)–(iii)
the held-out offset cancels. Their dependence on tau comes **only from the source offsets**,
which enter the source calibration scores and so q_src. (a) depends on both.

## 3. Scenarios (full grid)

* tau/sigma ∈ {0, 0.5, 1, 2, 3};
* noise ∈ {Normal, t3};
* n_eval ∈ {15, 40};
* k ∈ {2, 3, 5, 8, 15}.

That is 100 scenarios, with **2,000** virtual replicates each.

**Seeds and common random numbers.** For each noise type, one generator,
`numpy.random.default_rng(20261224 + j)` with j = 0 for Normal and 1 for t3, draws:
* the 2,000 instance choices;
* standard-normal offset variates for the 3 source batches and the held-out batch;
* standardised noise variates for up to 32 calibration cells and for 55 held-out cells;
* the 55 held-out ŷ indices.

The **same** draws are used for every tau/sigma, k and n_eval (tau and sigma only rescale
them). Held-out positions 0..k−1 are the labelled cells and positions 15..15+n_eval−1 are the
evaluation cells, so these never overlap. This makes the comparisons across k, tau/sigma and
methods paired.

## 4. Methods (as in `docs/amendment_r2.md` and `docs/amendment_r3.md`)

Source calibration scores |y_sim − ŷ| on the simulated source calibration cells give q_src.
The quantile rule is conf_q: the ⌈(n+1)(1−α)⌉-th smallest score, infinite if the rank exceeds
n. The vectorised version is checked against `evaluate.conf_q` on a sample of replicates; the
script stops on any mismatch. Then, with K = the k labelled cells and
delta = mean over K of (y − ŷ):
* **(a)** none: ŷ ± q_src;
* **(i)** bias correction: (ŷ + delta) ± q_src;
* **(ii)** recalibration: (ŷ + delta) ± q_ii, where q_ii = conf_q of the n_cal source scores
  together with the k in-sample scores |y_j − (ŷ_j + delta)|;
* **(iii)** honest recalibration: (ŷ + delta) ± q_iii, where q_iii = conf_q of the n_cal source
  scores together with the k scores |y_j − (ŷ_j + delta_(−j))|, and delta_(−j) = mean over
  K \ {j}. All k ≥ 2.

n_cal + k ≥ 33, so every quantile is finite.

## 5. Metrics

On the n_eval evaluation cells of each replicate:
* coverage (fraction covered);
* width 2q (log10);
* Winkler score at alpha = 0.10, averaged over cells:
  `W = (hi − lo) + (2/α)(lo − y)[y < lo] + (2/α)(y − hi)[y > hi]`.

Per scenario and method, the report gives:
* **mean coverage** over the 2,000 replicates;
* **10th percentile** of coverage across replicates;
* mean width;
* mean Winkler score.

## 6. Gate (fixed now; it has an upper bound, as learned from R3)

**Gate scenarios:** tau/sigma ∈ {0, 0.5, 1, 2}, noise Normal or t3, k ∈ {5, 8, 15}, and both
n_eval. That is 48 scenarios.

**PASS** if, in **every** gate scenario, both of these hold:
1. (iii) has mean coverage in **[0.87, 0.95]** (inclusive);
2. (iii)'s mean coverage is **≥** that of (i) **and ≥** that of (ii). Ties count as ≥.
   Comparisons use the computed values without rounding.

Otherwise **FAIL**. The verdict is reported exactly as computed. The report lists:
* every gate scenario that breaks a condition, and which condition it breaks;
* where (iii) leaves the band in the **full** grid, including k < 5 and tau/sigma = 3, which
  cannot affect the gate.

## 7. Property check (reported; not part of the gate)

Under the additive model with K the labelled cells:
* the leave-one-out new-batch score r_j − delta_(−j) has variance sigma²(1 + 1/(k−1));
* a test cell's r_test − delta has variance sigma²(1 + 1/k).

So the honest scores are stochastically larger, which should make (iii) slightly
conservative. The theoretical variance ratio is (1 + 1/(k−1)) / (1 + 1/k) = k² / (k² − 1).

From the simulation (scale-free, so computed at tau/sigma = 1, n_eval = 40), per noise type
and k, the report gives:
* the empirical variance ratio, Var(r_j − delta_(−j)) / Var(r_test − delta), pooled over
  replicates;
* the ratio of the 90th percentiles of the absolute scores;
* P(|honest score| > |test score|) for independent pairs, where 0.5 would mean no difference.

Expected for Normal noise: the variance ratio is k²/(k² − 1) and the quantile ratio is its
square root. For t3, only the variance ratio is exact.

Also recorded as algebra, and checked numerically: r_j − delta_(−j) = (k/(k−1))(r_j − delta).
So the honest scores are exactly k/(k−1) times the in-sample scores of (ii), and q_iii ≥ q_ii
in every replicate.

## 8. Secondary sensitivity analysis (not part of the gate; fixed now)

The source offsets are part of the model in Section 2. A model trained on the source batches
may, however, absorb their offsets, because MATR's features separate batches almost perfectly
(R4, AUC 0.92–1.00). So the full grid is also run with the **source offsets set to 0**, only
the held-out batch having b_g ~ N(0, tau²). Everything else, including the random draws, is
unchanged. Under this variant, (i)–(iii) do not depend on tau at all, because delta cancels
the only offset. Its results are reported in a separate table. They are **not** used for the
gate and cannot change the verdict.

## 9. Compute

There is no refitting inside the simulation, and everything is vectorised over replicates
with numpy. It is expected to run within a few minutes on the 8 GB laptop.
