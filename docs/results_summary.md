# Results summary: conformal cycle-life intervals under group shift

Compiled from the recorded outputs; no new analysis. Every number is copied from the
files cited in each section. Coverage is for nominal 90% intervals; widths are in log10
(cycle life). n is the number of cells.

Sources: `docs/protocol.md`, `docs/amendment_r1.md`, `docs/amendment_r2.md`,
`docs/amendment_r3.md`, `docs/inventory_confirmatory.md`, `docs/protocol_confirmatory.md`;
`results/pilot_report.md`, `results/r1/r1_report.md`, `results/r2/r2_report.md`,
`results/r2/r2_notes.md`, `results/r3/r3_report.md`, `results/r3/r3_notes.md`,
`results/conf/confirmatory_report.md`, `results/conf/confirmatory_notes.md`.

---

## 1. Pilot (MATR; protocol committed before evaluation)

**Data.** BatteryLife MATR: 169 LFP cells, 4 batches (b1 41, b2 43, b3 40, b4 45), 77
charge protocols, cycle life 144-2228 (median 756). 0 cells dropped. 14 features from the
first 100 cycles.
**Deviation 1** (logged before any model was fit): the strict end-of-life rule (< 0.88 Ah)
dropped all of b1/b3, whose recordings stop at 0.8800-0.8834 Ah. The rule became
<= 0.885 Ah. Side effect: labels 3-4 cycles earlier than BatteryLife's (largest -53).

**Pre-registered gate** (split conformal (a), LightGBM): PASS if (1) S1 random-split mean
pooled coverage is within 0.87-0.93 **and** (2) worst-group coverage < 0.80 in S2
(batch held out) or S3 (protocol cluster held out).

| criterion | observed | met |
|---|---|---|
| 1. S1 mean pooled coverage (50 runs) | 0.903 (sd 0.066) | yes |
| 2a. S2 worst group | 0.056 (b2, n = 43) | yes |
| 2b. S3 worst group | 0.613 (cluster 4, n = 16) | yes |

**Verdict: PASS.**

**Key numbers.** S2 per batch: b1 0.590, b2 0.056, b3 0.610, b4 0.520; pooled S2 0.440.
Mean width about 0.22 in every split, so the intervals did not widen under shift. CQR also
failed in S2 (worst 0.149).

**Caveats (as recorded).**
* b4 internal resistance is stored as 0 for all 45 cells, so it acts as a batch flag.
* Held-out b2 lifetimes lie below the training range (min 144 vs 440).
* Mondrian-by-batch is degenerate: 75% (S1) and 71% (S3) of its intervals are infinite.
* Protocol cluster 4 is under-covered even in S1 (0.603).
* Coverage varies a lot across seeds in small groups (e.g. S3 cluster 1: 0.44-1.00).

---

## 2. R1: robustness (amendment committed before running; motivated by pilot results)

**Changes.** The two internal-resistance features are dropped for all cells. S2 coverage is
also reported on the in-range subset (true life within the training range).

**Pre-registered gate** ((a), LightGBM): (1) S1 mean pooled coverage within 0.87-0.93;
(2) under R1 + R2, at least one held-out batch has in-range coverage < 0.80 with
in-range n >= 15.

| criterion | observed | met |
|---|---|---|
| 1. S1 mean pooled coverage | 0.896 (sd 0.068) | yes |
| 2. b1 in-range | 0.600 (n = 39 / 41) | yes |
| 2. b2 in-range | 0.146 (n = 37 / 43) | yes |
| 2. b3 in-range | 0.620 (n = 40 / 40) | yes |
| 2. b4 in-range | 0.600 (n = 45 / 45) | yes |

**Verdict: PASS** (all four batches qualify).

**Key numbers.** In-range signed error (interval centre minus truth): b1 -0.106,
b2 +0.148, b3 -0.100, b4 +0.091. Nearly all misses fall on one side per batch.
Half-widths 0.10-0.12. Dropping the IR features raised held-out b4 coverage for the
elastic net from 0.173 to 0.591.

**Caveats.** The round is post hoc (motivated by the pilot). Out-of-range subsets are
tiny (b1 2 cells, b2 6).

---

## 3. R2: few-shot recalibration (amendment committed before running)

**Setup.** S2, R1 features, in-range cells. k labelled cells from the held-out batch
(k = 1, 2, 3, 5, 8; 20 draws x 5 seeds). (i) bias correction; (ii) recalibration with
in-sample new-batch residuals.

