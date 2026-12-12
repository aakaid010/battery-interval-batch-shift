# Manuscript draft: Data and Methods

Dec 10, 2026 · @Akaid

Sections 3–4 of the paper, written from the code and protocol files in the BATT repository. Items marked \[verify\] must be checked against the original source before submission.

## 3. Data

### 3.1 Datasets

All data were taken from the processed release of BatteryLife (Tan et al., 2025), which harmonises public battery-ageing datasets into a common per-cycle format under the MIT licence. We used one dataset for method development and three, chosen by a fixed rule before any download, for confirmation (Table 1).

**Development set (MATR).** The MATR data comprise 169 commercial LFP/graphite cells (nominal capacity 1.1 Ah) cycled under 77 fast-charging protocols in four collection batches: b1 (41 cells), b2 (43), b3 (40) and b4 (45) (b1–b3 together hold the 124 cells of Severson et al. (2019), whose batches started on 2017-05-12, 2017-06-30 and 2018-04-12; b4 matches the 45-cell validation batch of Attia et al. (2020), started on 2019-01-24). Cycle life ranged from 144 to 2,228 cycles (median 756). The batch is the unit of shift studied here: cells in one batch share a test campaign and, plausibly, a cell lot and chamber conditions, so holding out a whole batch mimics deploying a model on cells from a new production or test campaign.

**Confirmation sets.** After all development work on MATR had ended, confirmation datasets were selected from BatteryLife metadata alone, without access to cycle-life values or capacity curves. A dataset qualified if it had at least three natural groups with at least eight cells each; where several groupings existed, priority was given to batch or laboratory, then temperature, cell type and protocol, and the total download was capped at 3 GB. Three datasets qualified (Table 1). SNL (Preger et al., 2020) was grouped by test temperature (15, 25 and 35 °C); each temperature group contains LFP, NCA and NMC cells, so this grouping mixes chemistries. It has 61 cell files, of which 48 were retained after labelling. Tongji (Zhu et al., 2022) was grouped by cell series, which are also chemistries: Tongji1 NCA (66 cells), Tongji2 NCM (55) and Tongji3 an NCM–NCA blend (9); 92 of 130 cells were retained. ZN-coin, zinc-ion coin cells released with BatteryLife (Tan et al., 2025), was grouped by package; 95 of 140 cells were retained. All files came from Zenodo record 19688272. Our cell counts exceed those listed in the BatteryLife paper because we counted every cell file, whereas BatteryLife lists only cells in its cycle-life label files. Our end-of-life rule excluded all 22 unlabelled Tongji cells and 8 of the 9 unlabelled SNL cells; one unlabelled SNL cell entered the evaluation, and one labelled SNL cell was excluded for the same reason. In total the label rules excluded 13 of 61 SNL cells (Section 3.2). The selection rule and the confirmatory protocol were committed to version control before any of these data were downloaded.

### 3.2 Labels and features

**End-of-life label.** Cycle life was defined as the first cycle at which the maximum discharge capacity Qd fell to 80% of nominal capacity, with the small tolerance described under Deviation below, without smoothing. Cells were excluded if they never crossed the threshold, if their life was 100 cycles or fewer, or if cycle 2, 10 or 100 was missing. The prediction target was y = log10(cycle life).

*Deviation.* The pre-registered rule (Qd < 0.88 Ah for MATR) excluded every cell in b1 and b3, because their recordings end at 0.8800–0.8834 Ah, just above the threshold. Before any model was fitted, the rule was changed to Qd ≤ 0.8 × nominal + 0.005 Ah (0.885 Ah for MATR), and the change was logged. All 169 MATR cells were then retained. The tolerance shifts labels 3–4 cycles earlier than those distributed with BatteryLife (largest difference 53 cycles). For the confirmation sets the same tolerance was scaled to each dataset's nominal capacity (80.45% of nominal). The label rules excluded 13 of 61 SNL cells, 38 of 130 Tongji cells and 45 of 140 ZN-coin cells.

**Features.** Features were computed per cell from cycles 1–100 only, following Severson et al. (2019), and are listed in Table F. Qd(c) denotes the maximum discharge capacity in cycle c, and Qdlin(c) the 1,000-point discharge capacity–voltage curve provided by BatteryLife.

| Group | Feature | Definition |
| --- | --- | --- |
| Capacity–voltage curve | log\_var\_dQ | log10 of the variance of Qdlin(100) − Qdlin(10) over the 1,000 points |
|  | log\_abs\_min\_dQ | log10 of the absolute minimum of Qdlin(100) − Qdlin(10) |
| Capacity fade | Q2, Q10, Q100 | Qd at cycles 2, 10 and 100 |
|  | Qmax\_minus\_Q2 | Maximum of Qd over cycles 2–100, minus Q2 |
|  | slope\_91\_100, intercept\_91\_100 | Least-squares line of Qd against cycle number over cycles 91–100 |
| Charging | chg\_time\_2\_6 | Mean charge time over cycles 2–6 (first to last sample with current > 0.05 A before discharge begins) |
| Temperature | T\_max, T\_mean, T\_min | Maximum, mean and minimum cell temperature over cycles 2–100 |
| Resistance (pilot only) | IR2, IR100\_minus\_IR2 | Internal resistance at cycle 2, and its change to cycle 100 |

