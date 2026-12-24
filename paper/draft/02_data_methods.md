# Manuscript draft: Data and Methods

Dec 10, 2026 · @Akaid

Sections 3–4 of the paper, written from the code and protocol files in the BATT repository. Items marked \[verify\] must be checked against the original source before submission.

## 3. Data

### 3.1 Datasets

All data were taken from the processed release of BatteryLife (Tan et al., 2025), which harmonises public battery-ageing datasets into a common per-cycle format under the MIT licence (Zenodo record 19688272). One dataset was used for method development and three for confirmation (Table 1).

**Development set (MATR).** The MATR data comprise 169 commercial LFP/graphite cells (nominal capacity 1.1 Ah) cycled under 77 fast-charging protocols in four collection batches: b1 (41 cells), b2 (43), b3 (40) and b4 (45). Batches b1–b3 together hold the 124 cells of Severson et al. (2019), whose batches started on 2017-05-12, 2017-06-30 and 2018-04-12, and b4 matches the 45-cell validation batch of Attia et al. (2020), started on 2019-01-24. Cycle life ranged from 144 to 2,228 cycles (median 756). Cells in one batch share a test campaign and, plausibly, a cell lot and chamber conditions, so holding out a whole batch mimics deploying a model on cells from a new production or test campaign.

**Confirmation sets.** After development on MATR had ended, confirmation datasets were selected from BatteryLife metadata alone, without access to cycle lives or capacity curves. A dataset qualified if it had at least three natural groups of at least eight cells; batch or laboratory groupings had priority, then temperature, cell type and protocol, and the download was capped at 3 GB. Three datasets qualified. SNL (Preger et al., 2020) was grouped by test temperature (15, 25 and 35 °C), each group mixing LFP, NCA and NMC cells; 48 of 61 cells were retained. Tongji (Zhu et al., 2022) was grouped by cell series, which are also chemistries (Tongji1 NCA, Tongji2 NCM, Tongji3 an NCM–NCA blend); 92 of 130 cells were retained. ZN-coin, zinc-ion coin cells released with BatteryLife (Tan et al., 2025), was grouped by package; 95 of 140 cells were retained. Our cell counts exceed those in the BatteryLife paper because we counted every cell file, including cells absent from its label files. The selection rule and the confirmatory protocol were committed before any of these data were downloaded.

### 3.2 Labels and features

**End-of-life label.** Cycle life is the first cycle at which the maximum discharge capacity Qd fell to 80% of nominal capacity, without smoothing, and the prediction target is y = log10(cycle life). Cells were excluded if they never crossed the threshold, lived 100 cycles or fewer, or lacked cycle 2, 10 or 100. *Deviation:* the pre-registered threshold (Qd < 0.88 Ah for MATR) excluded every cell in b1 and b3, whose recordings end at 0.8800–0.8834 Ah, so before any model was fitted it was changed to Qd ≤ 0.8 × nominal + 0.005 Ah and the change was logged. All 169 MATR cells were then retained, with labels 3–4 cycles earlier on average than those distributed with BatteryLife. The same tolerance was scaled to each confirmation dataset (80.45% of nominal).

**Features.** Features were computed per cell from cycles 1–100 only, following Severson et al. (2019), and are listed in Table F, where Qd(c) is the maximum discharge capacity in cycle c and Qdlin(c) the 1,000-point discharge capacity–voltage curve provided by BatteryLife.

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

The two resistance features were used only in the pilot: every b4 cell records internal resistance as zero, so from R1 onward they were removed for all cells. The confirmation sets lacked usable capacity–voltage curves, leaving the capacity-fade, charging and temperature features for SNL (10 in all) and the capacity-fade and charging features for Tongji and ZN-coin (7 in all).

### 3.3 Pre-registration procedure