**Pre-registered gate:** for (ii), some k <= 5 with mean in-range coverage >= 0.85
across the four batches **and** no batch below 0.75.

| k | mean | b1 | b2 | b3 | b4 | meets gate |
|---|---|---|---|---|---|---|
| 1 | 0.803 | 0.792 | 0.968 | 0.708 | 0.744 | no |
| 2 | 0.828 | 0.803 | 0.983 | 0.729 | 0.799 | no |
| 3 | 0.854 | 0.825 | 0.983 | 0.771 | 0.838 | yes |
| 5 | 0.872 | 0.851 | 0.987 | 0.786 | 0.863 | yes |

**Verdict: PASS** (smallest k = 3). Later judged **not trusted** by the PI (see caveats).

**Key numbers.** With no correction, the mean is about 0.49 at every k. (i) at k = 3:
0.843. GPR (secondary): S1 coverage 0.898 (width 0.192). S2, **all held-out cells**:
b1 0.707, b2 0.349, b3 0.750, b4 0.733 (pooled 0.633). S2, **in-range cells only**: b1 0.744,
b2 0.378, b3 0.750, b4 0.733 (b3/b4 have no out-of-range cells). Both subsets come from the
GPR table in `results/r2/r2_report.md` (rows `all` and `in_range`); paper Table 4 uses the
in-range rows. This does not reproduce the reported "GPR stays valid under a one-year shift"
in this batch-held-out setup.

**Caveats.**
* The margin was 0.004, and (i) at k = 3 would fail.
* b3 never reached 0.80 (best 0.786); b2 over-covers (0.968-0.987), which offsets it in the
  mean.
* (ii) uses in-sample residuals: it changed the quantile in 0% of runs at k = 1, and
  coverage fell at k = 8 (0.856).
* At k = 5 the 10th-percentile coverage is 0.60 (b3) and 0.70 (b4).
* The 100 runs per cell are 20 shared draws x 5 seeds. The GPR seeds converge to identical
  kernels.

---

## 4. R3: batch-effect conformal and honest recalibration (amendment committed before running)

**Setup.** As R2. New (iv) batch-effect conformal: leave-one-source-batch-out residuals,
centred within batch; half-width = q_w + 1.645 sigma_w / sqrt(k). (iii) honest
recalibration with leave-one-out residuals among the k cells. (0), (i) and (ii) reproduce
R2 exactly.

**Pre-registered gate:** for (iv), some k <= 5 with mean in-range coverage >= 0.85 **and**
every batch >= 0.80.

| k | mean | b1 | b2 | b3 | b4 | meets gate |
|---|---|---|---|---|---|---|
| 1 | 0.996 | 0.996 | 1.000 | 0.989 | 0.998 | yes |
| 5 | 0.982 | 0.958 | 1.000 | 0.974 | 0.997 | yes |

**Verdict: PASS as computed, VOID by addendum.** The gate had only lower bounds; (iv)
passed by over-covering (0.977-0.996) with mean width 0.502 at k = 1 and 0.356 at k = 5,
against 0.221 for (i), about 1.5-2.3x wider. The PI recorded this as a gate-design flaw.

**Key numbers.** (iii) honest recalibration (not gated), k = 5: mean 0.887 (b1 0.866,
b2 0.987, b3 0.806, b4 0.887), width 0.237, Winkler 0.325 (best of all methods). At k = 3,
b3 is 0.787. At k = 5 the Winkler score of (iv) is 0.364, worse than (i) 0.341,
(ii) 0.331 and (iii) 0.325.

**Caveats.**
* The within-batch quantile q_w (0.10-0.14) was not smaller than R2's q_src (0.10-0.12).
* The k = 5 -> 8 drop persists in (iii) (0.887 -> 0.871), so it is not explained by
  in-sample scores alone.
* (iv) uses a point model trained on all source cells, so it is not a pure comparison of
  interval rules.
* After R3, MATR was declared the **development** dataset; no further method changes
  were made on it.

---

## 5. Confirmatory test (inventory and frozen protocol committed before any data download)

