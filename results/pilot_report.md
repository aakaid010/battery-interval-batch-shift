# Pilot report: are conformal 90% cycle-life intervals valid per group under deployment shift? (MATR)

Every number below comes from `src/features.py`, `src/evaluate.py` and `src/report.py`
run on the MATR subset. Full tables: `results/gate_and_tables.md`; runs:
`results/pilot_runs.csv` (2,950 group rows), `results/per_cell_runs.csv` (21,200 cell rows),
`results/per_cell.csv`; figure: `figures/coverage_by_group.png`.
Protocol: `docs/protocol.md` (committed `c241c3f` before evaluation; one logged deviation,
`b63cbde` + `ef516a4`, also before evaluation).

## 1. Data summary

* Source: BatteryLife processed, Zenodo record 19688272, `MATR.zip` (4.86 GB compressed),
  streamed one cell at a time by HTTP range requests; nothing but compact per-cell
  summaries kept (`data/cells/*.npz`). Hugging Face copy is gated (401) and was not used.
* **169 cells, 4 batches, 77 distinct charge protocols** (the MATR README says 81).
  Nominal capacity 1.1 Ah, LFP/graphite 18650, 30 °C chamber.

| batch | date (from the publications; not in the files) | cells | protocols | cycle life min | median | max |
|---|---|---|---|---|---|---|
| b1 | 2017-05-12 | 41 | 22 | 529 | 837 | 2228 |
| b2 | 2017-06-30 | 43 | 41 | 144 | 478 | 707 |
| b3 | 2018-04-12 | 40 | 8 | 534 | 960 | 1924 |
| b4 | 2019-01-24 | 45 | 9 | 440 | 770 | 1078 |
| all | | 169 | 77 | 144 | 756 | 2228 |

* **Label:** first cycle with max discharge capacity ≤ 0.885 Ah (80% of nominal + 0.005 Ah).
  **Deviation 1:** the pre-registered strict rule (< 0.88 Ah) dropped all 81 b1/b3 cells,
  because those recordings stop at the threshold (last capacity 0.8800–0.8834 Ah). The
  tolerance was approved and committed before any model was fit. Side effect: labels
  move 3–4 cycles earlier than BatteryLife's in every batch (median −0.46%; largest
  −53 cycles = −2.9%, one b1 cell). Only 2/169 labels match BatteryLife's exactly.
  Under the original strict rule, b2/b4 matched BatteryLife 88/88.
* **Dropped cells: 0.** (No cell has cycle life ≤ 100 and none lack cycles 2/10/100.)
* **Features possible:** all 14 pre-registered features were computed for all 169 cells:
  log var and log |min| of ΔQ100−10(V) (Qdlin curves present), Q2/Q10/Q100,
  Qmax−Q2, slope and intercept over cycles 91–100, charge time (cycles 2–6), temperature
  max/mean/min, IR2 and IR100−IR2. **Caveat:** b4 internal resistance is 0 in every
  cycle for all 45 cells, i.e. missing data stored as 0 (see section 3).
* **Protocol clusters** (k-means k=5, seed 0, on 77 unique 4-window C-rate vectors):
  sizes 73 / 16 / 47 / 17 / 16 cells. Cluster 4 (16 cells) is the "low-then-high"
  shape (centroid 4.1→5.7 C) with median life 520.

## 2. Gate (pre-registered; method (a) split conformal, LightGBM)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. S1 mean pooled coverage (10 repeats × 5 seeds = 50 runs, 51 test cells each) | 0.87–0.93 | **0.903** (sd 0.066, range 0.765–1.000) | yes |
| 2a. S2 (batch held out) worst-group coverage | < 0.80 | **0.056** (b2, n = 43) | yes |
| 2b. S3 (protocol cluster held out) worst-group coverage | < 0.80 | **0.613** (cluster 4, n = 16) | yes |

### **GATE: PASS**

Per-group coverage for (a) LightGBM (mean over 5 seeds, min–max across seeds):

| split | group | n | coverage | seed range | one-sided binomial p vs 0.90 |
|---|---|---|---|---|---|
| S2 | b1 | 41 | 0.590 | 0.41–0.76 | 1.4e-07 |
| S2 | b2 | 43 | 0.056 | 0.00–0.12 | 7.4e-39 |
| S2 | b3 | 40 | 0.610 | 0.53–0.70 | 5.9e-07 |
| S2 | b4 | 45 | 0.520 | 0.38–0.89 | 4.1e-11 |
| S3 | cluster0 | 73 | 0.827 | 0.79–0.88 | 0.028 |
| S3 | cluster1 | 16 | 0.700 | 0.44–1.00 | 0.017 |
| S3 | cluster2 | 47 | 0.945 | 0.87–0.98 | 0.86 |
| S3 | cluster3 | 17 | 0.953 | 0.88–1.00 | 0.83 |
| S3 | cluster4 | 16 | 0.613 | 0.56–0.69 | 0.0033 |

Pooled coverage of (a) LightGBM: S2 0.440, S3 0.840. Mean width ≈ 0.22 log10 units in
all three splits (median width ≈ 370–415 cycles), so intervals do **not** widen under
shift. The failure is miscentring, not width.