The pilot used all 14 features. From R1 onward the two resistance features were removed for all cells, because every b4 cell records internal resistance as zero, which makes them act as a batch indicator. The confirmation sets lacked usable capacity–voltage curves, and Tongji and ZN-coin lacked temperature, leaving 7–10 features \[list per dataset from docs/inventory\_confirmatory.md\].

### 3.3 Pre-registration procedure

The study ran as six rounds: a pilot, four amendments on MATR (R1–R4) and a confirmatory test on new data (Fig. 1). Each round followed the same procedure:

1. A protocol or amendment file stated the question, the methods, the evaluation and a pass/fail gate with numeric thresholds.
2. The file was committed to a git repository before any evaluation of that round was run, so its timestamp precedes the results.
3. The round was run exactly as written. Any deviation was logged in the file with its reason and timing.
4. The verdict was recorded as computed, followed by any later qualification (for example, "not trusted" or "void") in an addendum, never by editing the original gate.

Amendments R1–R3 were designed after the results of the preceding round, and each file says so. They are therefore pre-registered only in the narrow sense that each gate was fixed before its own round ran; their designs were informed by earlier MATR results. For this reason MATR is treated as a development set, and after R3 no further method changes were made on it. The confirmatory protocol fixed the methods, the primary method, the gate and the dataset-selection rule before any confirmation data were downloaded.

R4 was run after the confirmatory test. It compared further baseline corrections on MATR, on the same draws as R3, and changed no earlier method, result or verdict. R5 added two post-hoc analyses without a gate: a decomposition of the coverage loss by the batch offset, and a power calculation for coverage tests. A second confirmatory test was declared afterwards but not run, because no dataset met its selection rule (Section 6.4).

Two gates later proved flawed, and both flaws are reported rather than corrected after the fact. The R3 gate set only lower bounds on coverage, so a method that over-covered with very wide intervals could pass; that pass was voided. The confirmatory gate compared interval widths with an uncorrected baseline, which becomes undefined when small calibration sets give infinite intervals (Section 6). Code, protocol files, amendments and all results are released with the paper \[add GitHub and Zenodo DOI\].

## 4. Methods

### 4.1 Point models

The primary point model was a LightGBM regressor (L2 objective; 300 trees, learning rate 0.05, 15 leaves, minimum 5 samples per leaf, bagging and feature fractions 0.8 with bagging every iteration), trained without scaling or imputation. Settings were fixed before the pilot and never tuned. Each configuration was run with seeds 0–4.

Two secondary models were used. An elastic net (median imputation, standardisation, ElasticNetCV over l1 ratios 0.1–1 with 5-fold cross-validation) served as a linear comparison. A Gaussian-process regressor (constant × isotropic RBF kernel plus white noise, normalised targets, five optimiser restarts) gave native 90% intervals, ŷ ± 1.645σ. It was run on splits S1 and S2 only.

### 4.2 Evaluation splits

Three splits defined what "new data" meant.

- **S1, random split.** Ten repeats, each holding out 30% of cells (51 cells) at random. Test cells come from the same batches as training cells, which is the usual validation practice.
- **S2, batch held out.** Each of the four batches was held out in turn and the model trained on the other three. This is the deployment case studied here.
- **S3, protocol cluster held out.** Charging protocols were described by the SOC-weighted mean C-rate in four windows (0–20, 20–40, 40–60 and 60–80% SOC) and grouped into five clusters by k-means (k = 5, fixed seed) on the 77 unique protocols. Each cluster was held out in turn.

Within every split and seed, 25% of the training cells were drawn at random as the calibration set and the rest formed the proper training set. Under S2, evaluation was restricted to in-range cells, whose true cycle life lies within the range of the training cells, to separate batch shift from extrapolation beyond the observed range (from R1 onward). For the few-shot methods, k cells (k ∈ {1, 2, 3, 5, 8}) were drawn from the in-range cells of the held-out batch as labelled new-batch cells. Coverage was measured on the remaining in-range cells, never on the k used. Each k used 20 random draws with fixed seeds, giving 100 runs per point with the five model seeds.

The confirmatory test used the S2 design with each dataset's groups in place of batches: leave-one-group-out, in-range evaluation, k ∈ {2, 3, 5, 8}.

### 4.3 Interval methods

All methods target 90% coverage (α = 0.10). For a set of scores S with n elements, the conformal quantile is the r-th smallest score, with r = ⌈(n + 1)(1 − α)⌉. It is infinite when r > n, that is, when fewer than 9 scores are available:

```latex
q(S) = \begin{cases} S_{(r)}, & r = \lceil (n+1)(1-\alpha) \rceil \le n \\ +\infty, & r > n \end{cases}
```

Let ŷ be the LightGBM prediction from the proper training set, and S\_src = {|y\_i − ŷ\_i|} the absolute residuals on the calibration set, with q\_src = q(S\_src). For the k labelled new-batch cells K, let r\_j = y\_j − ŷ\_j and δ = mean of r\_j over K.