**Datasets** (chosen from metadata only; rule: >= 3 groups with >= 8 cells; priority
batch/lab > temperature > cell type > protocol; total <= 3 GB): SNL by temperature (61 cells),
Tongji by cell series (130), ZN-coin by package (140); 2.565 GB.
**Pipeline:** the R1 pipeline with the end-of-life tolerance scaled to nominal (80.45%),
leave-one-group-out, in-range evaluation, LightGBM, 5 seeds x 20 draws,
k in {2, 3, 5, 8}. Methods: (a) no correction, (i) bias correction, (iii) honest
recalibration [primary], (iv) batch-effect conformal [secondary].

**Pre-registered gate per dataset** ((iii), k = 5), ALL of: (1) mean in-range coverage
within 0.85-0.95; (2) every group >= 0.80; (3) mean width <= 1.3x that of (a).
**Overall PASS** requires the gate in >= 2 datasets **and** (a) failing (some group < 0.80)
in those same datasets.

| dataset | 1. mean (groups) | 2. min | 3. width ratio | gate | (a) fails |
|---|---|---|---|---|---|
| SNL | 0.884 (25C 0.876, 35C 0.892) | 0.876 | n/a: (a) infinite in 200/200 runs | FAIL | no (1.000, infinite) |
| Tongji | 0.930 (0.894 / 0.897 / 1.000) | 0.894 | 1.061 (0.281 / 0.264) | PASS | yes (Tongji1 0.757, Tongji3 0.128) |
| ZN-coin | 0.920 (0.936 / 0.836 / 0.988) | 0.836 | n/a: (a) infinite in 100/300 runs | FAIL | yes (package2 0.796) |

**Verdict: OVERALL FAIL** (1 of 3 datasets; 2 needed).

**Caveats (as recorded).**
* SNL and ZN-coin fail on calibration size, not on (iii)'s coverage. Folds with 22-32
  training cells give 6-8 calibration cells, below the 9 needed for a finite 90% quantile,
  so (a)/(i) are infinite and criterion 3 cannot be met.
* Tongji's PASS depends on the conformal rank at exactly k = 5. Tongji1 (iii) coverage
  is 0.779 / 0.796 / 0.894 / 0.837 at k = 2 / 3 / 5 / 8, so at k = 3 it would fail.
* Tongji3 has 4 evaluation cells at k = 5; SNL 15C was not evaluable (4 in-range cells).
* Tongji1 excludes 18/47 cells as out-of-range.
* SNL's (iii) intervals are 0.68-1.01 log10 wide.
* (iv) over-covers again (0.98-1.00).
* No dataset has ΔQ features; Tongji/ZN-coin have no temperature (7-10 features).
* Many cells were dropped by the label rules (13/61, 38/130, 45/140). SNL labels differ
  from BatteryLife's by up to 393 cycles.
* All groups are small; one cell moves coverage by 1/n.

---

## What is established, suggestive, or failed

| status | finding | basis |
|---|---|---|
| **Established** (pre-registered gates, MATR) | Split-conformal 90% intervals are calibrated on random cell splits | S1 0.903 (pilot), 0.896 (R1) |
| **Established** (pre-registered gates, MATR) | They fail for held-out collection batches, also on in-range cells and without the IR artifact | R1 in-range 0.146-0.620 in all 4 batches (n 37-45) |
| **Established** (MATR) | The batch failure is miscentring, not width: one-sided misses, stable width | R1 signed errors -0.106 / +0.148 / -0.100 / +0.091; width about 0.22 in all splits |
| **Suggestive** | No-correction intervals also fail under chemistry shift outside MATR | Tongji1 0.757 (n = 24); ZN-coin package2 0.796 (n = 7); one dataset each, small groups |
| **Suggestive** | A few labelled cells from the new group plus honest recalibration bring coverage near target at modest width | MATR R3 (iii) k = 5: 0.887, min 0.806 (not gated); Tongji gate PASS but k-sensitive; SNL/ZN-coin met coverage criteria 1-2 but not 3 |
| **Suggestive** | Protocol-cluster shift lowers coverage | S3 cluster 4 0.613 (n = 16), but cluster 4 is under-covered even in S1 (0.603) |
| **Suggestive** | GPR intervals are better than split-conformal LightGBM under batch shift but not valid | R2 S2 GPR vs split conformal (a): all held-out cells 0.349-0.750 vs 0.126-0.620; in-range cells 0.378-0.750 vs 0.146-0.620 (`results/r2/r2_report.md`, `results/r1/r1_report.md`, `results/r1/r1_inrange.csv`) |
| **Failed** | Confirmatory test of honest recalibration across new datasets | Overall FAIL (1 of 3), mainly via infinite baseline intervals from small calibration sets |
| **Failed / void** | Batch-effect conformal (iv) as a calibrated fix | R3 PASS void (over-covers 0.977-0.996 at 1.5-2.3x width); over-covers again in confirmatory |
| **Failed / not trusted** | In-sample few-shot recalibration (ii) | R2 PASS by 0.004; b3 never >= 0.80; in-sample scores |
| **Failed** | Mondrian-by-batch at this data size | 71-75% infinite intervals |
| **Not reproduced** | "GPR intervals stay valid under a one-year shift" | Not valid under batch hold-out here (pooled over all held-out cells 0.633); the shift types may differ, and that study was not checked |
| **Open** | Fixing batch-specific spread | b2 over-covers (0.97-1.00) and b3 under-covers under every corrected method on MATR |