The study ran as six rounds: a pilot, four amendments on MATR (R1–R4) and a confirmatory test on new data; Fig. 1 also shows the post-hoc analyses (R5), the simulations (R6, R7) and a second confirmatory test that was not run. Before each round, a protocol or amendment file stating the methods, the evaluation and a pass/fail gate with numeric thresholds was committed to a git repository. The round was then run as written, deviations were logged with their reasons, and any later qualification of a verdict, such as "not trusted" or "void", was added as an addendum rather than by editing the gate. The full commit history is public at https://github.com/aakaid010/battery-interval-batch-shift and archived at https://doi.org/10.5281/zenodo.25140204, so the order of every protocol and its results can be checked.

Amendments R1–R3 were designed after the results of the preceding round: each gate was fixed before its own round ran, but the designs were informed by earlier MATR results, so MATR is a development set. The confirmatory protocol fixed the methods, the primary method, the gate and the dataset-selection rule before any confirmation data were downloaded. R4, run afterwards, compared further baselines on the R3 draws without changing any earlier result; R5 added two post-hoc analyses without a gate, a decomposition of the coverage loss and a power calculation; a second confirmatory test was declared but not run (Section 6.4); R6 was a pre-registered semi-synthetic simulation of the few-shot corrections; and R7, designed after R6, extended it with batch-specific spread (Section 6.1). Three gates proved flawed, those of R3, the confirmatory test and R6, and all are reported rather than corrected (Section 7.3).

## 4. Methods

### 4.1 Point models

The primary point model was a LightGBM regressor (L2 objective; 300 trees, learning rate 0.05, 15 leaves, at least 5 samples per leaf, bagging and feature fractions 0.8 with bagging every iteration), trained without scaling or imputation. Its settings were fixed before the pilot and never tuned, and each configuration was run with seeds 0–4. Two secondary models were used: an elastic net (median imputation, standardisation, ElasticNetCV over l1 ratios 0.1–1 with 5-fold cross-validation), and a Gaussian-process regressor (constant × isotropic RBF kernel plus white noise, normalised targets, five optimiser restarts) whose native 90% intervals are ŷ ± 1.645σ, run on splits S1 and S2 only.

### 4.2 Evaluation splits

- **S1, random split.** Ten repeats, each holding out 30% of cells (51 cells) at random, the usual validation practice.
- **S2, batch held out.** Each batch was held out in turn and the model trained on the other three. This is the deployment case studied here.
- **S3, protocol cluster held out.** The 77 protocols were grouped into five clusters by k-means (fixed seed) on their SOC-weighted mean C-rate in four windows (0–20, 20–40, 40–60 and 60–80% SOC), and each cluster was held out in turn.

In every split and seed, 25% of the training cells formed the calibration set. Under S2, evaluation was restricted from R1 onward to in-range cells, whose true cycle life lies within the training range, to separate batch shift from extrapolation. For the few-shot methods, k ∈ {1, 2, 3, 5, 8} labelled cells were drawn from the in-range cells of the held-out batch, and coverage was measured on the remaining in-range cells; each k used 20 draws, giving 100 runs per point with the five model seeds. The confirmatory test used the same design, with each dataset's groups in place of batches and k ∈ {2, 3, 5, 8}.

### 4.3 Interval methods

All methods target 90% coverage (α = 0.10). For n scores S, the conformal quantile is the r-th smallest score, r = ⌈(n + 1)(1 − α)⌉, and it is infinite when r > n, that is, with fewer than 9 scores:

```latex
q(S) = \begin{cases} S_{(r)}, & r = \lceil (n+1)(1-\alpha) \rceil \le n \\ +\infty, & r > n \end{cases}
```

Let ŷ be the LightGBM prediction, S\_src = {|y\_i − ŷ\_i|} the absolute residuals on the calibration set and q\_src = q(S\_src). For the k labelled new-batch cells K, let r\_j = y\_j − ŷ\_j and let δ be their mean.

**(a) Split conformal, no correction.** The interval is ŷ ± q\_src. Conformalised quantile regression (LightGBM quantile models at 0.05 and 0.95) and Mondrian conformal by batch were also run in the pilot as comparisons.

**(i) Bias correction.** The interval is ŷ + δ ± q\_src.

**(ii) In-sample recalibration.** The quantile is recomputed over the source scores together with the bias-corrected new-batch scores. Because those scores use a bias estimated from the same cells, they are too small, and the method is reported but not trusted.

