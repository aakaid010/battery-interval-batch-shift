# Manuscript draft: Results

Dec 10, 2026 · @Akaid

Sections 5–6 of the paper. Every number is taken from docs/results\_summary.md and the exhibit tables; figure and table numbers follow the paper outline.

## 5. Results: intervals under batch shift

### 5.1 Calibrated on random splits

When test cells were drawn at random from the same batches as the training cells (S1), split-conformal intervals with the LightGBM model achieved their nominal coverage. Mean pooled coverage over 50 runs was 0.903 (SD 0.066) with all 14 features, and 0.896 (SD 0.068) with the 12 features used from R1 onward, both inside the pre-registered band of 0.87–0.93 (Table 2). Coverage was close to target in every batch: 0.94, 0.91, 0.90 and 0.85 for test cells from b1–b4 (Fig. 2, left). The Gaussian-process intervals were also calibrated in this setting (0.898). By the standard of random-split validation, the intervals would be judged reliable.

### 5.2 Failure under batch shift, caused by miscentring

When a whole batch was held out (S2), coverage collapsed in every batch. In the pilot, coverage of the held-out batch was 0.590 for b1, 0.056 for b2, 0.610 for b3 and 0.520 for b4 (pooled 0.440). Restricted to in-range cells and with the resistance features removed (R1), coverage was 0.600 (b1, n = 39), 0.146 (b2, n = 37), 0.620 (b3, n = 40) and 0.600 (b4, n = 45) (Fig. 2, centre). All four batches met the pre-registered failure criterion of coverage below 0.80 with at least 15 in-range cells.

The intervals did not fail by being too narrow. Their mean width was about 0.22 log10 units in every split, the same under S2 as under S1. Instead, each held-out batch was predicted with a systematic offset. Mean signed errors on in-range cells were −0.106 (b1), +0.148 (b2), −0.100 (b3) and +0.091 (b4). In cycle-life terms, b2 lives were over-predicted by about 40% and b1 and b3 lives under-predicted by about 20%. Nearly all misses in a batch fell on the same side of the interval (Fig. 3). The half-width of the intervals, 0.10–0.12, is of the same size as these offsets, so a shift of this magnitude moves most cells outside the interval.

A post-hoc decomposition (R5) checks that the offset accounts for the coverage loss quantitatively. Adding each held-out batch's mean offset to the within-batch spread of the source calibration residuals gives expected coverage of 0.51, 0.23, 0.54 and 0.66 for b1–b4, against observed coverage of 0.60, 0.15, 0.62 and 0.60 (absolute differences 0.06–0.09; r = 0.90 over the 20 seed runs; Fig. 7). On Tongji the same decomposition gives r = 0.94. The largest gap is Tongji1 (0.91 expected, 0.76 observed), where the source calibration set held only 1–3 cells of one group. The offset is measured on the same cells whose coverage is observed, so this is a decomposition rather than an out-of-sample prediction.

Holding out charging protocols did not produce a comparable failure. Under S3 the result was weaker and less clear-cut: the worst cluster (cluster 4, n = 16) reached 0.613 in the pilot and 0.575 with R1 features (Fig. 2, right). That cluster was, however, also under-covered when its cells appeared in random splits (0.603 in the pilot, 0.581 with R1 features), so its low coverage cannot be attributed to protocol shift. Of the other four clusters, only cluster 1 (n = 16) fell below 0.80 (0.71).

### 5.3 Robustness of the failure

Three explanations other than batch shift were checked, each in a round whose gate was fixed before it ran.

**Extrapolation.** Held-out b2 contains lives shorter than any in the training batches (minimum 144 cycles, against 440 in training), so part of its failure could be extrapolation. Restricting evaluation to in-range cells removed only 2 cells from b1 and 6 from b2, and coverage stayed low: b2 rose only from 0.126 to 0.146. Batches b3 and b4 have no out-of-range cells at all.

**A data artifact.** Every b4 cell records internal resistance as zero, so the resistance features could act as a batch label. Removing them for all cells raised held-out b4 coverage from 0.520 to 0.600 for LightGBM and from 0.173 to 0.591 for the elastic net. The artifact had worsened the failure, but did not cause it.

**The interval method.** The failure was not specific to split conformal or to LightGBM. Conformalised quantile regression reached a worst-batch coverage of 0.149 in S2, and the elastic net also failed on held-out batches. Mondrian conformal by batch, a standard remedy for group differences, could not be applied to a batch that is entirely held out. Where it could be applied, 71–75% of its intervals were infinite, because each batch contributed only about eight calibration cells.