**Secondary methods** (not gate):

| split | method | pooled coverage | worst group (n) | infinite intervals |
|---|---|---|---|---|
| S1 | (a) elastic net | 0.897 | b1 0.863 | 0 |
| S1 | (b) CQR | 0.899 | b4 0.870 | 0 |
| S1 | (c) Mondrian, LightGBM | 0.967 | b4 0.951 | 1,909 of 2,550 cell-runs |
| S2 | (a) elastic net | 0.538 | b4 0.173 (n = 45) | 0 |
| S2 | (b) CQR | 0.453 | b2 0.149 (n = 43) | 0 |
| S2 | (c) Mondrian | not applicable (held-out batch never in calibration) | | |
| S3 | (a) elastic net | 0.892 | cluster0 0.819 (n = 73) | 0 |
| S3 | (b) CQR | 0.844 | cluster4 0.725 (n = 16) | 0 |
| S3 | (c) Mondrian, LightGBM | 0.937 | cluster1 0.838 (n = 16) | 599 of 845 cell-runs |

CQR does not fix the batch shift (S2 worst 0.149). Mondrian looks valid only because
most of its intervals are infinite (next section).

## 3. Surprising or suspicious findings

1. **Held-out b2 is almost never covered (0.056), and the misses are one-sided.** For
   held-out b2, 94% of cell-runs have the true life *below* the interval, with a mean
   signed error of +0.178 log10 (over-predicts life by about 50%). b2 holds the
   shortest-lived cells (min 144 cycles, log10 2.16), and the shortest life among the
   other three batches is 440 cycles (log10 2.64). So holding out b2 forces
   extrapolation below the training range. Part of this "batch shift" is really
   label-range shift.
2. **Misses flip sign by batch:** b1 and b3 are under-predicted (true life above the
   interval in 41% and 39% of cell-runs); b2 and b4 are over-predicted (94% and 48% below).
   That looks like a per-batch offset (b1/b3 recordings stop at EOL while b2/b4 run past
   it; mean cell temperature is 34.1 °C in b3 vs 32.5–33.6 °C in the others; mean charge time ranges 1,619–2,067 s by batch), not noise.
3. **b4 internal resistance is all zeros** (cycles 1–100, all 45 cells; missing data stored as 0).
   IR2 and IR100−IR2 therefore act as a perfect b4 indicator. In S2, the b4 fold sees a
   value never seen in training. In S1/S3 the model can learn a b4 offset from it. My
   availability check counted 0 as present. This is a pipeline bug in the feature set,
   left as pre-registered and **not** fixed after seeing results.
4. **Protocol cluster 4 is under-covered even under the random split** (S1 within-cluster
   coverage 0.603, about 4.7 test cells per run). So its S3 failure (0.613) is not caused
   by holding the cluster out. It points to a heteroscedastic or hard subgroup that a
   global residual quantile misses even without shift.
5. **Mondrian-by-batch is degenerate at this size.** About 8 calibration cells per batch
   is below the 9 needed for a finite 90% quantile, so 75% (S1) and 71% (S3) of its
   intervals are infinite and are counted as covered. Its ~0.95+ coverage is not
   evidence of validity.
6. **Seed sensitivity is large in small groups:** S3 cluster 1 ranges 0.44–1.00 across 5
   seeds (n = 16), and S2 b4 ranges 0.38–0.89. With n ≈ 16, a single-seed coverage figure is
   unreliable.
7. **Elastic net is better than LightGBM under cluster shift** (S3 worst 0.819 vs 0.613),
   but worse on held-out b4 (0.173), which fits the zero-IR artifact pushing a linear model
   far out of range.
8. Process notes: the per-cell peak-memory log in the extractor is broken (prints 0;
   wrong handle type in the Windows call). The only memory figure is Windows' whole-run peak
   for the resumed extraction, 623 MB. The first extraction run was stopped by the OS at
   cell 19 for low memory and resumed from saved cells.

## 4. What I would check next

1. **Repeat the gate with the IR artifact fixed** (treat 0 as missing, or drop IR
   features) and report it as a pre-registered sensitivity analysis, to see how much of
   the S2 b4 failure it explains.
2. **Separate label-range shift from batch shift:** S2 restricted to test cells whose
   cycle life falls inside the training range, and a batch-held-out split stratified by
   life.
3. **Batch offset diagnostics:** S2 coverage after per-batch recentring on a few labelled
   target cells (how many labelled cells from a new batch restore 0.90?). This is the
   practical deployment question.
4. **Weighted or covariate-shift conformal** (likelihood-ratio weights between batches)
   and Mondrian with pooled fallback / minimum group size, so method (c) is
   non-degenerate.
5. **Cluster 4:** check whether low-then-high C-rate protocols have more variable life
   and whether a locally adaptive score (normalised residual) covers them.
6. **Scale up:** more seeds (the seed spread is large at n ≈ 16), a cluster-count
   sensitivity (k = 3, 4, 6), and the other BatteryLife sub-datasets (HUST, SNL, CALCE) for
   cross-dataset shift.
7. Fix the extractor's per-cell memory logging before streaming larger datasets.
