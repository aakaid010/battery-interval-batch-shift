# Manuscript draft: Results

Dec 10, 2026 · @Akaid

Sections 5–6 of the paper. Every number is taken from docs/results\_summary.md and the exhibit tables; figure and table numbers follow the paper outline.

## 5. Results: intervals under batch shift

### 5.1 Calibrated on random splits

Under random splits (S1), split-conformal intervals with LightGBM reached their nominal coverage. Mean pooled coverage over 50 runs was 0.903 (SD 0.066) with all 14 features and 0.896 (SD 0.068) with the 12 features used from R1 onward, both inside the pre-registered band of 0.87–0.93. Coverage was 0.94, 0.91, 0.90 and 0.85 for test cells from b1–b4 (Fig. 2, left), and Gaussian-process intervals were also calibrated (0.898).

### 5.2 Failure under batch shift, caused by miscentring

With a whole batch held out (S2), coverage collapsed in every batch: 0.600 (b1, n = 39), 0.146 (b2, n = 37), 0.620 (b3, n = 40) and 0.600 (b4, n = 45) on in-range cells (Fig. 2, centre). All four batches met the pre-registered failure criterion.

The intervals did not fail by being too narrow: their mean width was about 0.22 log10 units under both S1 and S2. Instead, each held-out batch was predicted with a systematic offset. Mean signed errors were −0.106 (b1), +0.148 (b2), −0.100 (b3) and +0.091 (b4), comparable to the interval half-width of 0.10–0.12, and nearly all misses in a batch fell on the same side (Fig. 3). In cycle-life terms, b2 lives were over-predicted by about 40% and b1 and b3 lives under-predicted by about 20%. A post-hoc decomposition (R5) confirms that the offset accounts for the loss: adding each batch's offset to the within-batch spread of the source residuals gives coverage of 0.51, 0.23, 0.54 and 0.66 for b1–b4, within 0.06–0.09 of the observed values (r = 0.90 over seed runs; r = 0.94 on Tongji; Supplementary Fig. S2). The offset is measured on the evaluated cells, so this is a decomposition, not an out-of-sample prediction.

Holding out charging-protocol clusters (S3) produced no comparable failure. The worst cluster (n = 16) reached 0.575, but its cells were equally under-covered in random splits (0.581), so the shortfall is not a protocol-shift effect; of the other four clusters, only one fell below 0.80 (0.71).

### 5.3 Robustness of the failure

Three alternative explanations were ruled out in rounds whose gates were fixed before they ran. **Extrapolation:** restricting evaluation to in-range cells removed only 2 cells from b1 and 6 from b2, and raised b2 coverage only from 0.126 to 0.146. **A data artifact:** every b4 cell records internal resistance as zero; removing the resistance features raised held-out b4 coverage from 0.520 to 0.600 for LightGBM and from 0.173 to 0.591 for the elastic net, so the artifact worsened the failure but did not cause it. **The interval method:** conformalised quantile regression (worst batch 0.149) and the elastic net also failed, and Mondrian conformal by batch could not be applied to a fully held-out batch and elsewhere gave infinite intervals in 71–75% of cases, because each batch contributed only about eight calibration cells.

Gaussian-process intervals degraded less but were not valid either: in-range coverage was 0.744, 0.378, 0.750 and 0.733 for b1–b4, with offsets of the same signs as LightGBM (Supplementary Table S3). Wu et al. (2026) kept 97.5% coverage with composite-kernel GPR on the 2018 batch, our b3, but with intervals about 890 cycles wide; ours were narrow (0.18 log10 units for b3) and covered 0.750. Under batch shift, GPR intervals keep their coverage only when they are wide.

## 6. Results: correcting with a few cells from the new batch

### 6.1 Development on MATR

Because the failure is an offset, a few labelled cells from the new batch can estimate and remove it. Without correction, mean in-range coverage over the four held-out batches was 0.492 (worst batch 0.146). Every correction improved on this, and coverage rose with the number of labelled cells k (Fig. 4; Table 3 compares the methods at k = 5).

- **Bias correction (i)** raised mean coverage to 0.853 at unchanged width (0.221), but b3 stayed at 0.750.
- **In-sample recalibration (ii)** reached 0.872 (worst batch 0.786) and passed its gate at k = 3 by a margin of 0.004. The pass is not trusted: b3 never reached 0.80, and the new-batch scores, computed with a bias estimated from the same cells, are too small.
- **Honest recalibration (iii)** gave the best calibrated result: mean coverage 0.887, worst batch 0.806, width 0.237 and the lowest Winkler score (0.325); mean coverage was 0.845–0.887 for k = 2–8. It was not gated on MATR, so this is a development observation.
- **Batch-effect conformal (iv)** passed its gate at every k by over-covering (0.977–0.996 over k = 1–8), with intervals 1.5–2.3 times wider than bias correction (Supplementary Fig. S1). The pass was voided because the gate set no upper bound on coverage.

No method fixed the differences in spread between batches: under every correction b2 was over-covered (0.97–1.00) and b3 remained the hardest batch. Single deployments also varied: at k = 5, the 10th percentile of coverage across draws for in-sample recalibration was 0.60 for b3 and 0.70 for b4. With five labelled cells, coverage should be expected near, but not reliably at, the target.