## 6. R4: missing baselines on MATR and a miss-direction diagnostic (added 2026-12-10; amendment committed before running)
Protocol: `docs/amendment_r4.md` (commit db1bd8a, before any R4 code). Results: `results/r4/r4_report.md`,
`r4_summary.csv`, `r4_runs.csv`, `r4_v_diag.csv`, `diag_confirmatory.csv`. Nothing above this section was changed;
R4 does not alter any earlier verdict, and MATR evidence here is development evidence, not confirmation.
Reproduction: (a), (i), (iii) recomputed in R4 match `results/r3/r3_runs.csv` run by run (5,600/5,600 rows, max
deviation 1.1e-16); the confirmatory (a) model re-run matches all 3,000 stored `a_none` rows (max 1e-16).

**Part 1, k = 5, MATR S2 in-range (means over the 4 held-out batches):**

| method | mean coverage | worst batch | mean width | mean Winkler |
|---|---|---|---|---|
| (iii) honest recal. | 0.887 | 0.806 (b3) | 0.237 | 0.325 |
| (v) weighted split conformal (k-independent) | 0.959 | 0.913 (b1) | inf (88.2% of intervals infinite; all of b2) | inf |
| (vi) refit | 0.821 | 0.734 (b4) | 0.218 | 0.389 |
| (vi-w) refit, labelled cells weight 5 | 0.828 | 0.720 (b4) | 0.217 | 0.377 |

* **Pre-registered comparison: the claim "(iii) is the best calibrated few-shot method" HOLDS** as computed
  (criterion 1, worst-batch coverage with infinite intervals excluded per the amendment: (iii) 0.806, (vi) 0.734,
  (vi-w) 0.721, (v) has no finite interval in b2; criterion 2: (iii) is the only one of the four in [0.85, 0.95]).
* **Caveat that matters:** the verdict depends on the amendment's rule for infinite intervals in criterion 1, which
  was added when writing the amendment (it was not in the request). Counting infinite intervals as covering, (v)'s
  worst batch is 0.913 > 0.806 and the claim would not hold. (v) reaches that coverage almost entirely through
  infinite intervals: the batch classifier separates each held-out batch almost perfectly (in-sample AUC 0.95-1.00),
  the Kish effective calibration size is 5.6-7.4 of 31-32, and the test point's own weight dominates.
  Where (v) is finite, it covers only 0.43-0.83 of cells (b1, b3, b4).
* Refitting LightGBM with the k labelled cells (weight 1 or 5) corrects less of the batch offset than (i)/(iii):
  coverage rises with k (refit 0.590 at k = 1 to 0.857 at k = 8) but stays below (iii) at every k >= 2, and below
  (i) bias correction (0.853) at k = 5.
* Weighting the labelled cells 5x raises mean coverage at small k (k = 1: 0.633 vs 0.590), and the gain shrinks with k
  (k = 5: 0.828 vs 0.821, with a lower worst batch, 0.720 vs 0.734; k = 8: 0.854 vs 0.857).

**Part 2, method (a) on the confirmation sets (diagnostic only, no gate; in-range cells, 5 seeds):**
* Tongji: miscentring as on MATR, with one-sided misses. Tongji1 is predicted too long (signed error +0.076;
  97% of misses below the interval); Tongji3 too short (-0.204; all misses above; n = 9). Tongji2 is nearly
  centred (-0.019; miss rate 0.086).