Gaussian-process intervals degraded less than split conformal but were not valid either (Table 4). On in-range cells, GPR covered 0.744 (b1), 0.378 (b2), 0.750 (b3) and 0.733 (b4), against 0.600, 0.146, 0.620 and 0.600 for split conformal; on all held-out cells its pooled coverage was 0.633. Its signed errors had the same signs as those of LightGBM (−0.060, +0.130, −0.062, +0.072), so the model class changed the size of the offset but not its direction. Wu et al. (2026) reported that composite-kernel GPR intervals kept 97.5% coverage at the 95% level when trained on cells from the first two batches and tested on the 2018 batch, which corresponds to our held-out b3. Their intervals were, however, wide (mean width about 890 cycles), whereas ours were narrow (0.18 log10 units for b3) and covered 0.750 at the 90% level. The two results are consistent with a trade-off between coverage and width: under batch shift, GPR intervals keep their coverage only when they are wide.

## 6. Results: correcting with a few cells from the new batch

### 6.1 Development on MATR

Because the failure is a shift of the interval centre, the natural correction is to estimate the shift from a few labelled cells of the new batch. Without correction, mean in-range coverage across the four held-out batches was 0.492 (worst batch 0.146). All corrections improved on this, and coverage rose with the number of labelled cells k (Fig. 4). Table 3 compares the methods at k = 5.

- **Bias correction (i)** alone raised mean coverage to 0.853 at unchanged width (0.221), but b3 stayed at 0.750.
- **In-sample recalibration (ii)** reached 0.872 (worst batch 0.786). It passed its pre-registered gate at k = 3 with a margin of 0.004 (mean 0.854 against a threshold of 0.85). The pass is not trusted, for two reasons: b3 never reached 0.80 at any k, and the new-batch scores are computed with a bias estimated from the same cells, which makes them too small. Consistent with this, coverage fell from k = 5 to k = 8 (0.872 to 0.856) as those scores began to dominate the quantile.
- **Honest recalibration (iii)**, which scores each labelled cell against a bias estimated without it, gave the best calibrated result: mean coverage 0.887, worst batch 0.806, width 0.237 and the lowest Winkler score of all methods (0.325). Its mean coverage was 0.845, 0.867, 0.887 and 0.871 at k = 2, 3, 5 and 8. This method was not gated on MATR; its result is a development observation.
- **Batch-effect conformal (iv)** met its pre-registered gate at every k, but by over-covering: mean coverage was 0.977–0.996 over k = 1–8, with intervals 1.5–2.3 times wider than bias correction (0.502 at k = 1, 0.356 at k = 5). The gate set only lower bounds on coverage, so this pass was voided by addendum. Adding a bias-uncertainty term linearly to a quantile that already covers the within-batch noise makes the interval conservative by construction (Fig. 5).

No method fixed the differences in spread between batches. Under every corrected method b2 was over-covered (0.97–1.00) while b3 remained the hardest batch, so a single source quantile is too wide for one batch and too narrow for another. Individual deployments also varied: at k = 5, the 10th percentile of coverage across draws for in-sample recalibration was 0.60 for b3 and 0.70 for b4. A user with one new batch and five labelled cells should therefore expect coverage near, but not reliably at, the target.

### 6.2 Refitting and weighted conformal

Two further corrections were compared with honest recalibration in a separate pre-registered round (R4), on the same draws as R3 (Table 3).

**Refitting.** Retraining LightGBM with the k labelled new-batch cells added to its training set did not repair coverage. At k = 5, mean coverage was 0.821 (worst batch 0.734) with the new cells at weight 1, and 0.828 (worst batch 0.720) at weight 5, with widths of 0.217–0.218. Both are below bias correction alone (0.853) and honest recalibration (0.887, worst batch 0.806). Five cells barely change a model trained on about 95 source cells, so most of the offset survives the refit.

**Weighted split conformal.** This standard correction for covariate shift reweights calibration scores by an estimated likelihood ratio, using the features of the new batch but no labels. It returned infinite intervals for 88% of cells (83%, 100%, 76% and 94% for held-out b1–b4). The reason is that the batches are nearly separable on early-cycle features alone: a logistic-regression classifier separated each held-out batch from the source batches with cross-validated AUC of 0.92 (b1), 1.00 (b2), 0.94 (b3) and 0.97 (b4). The weights then concentrate on a few calibration cells (effective sample size 5.6–7.4 of 31–32 on average), and the weight of the test point pushes the quantile to infinity. Its raw coverage (mean 0.959, worst batch 0.913) therefore comes from uninformative intervals. The separability check was added after the run.

