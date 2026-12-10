# Amendment R5: offset-explained coverage, power of a coverage test, Farasis feasibility

Status: written and committed on 2026-12-11, **before** any R5 code was written or run.

**R5 is post hoc.** It adds analyses only. It changes no earlier method, result or verdict:
the pilot, R1–R4, the confirmatory test (C1, FAIL) and the C2 record (not run) stand exactly
as recorded. R5 has **no gate** and produces no verdict. It is descriptive and cannot turn
any earlier failure into a pass. All three parts were designed knowing every earlier
result, including the R1 offsets and coverages that Part A re-uses.

Nothing is downloaded in R5. Part A reads only committed results files and the MATR cell
files already on disk; Part C reads only the saved Farasis file tree and README
(`data/raw_meta_c2/`).

Outputs: `results/r5/` (report, CSV files, figures); a dated R5 section appended to
`docs/results_summary.md`. Code: `src/r5.py`.

## Part A: coverage predicted from the offset

Question: does the batch's mean offset alone, applied to the source batches' within-batch
error spread, account for the coverage that (a) actually reached?

**MATR setup (R1, unchanged).** S2 batch held out; `results/cells.csv`; R1 feature set
(12 features); LightGBM as in the pilot, seeds s = 0–4; calibration split per (b, s) from
`default_rng(1000*(100 + batch_index) + s)`, round(0.25 · n_source) cells; alpha = 0.10;
everything in log10(cycle life). Method (a): interval ŷ ± q_src, with q_src the conformal
quantile (rank ⌈(n+1)(1−α)⌉) of |y − ŷ| on the calibration cells. Evaluation on the
in-range pool P_b (b1 39, b2 37, b3 40, b4 45 cells); no labelled cells are removed.

**Reproduction check.** The script re-fits the 20 (b, s) models and **stops** unless its
(a) interval bounds for every in-range cell match `results/r1/per_cell_runs.csv` (split S2,
model lgbm, method a_split) within 1e-9.

**Prediction, per (b, s).** Residuals are r = y − ŷ.
1. Calibration residuals r_i (source cells), grouped by each cell's own source batch.
2. Centred: c_i = r_i − mean of r over the calibration cells of the same source batch.
3. Offset m_{b,s} = mean of r over the in-range pool P_b (observed).
4. Predicted coverage = share of calibration cells with |c_i + m_{b,s}| ≤ q_src.
5. Observed coverage = share of P_b with y inside ŷ ± q_src.

Per batch, predicted and observed are averaged over the 5 seeds. Reported: predicted,
observed and |predicted − observed| per (b, s) and per batch, plus the mean and maximum
absolute difference.

**Tongji.** The same procedure on the confirmatory setup: held-out groups Tongji1, Tongji2
and Tongji3 (all have finite (a) intervals); source groups are the other Tongji groups;
calibration split `default_rng(1000*(100 + g) + s)`; features from
`results/conf/Tongji/features.json`; in-range pool as in the confirmatory protocol. The
script **stops** unless ŷ and q_src reproduce `results/r4/parts/diag_Tongji.csv` within
1e-9. Tongji3 has 9 in-range cells, so its observed coverage moves in steps of 1/9. SNL and
ZN-coin package1 have infinite (a) intervals and are not analysed. ZN-coin package2 and
package3 are not included, because the request names Tongji only.

**Caveat, recorded before running.** The offset m is measured on the same cells whose
coverage is observed. This is therefore a decomposition ("is a shift of the source error
spread enough to explain the coverage?"), not an out-of-sample prediction of coverage.

Outputs: `r5_partA_offset_coverage.csv` (per batch or group and seed),
`r5_partA_summary.csv` (per batch or group), `fig_r5_offset_coverage.pdf/.png`
(predicted vs observed, identity line, MATR and Tongji marked separately).

## Part B: power of a coverage test against group size

A simplified model of one held-out group: the number of covered evaluation cells is
X ~ Binomial(n, p) and observed coverage is X / n.
* n = 5, 6, …, 60 evaluation cells. With k = 5 labelled cells, the group needs n + 5
  in-range cells.
* False failure: P(X / n < 0.80) when p = 0.90.
* False pass: P(X / n ≥ 0.85) when p = 0.75.
* 10,000 replicates per (n, p), `numpy.random.default_rng(20261211)`. Exact binomial
  probabilities are computed alongside, as a check.
* Reported:
  - the smallest n at which both simulated error rates are below 0.10;
  - the smallest n from which both stay below 0.10 for every larger n up to 60. These can
    differ, because the rates are not monotone in n (the threshold falls on discrete
    counts).
* Also reported: the minimum calibration-set size for a finite 90% conformal quantile,
  computed from `conf_q` (expected: 9).
* Reference points marked on the figure (evaluation cells at k = 5):
  - MATR b1–b4: 34, 32, 35, 40;
  - C1 groups: SNL 25C 19 and 35C 8; Tongji1 24, Tongji2 30, Tongji3 4; ZN-coin package1 45,
    package2 7, package3 5;
  - MICH: groups of 20 cells, so at most 15 evaluation cells at k = 5. This is an upper
    bound, because out-of-range cells are not known without labels.

**Caveat, recorded before running.** The binomial model treats cells as independent given
p. Conformal coverage also varies with the calibration draw, and the gate averaged over
seeds and draws of the same cells. Both make real error rates **higher** than the simulated
ones, so the simulated rates are lower bounds and the "smallest n" is optimistic.

Outputs: `r5_partB_power.csv`, `fig_r5_power.pdf/.png`.

## Part C: feasibility of Farasis PC cells, batches b1 and b2 (no download)

The data come from the saved Hugging Face file tree (`data/raw_meta_c2/farasis_tree.json`)
and README (`data/raw_meta_c2/Farasis_README.md`), read on 2026-12-10 for C2.

Reported:
* Per-cell file sizes for PC-b1 (57) and PC-b2 (22) cells, and the totals. The 4 MP or
  Driving cells among them (cycling data removed upstream, RPT only) are also reported
  separately.
* Whether cycles 1–100 and the cycle-life label can be read without downloading whole
  files, judged from the documented file format only. No test request is made.
* Free disk space on this laptop.
* Estimated download time at the speeds seen in earlier downloads, taken from the final
  lines of `data/extract.log` and `data/conf/extract.log`: 0.50, 0.83 and 1.32 MB/s.

R5 then **stops**. Nothing is downloaded, and no Farasis label is read.

Outputs: `r5_partC_farasis_files.csv`, and the feasibility section of `r5_report.md`.