```latex
q_{ii} = q\big(S_{src} \cup \{\, |r_j - \delta| : j \in K \,\}\big), \qquad \hat{y} + \delta \pm q_{ii}
```

**(iii) Honest recalibration (k ≥ 2).** Each new-batch score uses a leave-one-out bias estimate from the other k − 1 cells, while the interval centre uses the bias from all k cells:

```latex
\delta_{-j} = \frac{1}{k-1}\sum_{i \in K,\, i \ne j} r_i, \qquad q_{iii} = q\big(S_{src} \cup \{\, |r_j - \delta_{-j}| : j \in K \,\}\big), \qquad \hat{y} + \delta \pm q_{iii}
```

**(iv) Batch-effect conformal.** Residuals are split into a batch effect and within-batch noise. For each source batch c, a LightGBM model trained on the other source batches gives residuals on c, which are centred within c; pooling over the C = 3 source batches gives N within-batch residuals e, with q\_w = q(|e|) and σ\_w = (Σe² / (N − C))^{1/2}. A model ŷ₄ trained on all source cells is corrected by b, its mean residual over K:

```latex
h = q_w + 1.645\,\frac{\sigma_w}{\sqrt{k}}, \qquad \hat{y}_4 + b \pm h
```

The second term allows for error in the estimated bias; added linearly to a quantile that already covers the noise, it makes the interval conservative by construction.

**(v) Weighted split conformal (R4).** Following Tibshirani et al. (2019), a logistic-regression classifier on standardised features separates the training-pool cells from all cells of the held-out batch, using no labels. With p(x) its probability that a cell belongs to the new batch, each calibration cell receives weight w(x) = p(x) / (1 − p(x)), and the interval is ŷ ± q\_v, with the weight of the test cell placed on +∞:

```latex
q_v = Q_{1-\alpha}\Big( \sum_{i=1}^{n} p_i \,\delta_{s_i} + p_{n+1}\,\delta_{+\infty} \Big), \qquad p_i = \frac{w(x_i)}{\sum_{j=1}^{n} w(x_j) + w(x_{\mathrm{test}})}
```

**(vi) Refit (R4).** LightGBM is retrained on the proper training cells together with the k new-batch cells, and the interval uses the source calibration scores. In **(vi-w)** the new-batch cells have sample weight 5.

### 4.4 Metrics

Coverage is the share of evaluation cells whose true y lies inside the interval \[lo, hi\]. Width is hi − lo in log10 cycle-life units; a width of 0.22 corresponds to a factor of about 1.66 between the interval's ends. The Winkler score adds a penalty for misses:

```latex
W = (hi - lo) + \frac{2}{\alpha}\max(lo - y, 0) + \frac{2}{\alpha}\max(y - hi, 0)
```

Signed error, the interval centre minus the truth averaged over cells, separates miscentring from width. Results are reported per group as well as pooled. An infinite interval counts as covering but is uninformative: groups whose intervals are infinite in every run are shown as ∞ and excluded from coverage means, with their number stated, and where only some cells receive infinite intervals, as for (v), coverage over finite intervals only is reported alongside.

### Items to verify before submission

- [ ] Batch dates and original sources of MATR b1–b4 (Severson et al., 2019; Attia et al., 2020). Liu (2026) labels the Severson batches 2017-05, 2017-06 and 2018-04; Wu et al. (2026) confirm the 2018 batch has 40 cells, matching our b3.
- [ ] Dataset sources and cell counts: resolved in docs/data\_version\_check.md and stated in 3.1. Still open: the SNL label file lists 52 cells while the BatteryLife paper says 50; mention it in a footnote if no explanation is found.
- [ ] Per-dataset feature lists for the confirmation sets (docs/inventory\_confirmatory.md).
- [ ] The confirmatory end-of-life tolerance of 80.45% of nominal: confirm the wording against docs/protocol\_confirmatory.md.
- [ ] Whether the S3 analysis used the same calibration fraction and seeds as S1 and S2.
- [ ] Code and data availability statement with the GitHub link and Zenodo DOI.