**Pre-registered comparison.** R4 asked whether honest recalibration had the highest worst-batch coverage of the few-shot methods and the lowest mean Winkler score among methods with mean coverage in \[0.85, 0.95\]. Under the rule committed with the amendment, which computes worst-batch coverage over finite intervals only, the claim holds. If the infinite intervals of weighted conformal are counted as covering, it does not, because that method reaches 0.913. The finite-interval rule was fixed before the run, but it was written after the R3 results were known, so we report both readings and do not treat the comparison as a clean confirmation.

### 6.3 Confirmatory test

The confirmatory test asked whether honest recalibration (iii) at k = 5 would hold on datasets never used in development. Its pre-registered gate required, per dataset, mean in-range coverage of 0.85–0.95, every group at least 0.80, and mean width no more than 1.3 times that of the uncorrected intervals (a); the overall test required this in at least two of the three datasets, with (a) failing in those same datasets. **The test failed: the gate was met in one dataset (Tongji) of the three required two.** Fig. 6, Table 3 and the confirmatory rows of Table 2 give the results.

**Tongji** behaved as MATR did. Uncorrected intervals failed (Tongji1 0.757, n = 24; Tongji3 0.128, n = 4), and honest recalibration restored coverage (0.894, 0.897 and 1.000; mean 0.930) at almost the same width (ratio 1.061). The pass depended on k: Tongji1 coverage under (iii) was 0.779, 0.796, 0.894 and 0.837 at k = 2, 3, 5 and 8, so the gate would have failed at k = 3.

**SNL and ZN-coin** failed the gate, but not on the coverage of (iii). In both, (iii) met the two coverage criteria: SNL 0.884 (25 °C 0.876, 35 °C 0.892) and ZN-coin 0.920 (minimum 0.836). They failed because the comparison with (a) could not be made. With 22–32 training cells per fold, the calibration sets held 6–8 cells, fewer than the 9 needed for a finite 90% conformal quantile, so the uncorrected intervals were infinite in every SNL run and for ZN-coin package1. An infinite interval cannot fail to cover and has no width to compare, so neither the width criterion nor the requirement that (a) fail could be met. Where (a) was finite in ZN-coin, it fell below 0.80 in one group (package2 0.796, n = 7) and not in the other (package3 0.986).

Three further observations qualify these results. The (iii) intervals were wide on SNL (0.68–1.01 log10 units, a factor of 5–10 in cycle life), which limits their practical use even where coverage was on target. Several groups were very small (Tongji3 4 cells, ZN-coin package2 7 and package3 5; SNL 15 °C was not evaluable with 4 in-range cells), so one cell moves their coverage by 0.14–0.25. And batch-effect conformal (iv) over-covered again (0.999–1.000 at k = 5) at widths of 0.63–2.04.

**Miss direction in the confirmation sets.** In the two groups whose uncorrected intervals failed clearly, the misses were one-sided, as on MATR. Tongji1 was over-predicted by 0.076 log10 units, with 97% of its misses below the interval; Tongji3 was under-predicted by 0.204, with all misses above it (n = 9). Tongji2 was nearly centred (−0.019) and nearly covered (miss rate 0.086). ZN-coin package2, which fell just below 0.80, missed on both sides. In SNL (offsets +0.069 at 25 °C and −0.113 at 35 °C) and ZN-coin package1 the uncorrected intervals were infinite, so miss direction could not be assessed. Miscentring therefore explains the clear failures that could be observed, but the confirmation sets cannot show that it is the general cause.

In summary, honest recalibration reached target coverage wherever coverage could be measured, but the pre-registered confirmation failed, chiefly because public groups are too small for the uncorrected baseline to be defined. We therefore do not claim that the correction is confirmed.

### 6.4 A second confirmation could not be run

A second confirmatory test was planned with larger groups and an always-finite baseline, so that its gate could be evaluated. Its selection rule, the first step of the protocol, was fixed before any data were opened and required a BatteryLife dataset not used so far with at least three natural groups of 20 or more cells under one grouping variable, within a 4 GB download. None of the 15 further datasets in the current BatteryLife release (v12) qualified (Supplementary Table S1). The maximum was two such groups: MICH (formation protocol, 20 and 20 cells) and Farasis (two batches of 73 and 31 cells, 121 GB). SDU could not be assessed because its per-cell protocol assignment is not given in the BatteryLife metadata. Relaxing the rule after seeing this inventory would have weakened the test, so the second confirmation was recorded as not run. At the group sizes of current public battery data, coverage under batch shift cannot be confirmed by a test of useful power.
