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