A pre-registered semi-synthetic simulation (R6; Supplementary Fig. S3 and Table S4) kept the real MATR predictions and replaced the labels with known batch offsets and noise. When the source calibration residuals carried no batch offsets, honest recalibration gave mean coverage of 0.888–0.914 in every scenario with k ≥ 5 and offset-to-noise ratios up to 2, under both normal and heavy-tailed noise; single virtual batches still varied (10th percentile about 0.80), and under a pure offset honest recalibration stayed close to bias correction (differences of −0.002 to +0.027, mostly from the conformal rank rule). The simulation’s gate failed: its design also gave the source batches random offsets, which inflate the source quantile and cause over-coverage (0.95–0.99 at offset-to-noise ratios of 1–2), and it required (iii) to exceed (i) without a tolerance. The simulation therefore supports the offset mechanism, and suggests that the advantage of honest recalibration on MATR comes from batches that differ in spread, which the simulation did not model.

A second simulation (R7), designed after R6 and with its gate tolerances fixed from the R6 values before it ran, tested this by giving each batch its own noise level. Its gate passed. With equal spreads, honest recalibration and bias correction differed by at most 0.027 in mean coverage; as spreads varied more between batches, the gain of honest recalibration in the 10th percentile of coverage grew (at k = 5, from 0.03 to 0.05 to 0.10 under normal noise); and with strongly varying spreads, honest recalibration kept mean coverage at 0.891–0.920 while bias correction fell to 0.862–0.882 (Supplementary Fig. S4). The real batches show the same pattern descriptively: the held-out batches noisier than the source data (b3, spread ratio 1.45; Tongji1, 2.00) had the lowest bias-corrected coverage and the largest gains, whereas narrower batches (b2, Tongji3) gained nothing (Spearman ρ = 0.80 between spread ratio and gain on MATR, n = 4). Batch b4 gained (+0.055) without a wider spread, so spread is not the whole explanation, and single batches remained variable under every method.

### 6.2 Refitting and weighted conformal

Round R4 compared two further corrections on the same draws (Table 3). **Refitting** LightGBM with the five new cells did worse than recalibration: mean coverage 0.821 (worst batch 0.734), or 0.828 (worst batch 0.720) with the new cells weighted five times, because five cells barely change a model trained on about 95 source cells. **Weighted split conformal**, the standard correction for covariate shift, returned infinite intervals for 88% of cells. Early-cycle features separate each held-out batch from the source batches almost perfectly (cross-validated AUC 0.92–1.00), so the weights collapse onto a few calibration cells (effective sample size 5.6–7.4 of 31–32) and the quantile becomes infinite. Its raw coverage (mean 0.959, worst batch 0.913) therefore comes from uninformative intervals.

The pre-registered comparison favoured honest recalibration under the committed rule, which computes worst-batch coverage over finite intervals only; if infinite intervals count as covering, it does not. That rule was written after the R3 results were known, so we report both readings and do not treat the comparison as a clean confirmation.

### 6.3 Confirmatory test

The confirmatory test asked whether honest recalibration at k = 5 would hold on three datasets never used in development. Its gate required, per dataset, mean in-range coverage of 0.85–0.95, every group at least 0.80, and mean width at most 1.3 times that of the uncorrected intervals (a), in at least two of the three datasets, with (a) failing in those datasets. **The test failed: the gate was met only on Tongji** (Fig. 6; Table 3; Supplementary Table S2).

On Tongji, uncorrected intervals failed (Tongji1 0.757; Tongji3 0.128) and honest recalibration restored coverage (mean 0.930) at almost the same width (ratio 1.061), although the pass depended on k (Tongji1 0.796 at k = 3). On SNL and ZN-coin, honest recalibration met both coverage criteria (0.884 and 0.920). However, calibration sets of 6–8 cells made the uncorrected intervals infinite in every SNL run and for ZN-coin package1, so neither the width comparison nor the requirement that (a) fail could be met. The SNL intervals were also wide (0.68–1.01 log10 units), and several groups had only 4–7 evaluation cells, where one cell moves coverage by 0.14–0.25.

Where uncorrected intervals failed clearly, the misses were one-sided, as on MATR: Tongji1 was over-predicted by 0.076 log10 units, with 97% of its misses below the interval, and Tongji3 under-predicted by 0.204, with all misses above it. Honest recalibration reached target coverage wherever coverage could be measured, but the pre-registered confirmation failed, so we do not claim that the correction is confirmed.

### 6.4 A second confirmation could not be run

A second confirmatory test was planned with larger groups and an always-finite baseline. Its selection rule, fixed before any data were opened, required a further BatteryLife dataset with at least three natural groups of 20 or more cells within a 4 GB download. None of the 15 further datasets in BatteryLife v12 qualified (Supplementary Table S1): the maximum was two such groups (MICH, 20 and 20 cells; Farasis, 73 and 31 cells, 121 GB), and SDU could not be assessed. Rather than relax the rule after seeing the inventory, we recorded the test as not run.
