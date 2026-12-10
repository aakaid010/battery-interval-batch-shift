# R5 report (post hoc, analyses only)

Protocol: docs/amendment_r5.md (committed before this run). No earlier method, result or
verdict changes. No gate; nothing downloaded.

## Part A: coverage of (a) predicted from the offset

Reproduction: MATR intervals match results/r1/per_cell_runs.csv and Tongji predictions match
results/r4/parts/diag_Tongji.csv within 1e-9 (script stops otherwise).

| dataset | group | n eval | n cal | mean offset (y − ŷ) | predicted | observed | abs. diff | max abs. diff over seeds |
|---|---|---|---|---|---|---|---|---|
| MATR | b1 | 39 | 32 | +0.106 | 0.506 | 0.600 | 0.094 | 0.203 |
| MATR | b2 | 37 | 32 | -0.148 | 0.231 | 0.146 | 0.085 | 0.155 |
| MATR | b3 | 40 | 32 | +0.100 | 0.537 | 0.620 | 0.083 | 0.162 |
| MATR | b4 | 45 | 31 | -0.091 | 0.658 | 0.600 | 0.058 | 0.142 |
| Tongji | Tongji1 | 29 | 11 | -0.076 | 0.909 | 0.759 | 0.150 | 0.310 |
| Tongji | Tongji2 | 35 | 14 | +0.019 | 0.886 | 0.914 | 0.029 | 0.100 |
| Tongji | Tongji3 | 9 | 21 | +0.204 | 0.143 | 0.111 | 0.032 | 0.127 |

MATR: per batch/group, mean |diff| 0.080, max 0.094; per seed (20 runs), mean |diff| 0.085, max 0.203; correlation predicted vs observed over seeds r = 0.904.

Tongji: per batch/group, mean |diff| 0.070, max 0.150; per seed (15 runs), mean |diff| 0.086, max 0.310; correlation predicted vs observed over seeds r = 0.944.

Smallest number of calibration cells from one source batch/group (over seeds): b1 6, b2 6, b3 7, b4 7, Tongji1 1, Tongji2 1, Tongji3 7. Centring a source group with
1-3 calibration cells on its own mean pulls its residuals to zero and narrows the assumed
within-group spread, which pushes predicted coverage up. This affects Tongji1 and Tongji2 (Tongji3 as
a source group). It is a property of the declared method; nothing was changed.

Per-seed values: r5_partA_offset_coverage.csv. Figure: fig_r5_offset_coverage.pdf.
Caveat (from the amendment): the offset is measured on the same cells whose coverage is observed, so
this is a decomposition, not an out-of-sample prediction.

## Part B: power of a coverage test against group size

Binomial model, 10,000 replicates per point, seed 20261211; exact binomial values agree with the
simulation within 0.012.

* Minimum calibration-set size for a finite 90% conformal quantile: **9**.
* Smallest n (evaluation cells) with both error rates below 0.10: **25** (group of 30 in-range cells at k = 5).
* Smallest n from which both stay below 0.10 up to n = 60: **35** (group of 40 at k = 5).

| point | n eval (k = 5) | false failure | false pass |
|---|---|---|---|
| MATR b1 | 34 | 0.044 | 0.107 |
| MATR b2 | 32 | 0.037 | 0.072 |
| MATR b3 | 35 | 0.020 | 0.097 |
| MATR b4 | 40 | 0.014 | 0.094 |
| SNL 25C | 19 | 0.120 | 0.110 |
| SNL 35C | 8 | 0.182 | 0.372 |
| Tongji1 | 24 | 0.079 | 0.123 |
| Tongji2 | 30 | 0.025 | 0.094 |
| Tongji3 | 4 | (n < 5, not simulated) | |
| ZN package1 | 45 | 0.011 | 0.043 |
| ZN package2 | 7 | 0.155 | 0.448 |
| ZN package3 | 5 | 0.083 | 0.236 |
| MICH (max) | 15 | 0.054 | 0.237 |

MICH: groups of 20 cells, so at most 15 evaluation cells at k = 5 (upper bound).
Caveat: the binomial model ignores calibration-draw variation and the dependence between
seeds and draws on the same cells; real error rates are higher, so these are lower bounds.
Full table: r5_partB_power.csv. Figure: fig_r5_power.pdf.

## Part C: Farasis PC cells, batches b1 and b2 (feasibility only; nothing downloaded)

* PC-b1: 57 files, total 40.6 GB; per file min 0.32, median 0.67, max 1.55 GB; 2 MP/Driving file(s) (RPT data only).
* PC-b2: 22 files, total 16.5 GB; per file min 0.27, median 0.75, max 1.33 GB; 2 MP/Driving file(s) (RPT data only).
* Total PC-b1 + PC-b2: 79 files, **57.1 GB** (55.8 GB for the 75 cells with cycling data).
* Free disk space on C: now: **80.1 GB**. The download fits (71% of free space).
* Estimated download time for all PC-b1 + PC-b2 files, at earlier observed speeds:
  * 0.50 MB/s (ZN-coin (data/conf/extract.log)): 31.7 h (1.3 days)
  * 0.83 MB/s (Tongji (data/conf/extract.log)): 19.1 h (0.8 days)
  * 1.32 MB/s (MATR (data/extract.log)): 12.0 h (0.5 days)
* Reading cycles 1–100 without downloading whole files: **not established**.
  * Each cell is one Python pickle of a whole BatteryML-style dict (`cell_id`, `cycle_data`, ...),
    not a zip of per-cycle members as for MATR. Python's unpickler needs the full stream,
    so the standard reader requires the whole file.
  * `cycle_data` is a list of per-cycle dicts with 1-s resolution arrays. If cycles are stored in order,
    cycles 1–100 sit in a prefix of the byte stream. A partial download (HTTP range) plus a
    custom truncated-stream parser could recover them, but this is untested: neither
    range support on these xet-backed files nor the in-file cycle order has been checked,
    since that needs requests to the data files.
* Reading the cycle-life label without the cell files: **partly**.
  * The repo has `Farasis_labels.json` (9,785 bytes), with author labels keyed by file name.
  * The README describes the labels as 90%-SOH labels in equivalent full cycles (EFC). That is
    not the 80%-of-nominal cycle-count label used in this study.
  * Our own label needs the capacity of every cycle up to end of life, which means the whole file.
  * The labels file was not opened.

Stopped here, as instructed; nothing was downloaded.