* SNL 25C and 35C and ZN-coin package1: uncorrected intervals are infinite in all seeds (n_cal 6-8), so there are
  no misses to diagnose. The offsets are still present: SNL 25C +0.069, SNL 35C -0.113, package1 +0.033, with mean
  |error| 0.12-0.27, i.e. errors are large relative to the offsets.
* ZN-coin package2 (n = 12): +0.101, miss rate 0.167, misses split 40% above / 60% below. Package3 (n = 10):
  -0.049, one miss in 50 cell-seed pairs. SNL 15C (n = 4, not evaluable in the confirmatory test): +0.074.
* Reading: one-sided miscentring, as on MATR, is seen in Tongji1 (n = 29) and Tongji3 (n = 9, small). Tongji2 is
  nearly centred, ZN-coin package2 misses on both sides, and the infinite-baseline groups (SNL 25C/35C, package1)
  cannot be assessed by miss direction.

### Verdict under both readings (R4; added 2026-12-11, no result changed)

| reading | criterion 1: worst-batch coverage, (iii) / (v) / (vi) / (vi-w) | criterion 1 | criterion 2 | verdict |
|---|---|---|---|---|
| **(A) as committed in `docs/amendment_r4.md` (PRE-REGISTERED)**: finite intervals only | 0.806 / none finite in b2 / 0.734 / 0.721 | met | met | **HOLDS** |
| (B) (v) as a competitor on raw coverage, infinite = covering (NOT pre-registered) | 0.806 / 0.913 / 0.734 / 0.720 | NOT met | met | **DOES NOT HOLD** |

Reading (A) is the pre-registered one. The infinite-interval rule was in the amendment at commit db1bd8a
(2026-12-10 23:28:03 +06:00), before `src/r4.py` existed (23:28:52) and before the first R4 result file
(23:29:01); results were committed in 5024e16 (23:32:52). The rule was written by the analyst when drafting the
amendment, not by the request that defined the comparison, so (A) should be read together with (B).

Post-hoc separability check of (v) (not pre-registered; `results/r4/r4_v_separability.csv`): out-of-fold
(5-fold CV, 5 shuffles) AUC for separating each held-out batch from the source batches is 0.920 (b1),
1.000 (b2), 0.940 (b3), 0.974 (b4); the Kish effective sample size of the 31-32 calibration weights is
5.6-7.4 on average (1.96-10.8 across seeds); the share of infinite (v) intervals is 0.831, 1.000, 0.760, 0.938.
The batches are nearly separable on early-cycle features alone (b2 perfectly), which is why weighted split
conformal degenerates to infinite intervals here: it is not a usable competitor at these sample sizes, but under
reading (B) its uninformative coverage still beats (iii) on the worst-batch criterion.

## 7. Second confirmatory test (C2): not run (2026-12-11)
C2 was declared as a new, separate test with investigator-fixed rules. Its selection rule requires a BatteryLife
dataset not used before (i.e. not MATR, SNL, Tongji or ZN-coin) with at least 3 groups of at least 20 cells under one grouping variable, within a 4 GB
download. An inventory built from metadata only (Zenodo BatteryLife_Processed v12, record 21149533, plus the new
Hugging Face-only Farasis dataset; no cycle-life values or capacity curves opened) found **no qualifying
dataset**. MICH (formation 20/20) and Farasis (batch b1 73 / b2 31; 120.8 GB) have only two groups of at least
20 cells. SDU's per-cell protocol assignment is not in BatteryLife metadata. The investigator chose to record
C2 as **not run**: nothing was downloaded or evaluated, and the rule was not changed. C1 stands as reported.
Inventory and decision: `docs/protocol_confirmatory_c2.md`.

**Headline (2026-12-11, final inventory; selection rule not relaxed by investigator decision):** Of 15 further BatteryLife datasets (v12, including Farasis), none has 3 natural groups of at least 20 cells; the maximum is 2 (MICH, 20/20; Farasis, 73/31, 121 GB), and SDU could not be assessed because its per-cell protocol assignment is not published.

## 8. R5: post-hoc analyses, no gate (2026-12-11)
Protocol `docs/amendment_r5.md` (committed in 025d3bc before any R5 code). R5 adds analyses only. No earlier method,
result or verdict changes, and nothing was downloaded. Outputs are in `results/r5/` (`r5_report.md`, CSV files, two figures).