**(a) Split conformal, no correction.** The interval is ŷ ± q\_src. Conformalised quantile regression (LightGBM quantile models at 0.05 and 0.95) and Mondrian conformal by batch were also run in the pilot as comparisons.

**(i) Bias correction.** The interval is shifted by the new-batch mean residual, keeping the source quantile: ŷ + δ ± q\_src.

**(ii) In-sample recalibration.** The quantile is recomputed over the source scores together with the new-batch scores after bias correction:

```latex
q_{ii} = q\big(S_{src} \cup \{\, |r_j - \delta| : j \in K \,\}\big), \qquad \hat{y} + \delta \pm q_{ii}
```

Because the new-batch scores are computed with a bias estimated from the same cells, they are too small. This method is reported but not trusted.

**(iii) Honest recalibration (k ≥ 2).** Each new-batch score uses a leave-one-out bias estimate from the other k − 1 cells, while the interval centre uses the bias from all k cells:

```latex
\delta_{-j} = \frac{1}{k-1}\sum_{i \in K,\, i \ne j} r_i, \qquad q_{iii} = q\big(S_{src} \cup \{\, |r_j - \delta_{-j}| : j \in K \,\}\big), \qquad \hat{y} + \delta \pm q_{iii}
```

**(iv) Batch-effect conformal.** Residuals are split into a batch effect and within-batch noise. For each source batch c, a LightGBM model trained on the other source batches gives residuals on c, which are centred within c to give e\_c; pooling over the C = 3 source batches gives N within-batch residuals e. Then q\_w = q(|e|) and σ\_w = (Σe² / (N − C))^{1/2}. A separate model ŷ₄, trained on all source cells, is bias-corrected with b, the mean residual of ŷ₄ over K:

```latex
h = q_w + 1.645\,\frac{\sigma_w}{\sqrt{k}}, \qquad \hat{y}_4 + b \pm h
```

The second term allows for error in the estimated batch bias. Adding it linearly to a quantile that already covers the noise makes the interval conservative by construction (Section 6).

Three further corrections were added in R4 as baselines.

**(v) Weighted split conformal.** Following Tibshirani et al. (2019), a logistic-regression classifier (standardised features) is trained to separate the training-pool cells from all cells of the held-out batch, using features only. With p(x) its predicted probability that a cell belongs to the new batch, each calibration cell receives weight w(x) = p(x) / (1 − p(x)), and the interval is ŷ ± q\_v, where q\_v is the 90% quantile of the weighted calibration scores with the weight of the test cell placed on +∞:

```latex
q_v = Q_{1-\alpha}\Big( \sum_{i=1}^{n} p_i \,\delta_{s_i} + p_{n+1}\,\delta_{+\infty} \Big), \qquad p_i = \frac{w(x_i)}{\sum_{j=1}^{n} w(x_j) + w(x_{\mathrm{test}})}
```

The method uses no labels from the new batch, so it does not depend on k.

**(vi) Refit.** LightGBM is retrained on the proper training cells together with the k labelled new-batch cells, each at sample weight 1, and the interval is formed by split conformal with the source calibration scores.

**(vi-w) Weighted refit.** As (vi), with the k new-batch cells at sample weight 5.

### 4.4 Metrics

For each held-out group, coverage is the share of evaluation cells whose true y lies inside the interval \[lo, hi\]. Width is hi − lo in log10 cycle-life units; a width of 0.22 corresponds to a factor of about 1.66 between the interval's ends. The Winkler score combines width with a penalty for misses:

```latex
W = (hi - lo) + \frac{2}{\alpha}\max(lo - y, 0) + \frac{2}{\alpha}\max(y - hi, 0)
```

Signed error is the interval centre minus the truth, averaged over cells; it separates miscentring from width. Results are reported per group as well as pooled, because a pooled average can hide a group that is badly covered. An infinite interval counts as covering but is uninformative: it is shown as ∞, its width and Winkler score are reported as infinite, and it is excluded from coverage means, with the number of excluded groups stated. Where only some cells of a group receive infinite intervals, as for method (v), those cells count as covered, and coverage over finite intervals only is reported alongside.

### Items to verify before submission

- [ ] Batch dates and original sources of MATR b1–b4 (Severson et al., 2019; Attia et al., 2020). Liu (2026) labels the Severson batches 2017-05, 2017-06 and 2018-04; Wu et al. (2026) confirm the 2018 batch has 40 cells, matching our b3.
- [ ] Dataset sources and cell counts: resolved in docs/data\_version\_check.md and stated in 3.1. Still open: the SNL label file lists 52 cells while the BatteryLife paper says 50; mention it in a footnote if no explanation is found.
- [ ] Per-dataset feature lists for the confirmation sets (docs/inventory\_confirmatory.md).
- [ ] The confirmatory end-of-life tolerance of 80.45% of nominal: confirm the wording against docs/protocol\_confirmatory.md.
- [ ] Whether the S3 analysis used the same calibration fraction and seeds as S1 and S2.
- [ ] Code and data availability statement with the GitHub link and Zenodo DOI.
