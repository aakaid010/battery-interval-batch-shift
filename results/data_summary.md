# Data summary (MATR, BatteryLife processed)

* Cells downloaded: 169; kept: 169; dropped: 0
* Unique charging protocols (all cells): 77; among kept cells: 77
* Protocols whose stage list could not be mapped by the start_soc rule: 0 (see cells.csv `protocol_mapped`)
* Cycle life (kept): min 144, median 756, max 2228
* Agreement with BatteryLife MATR_labels.json: 2/169 identical; max abs diff 53

## Per batch

| batch | date (from publications) | kept cells | dropped | protocols | cycle life min | median | max |
|---|---|---|---|---|---|---|---|
| b1 | 2017-05-12 | 41 | 0 | 22 | 529 | 837 | 2228 |
| b2 | 2017-06-30 | 43 | 0 | 41 | 144 | 478 | 707 |
| b3 | 2018-04-12 | 40 | 0 | 8 | 534 | 960 | 1924 |
| b4 | 2019-01-24 | 45 | 0 | 9 | 440 | 770 | 1078 |

## Protocol clusters (k-means on unique protocol vectors, k=5, seed 0)

| cluster | unique protocols | kept cells | batches | centroid C-rate (0-20,20-40,40-60,60-80% SOC) | cycle life median |
|---|---|---|---|---|---|
| 0 | 36 | 73 | {'b1': np.int64(12), 'b2': np.int64(27), 'b3': np.int64(19), 'b4': np.int64(15)} | [4.87, 4.86, 4.82, 4.59] | 791 |
| 1 | 5 | 16 | {'b1': np.int64(6), 'b4': np.int64(10)} | [7.6, 6.78, 4.04, 3.18] | 596 |
| 2 | 20 | 47 | {'b1': np.int64(16), 'b2': np.int64(8), 'b3': np.int64(18), 'b4': np.int64(5)} | [5.74, 5.66, 4.65, 3.59] | 854 |
| 3 | 6 | 17 | {'b1': np.int64(7), 'b4': np.int64(10)} | [7.15, 4.6, 3.93, 3.67] | 751 |
| 4 | 10 | 16 | {'b2': np.int64(8), 'b3': np.int64(3), 'b4': np.int64(5)} | [4.06, 5.11, 5.64, 5.72] | 520 |

## Feature availability (kept cells)

* dQ_curve: 169/169
* temperature: 169/169
* internal_resistance: 169/169
* charge_time: 169/169

NaN counts per feature: log_var_dQ=0, log_abs_min_dQ=0, Q2=0, Q10=0, Q100=0, Qmax_minus_Q2=0, slope_91_100=0, intercept_91_100=0, chg_time_2_6=0, T_max=0, T_mean=0, T_min=0, IR2=0, IR100_minus_IR2=0

## Dropped cells