**A. Coverage of (a) predicted from the offset.** Each held-out batch's mean offset is added to the source batches'
centred calibration residuals, and predicted coverage is the share within ±q_src. The analysis reproduces the R1 intervals
(MATR S2 in-range, 805 cell-runs) and the R4 Tongji diagnostic (365 cell-runs) to 4e-16.

| batch / group | offset (y − ŷ) | predicted | observed of (a) |
|---|---|---|---|
| MATR b1 | +0.106 | 0.506 | 0.600 |
| MATR b2 | −0.148 | 0.231 | 0.146 |
| MATR b3 | +0.100 | 0.537 | 0.620 |
| MATR b4 | −0.091 | 0.658 | 0.600 |
| Tongji1 | −0.076 | 0.909 | 0.759 |
| Tongji2 | +0.019 | 0.886 | 0.914 |
| Tongji3 | +0.204 | 0.143 | 0.111 |

* **MATR:** absolute difference 0.058–0.094 per batch (0.203 at most per seed); r = 0.90 over the 20 seed-runs.
* **Tongji:** absolute difference 0.029–0.150 per group (0.310 at most per seed); r = 0.94.
* **Reading:** the offset alone, applied to the within-batch error spread, accounts for most of the coverage loss of
  (a). The prediction is within 0.10 for every MATR batch, Tongji2 and Tongji3.
* **Tongji1 is the exception** (predicted 0.909, observed 0.759). Its source calibration set contains only 1–3
  Tongji3 cells, and centring them on their own mean understates the spread.
* **Caveat:** the offset is measured on the same cells whose coverage is observed. This is a decomposition, not an
  out-of-sample prediction.

**B. Power of a coverage test against group size.** Binomial model, 10,000 replicates per point, seed 20261211;
exact binomial values agree.
* A method with true coverage 0.90 is wrongly seen below 0.80 (false failure), and one with true coverage 0.75 is
  wrongly seen at or above 0.85 (false pass).
* Both rates first fall below 0.10 at **25** evaluation cells, and stay below 0.10 from **35** evaluation cells:
  a group of 40 in-range cells at k = 5.
* The minimum calibration set for a finite 90% quantile is **9** cells.
* Where the actual groups sit:
  * the MATR batches (32–40 evaluation cells) are near this threshold, with b1 at 34 (false pass 0.107);
  * of the C1 groups, only ZN-coin package1 (45) is above it. Tongji2 (30), Tongji1 (24) and SNL 25C (19) are
    below it, and the remaining groups (4–8) are far below;
  * MICH (at most 15) is far below it.
* The model ignores calibration-draw variation, so real error rates are higher and these thresholds are optimistic.

**C. Farasis PC cells, b1 and b2: feasibility only; nothing downloaded or opened.**
* **Size:** 79 per-cell pickles: PC-b1 57 files, 40.6 GB; PC-b2 22 files, 16.5 GB; **57.1 GB in total**. Four
  MP/Driving files hold RPT data only.
* **Disk:** 80.0 GB free on C:.
* **Download time:** about 12 h at 1.32 MB/s, 19 h at 0.83 MB/s and 32 h at 0.50 MB/s (the speeds seen earlier).
* **Cycles 1–100:** not established. Each file is a single pickle, which needs the whole file; a range-read plus
  partial parse is untested.
* **Labels:** the only label file that avoids the cell files (`Farasis_labels.json`, 9.8 kB) holds author
  90%-SOH labels in equivalent full cycles, not this study's 80%-capacity cycle count.
* **Status:** stopped as instructed; awaiting a decision.

## 9. R6: semi-synthetic simulation of few-shot recalibration (2026-12-24; amendment committed before any R6 code)

Protocol: `docs/amendment_r6.md`. Code: `src/r6.py`. Outputs: `results/r6/`. R6 is a simulation, and it
changes no earlier result or verdict.

**Setup.**
* **Model:** the real R1 predictions ŷ (S2, 20 instances) are kept, and labels are replaced by
  y_sim = ŷ + b_g + e.
* **Offsets:** b_g ~ N(0, τ²) for the three source batches and for the virtual held-out batch, all redrawn in
  each replicate.
* **Scale:** σ = 0.0682 log10 (pooled within-batch centred calibration residual SD). The observed R1 offsets
  give τ_MATR = 0.1134, so MATR sits at **τ/σ ≈ 1.66**.
* **Grid:** 100 scenarios (τ/σ, Normal or t3 noise, n_eval, k), 2,000 replicates each, with common random
  numbers.
* **Reproduction:** the 20 refitted R1 models reproduce R1's (a) intervals exactly (max deviation 4e-16).
* **Run time:** 7 s.

**Gate: FAIL**, as computed. 16 of the 48 gate scenarios (τ/σ ≤ 2, k ≥ 5) satisfy both conditions.
* **Band [0.87, 0.95]:** met in 26 of 48. Every miss is *above* the band: τ/σ = 1 (0.950–0.961, except t3 at
  k = 8) and τ/σ = 2 (0.977–0.988).
* **(iii) ≥ (i):** met in 24 of 48. The failures are at **k = 8** at every τ/σ (by 0.002–0.008) and at
  **k = 15** for τ/σ ≥ 1 (by ≤ 0.003).
* **(iii) ≥ (ii):** met in 48 of 48. This holds by construction: the honest scores are exactly k/(k−1) times
  the in-sample scores, and q_iii < q_ii occurred in 0 replicates.

**Where (iii) fails across the full grid.**
* **Small k at τ/σ = 0:** k = 2 gives 0.852 under Normal noise, below the band.
* **Large τ/σ:** at τ/σ ≥ 1, every k is over-covered, up to 0.996 at τ/σ = 3.
* **In band:** τ/σ ∈ {0, 0.5} with k ≥ 3, plus k = 2 in some cases. Here (iii) runs from 0.871 to 0.931.

**Why, from the run and the algebra (post-run reading, not a pre-registered claim).**
1. **Over-coverage comes from the source offsets, not from (iii).**
   * delta removes the held-out offset exactly, so τ enters (i)–(iii) only through the source calibration
     scores, which carry the three source offsets and so inflate q_src.
   * With source offsets set to 0 (pre-registered secondary variant, not used for the gate), (iii) is
     0.888–0.914 in every gate scenario. 32 of 48 would then meet the gate conditions, and the remaining 16
     fail only "(iii) ≥ (i)" at k = 8 or 15.
   * This literal model, in which every source batch also carries an offset of SD τ, therefore says little
     about MATR as fitted: a model trained on the source batches largely absorbs their offsets.
2. **The k = 8 dip is conformal-rank discreteness.**
   * With n_cal = 31 or 32, the pooled rank ⌈(n+1)(0.9)⌉ selects the 0.923–0.925 empirical quantile at
     k = 8 (n = 39–40).
   * At k = 0, k = 5 and k = 15 it selects 0.935–0.938, 0.944–0.946 and 0.935–0.936, against 0.935–0.938 for
     q_src alone.
   * So q_iii is often below q_src at k = 8, and (iii) is narrower than (i) (width 0.236 vs 0.239 at τ/σ = 0,
     Normal).
3. **10th percentile of coverage:** at τ/σ = 0 and k = 5, (iii) has a mean of 0.899 but a 10th percentile of
   0.800 (n_eval = 40), so single batches often fall well below 0.90.

**Property check** (τ/σ = 1, n_eval = 40): honest leave-one-out scores against test-cell scores.
* **Variance ratio, Normal:** 1.396, 1.172, 1.073, 1.037 and 1.024 at k = 2, 3, 5, 8 and 15, against theory
  k²/(k²−1) of 1.333, 1.125, 1.042, 1.016 and 1.004. The ratio is slightly above theory at every k (sampling
  noise from correlated scores is a possible cause, not tested). It decreases with k, as predicted.
* **Variance ratio, t3:** noisy (0.97–1.20), as expected when the fourth moment is infinite.
* **Ratio of 90th percentiles of |score|:** 1.18 to 1.01 (Normal), close to the Normal theory √(k²/(k²−1)).
* **P(|honest| > |test|):** 0.514–0.541 for every k and both noise types.
* **Conclusion:** the honest scores are stochastically larger than the test scores, as expected. The effect is
  small beyond k = 3.

## 10. R7: is the (iii) over (i) gain a scale-shift effect? (2026-12-24; designed after R6, amendment committed before any R7 code)

Protocol: `docs/amendment_r7.md`. Code: `src/r7.py`. Outputs: `results/r7/`. R6 and all earlier verdicts stand as
recorded.

**Gate tolerances fixed after seeing R6, before the amendment was committed.** The reachability check showed that
the first-requested condition 1 (|(iii) − (i)| ≤ 0.01 at s = 0) could not be met: rank discreteness alone gives
+0.021 to +0.027 at k = 5. The PI therefore set:
* the condition 1 tolerance to 0.03;
* condition 2 to "non-decreasing with an overall rise".

**Part A: real-data spread diagnostic (descriptive, no gate).**
* **Method:** spread ratio = SD of held-out in-range residuals after removing the batch offset ÷ pooled within-batch
  SD of the source calibration residuals, averaged over seeds 0–4.
* **Reproduction:** both the MATR and the Tongji fits reproduce the earlier runs exactly.

| group | spread ratio | (i) coverage, k = 5 | (iii) − (i), mean | (iii) − (i), p10 |
|---|---|---|---|---|
| MATR b1 | 1.00 | 0.843 | +0.023 | +0.029 |
| MATR b2 | 0.64 | 0.987 | 0.000 | 0.000 |
| MATR b3 | 1.45 | 0.750 | +0.057 | +0.171 |
| MATR b4 | 0.99 | 0.832 | +0.055 | +0.102 |
| Tongji1 | 2.00 | 0.742 | +0.152 | +0.083 |
| Tongji2 | 1.02 | 0.926 | −0.029 | −0.067 |
| Tongji3 | 0.28 | 1.000 | 0.000 | 0.000 |

* **Spearman correlation of the spread ratio:**
  * with (i) coverage: −0.80 for MATR (n = 4) and −1.00 for Tongji (n = 3);
  * with the (iii) gain: +0.80 for MATR and +0.50 for Tongji, for both the mean and the p10 gain.
* **Reading (descriptive):**
  * the widest batches relative to source (b3, Tongji1) have the lowest (i) coverage and large (iii) gains;
  * the narrow batches (b2, Tongji3) are over-covered by (i) and gain nothing;
  * **b4 does not fit:** its spread ratio is 0.99, yet its gain is +0.055 (p10 +0.102), so spread does not account
    for all of the gain;
  * with n = 4 and n = 3, these correlations can easily arise by chance (|ρ| = 1 has probability 1/12 and 1/3), and
    the held-out SDs come from the same cells as the coverages.

**Part B: simulation with batch-specific spread** (σ_g = σ·exp(s·z_g)).
* **Reproduction:** s = 0 reproduces R6 exactly (max difference 2e-16).
* **Run time:** 16 s for Parts A and B together.

**Gate (primary variant, no source offsets): PASS**, as computed: condition 1 holds in 18 of 18 checks, condition 2
in 12 of 12 and condition 3 in 18 of 18.
* **Condition 1 (no advantage at s = 0):** the gaps are +0.021 and +0.027 at k = 5, −0.002 at k = 8 and +0.012 and
  +0.014 at k = 15 (Normal and t3 respectively), exactly as predicted in the amendment.
* **Condition 2 (p10 gain grows with s):** for G(0), G(0.25), G(0.5):
  * k = 5: 0.028 → 0.050 → 0.100 (Normal) and 0.050 → 0.075 → 0.125 (t3);
  * k = 8: 0.025 → 0.025 → 0.075 (Normal, a tie at the first step, allowed) and 0.025 → 0.050 → 0.075 (t3).
* **Condition 3 (calibrated at s = 0.5):** (iii) is 0.891–0.920 for k ≥ 5. Meanwhile (i) falls to 0.862–0.882.
* **Caveats:**
  * in the primary variant (i)–(iii) do not depend on τ, so the three τ rows of each check are copies: condition 2
    has 4 distinct checks and conditions 1 and 3 have 6 each;
  * the condition 1 tolerance was chosen knowing the s = 0 values (margin 0.003).

**Other observations (post-run, not gated).**
* **Single batches still miss under scale shift.** (iii)'s 10th percentile also falls with s, from 0.800 to 0.700 at
  k = 5 (Normal). (iii) narrows the gap but does not protect single batches.
* **Secondary variant (random source offsets, as R6):** (iii) still over-covers at τ/σ ≥ 1 (0.933–0.988 for k ≥ 5).
  Its p10 gain over (i) is small (−0.025 to +0.075), because both methods sit near full coverage.
* **Conclusion:**
  * in the simulation, a scale shift between batches produces a (iii) over (i) advantage, mainly in the lower tail of
    batch coverage, and no advantage beyond rank discreteness without it;
  * on the real batches, the ordering is consistent with this for 6 of the 7 groups, with b4 the exception. The
    evidence is descriptive only.
