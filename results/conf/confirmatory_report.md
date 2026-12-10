# Confirmatory test (frozen protocol: docs/protocol_confirmatory.md)

MATR was the development dataset. Datasets and groups were fixed from metadata only (docs/inventory_confirmatory.md). Means over 5 seeds x 20 draws = 100 runs per (group, k, method). Small groups give noisy coverage: with n evaluation cells, one cell moves coverage by 1/n.

## Overall verdict

| dataset | gate (iii, k=5) | (a) fails | counts toward PASS |
|---|---|---|---|
| SNL | FAIL | no | no |
| Tongji | PASS | yes | yes |
| ZN-coin | FAIL | yes | no |

### **OVERALL: FAIL** (1 of 3 datasets satisfy gate + (a) failure; 2 needed)

## SNL

Kept cells 48; features (10): Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6, T_max, T_mean, T_min. dQ features dropped: Qdlin usable in 0/48 kept cells (< 90%)

Groups: 15C 8, 25C 24, 35C 16 (kept cells).

| held-out group | n group | training range (cycles) | in-range pool n | out-of-range n | n eval at k=5 |
|---|---|---|---|---|---|
| 15C | 8 | 153-3771 | 4 | 4 | n/a (pool < 8) |
| 25C | 24 | 138-3771 | 24 | 0 | 19 |
| 35C | 16 | 138-3121 | 13 | 3 | 8 |

### Gate, SNL (method (iii), k = 5)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. mean in-range coverage over 2 groups | 0.85-0.95 | **0.884** (25C 0.876, 35C 0.892) | yes |
| 2. every group | >= 0.80 | min **0.876** | yes |
| 3. width (iii) / width (a) | <= 1.3 | **n/a** (n/a / n/a; infinite intervals: (a) 200, (iii) 0 of 200 runs) | no |
| (a) fails: some group < 0.80 | required for overall | (25C 1.000, 35C 1.000) | no |

**SNL gate: FAIL**; (a) fails: no


#### SNL: Coverage [10th-90th pct] vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | 25C | 22/21/19/16 | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) |
| (a) no correction | 35C | 11/10/8/5 | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) |
| (i) bias correction | 25C | 22/21/19/16 | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) |
| (i) bias correction | 35C | 11/10/8/5 | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) |
| (iii) honest recal. [primary] | 25C | 22/21/19/16 | 1.000 [1.00-1.00] (100 inf) | 0.862 [0.62-1.00] | 0.876 [0.63-1.00] | 0.921 [0.74-1.00] |
| (iii) honest recal. [primary] | 35C | 11/10/8/5 | 0.806 [0.45-1.00] | 0.876 [0.60-1.00] | 0.892 [0.50-1.00] | 0.910 [0.60-1.00] |
| (iv) batch-effect conformal | 25C | 22/21/19/16 | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] |
| (iv) batch-effect conformal | 35C | 11/10/8/5 | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] |

#### SNL: Mean width (log10, finite intervals) vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | 25C | 22/21/19/16 | n/a | n/a | n/a | n/a |
| (a) no correction | 35C | 11/10/8/5 | n/a | n/a | n/a | n/a |
| (i) bias correction | 25C | 22/21/19/16 | n/a | n/a | n/a | n/a |
| (i) bias correction | 35C | 11/10/8/5 | n/a | n/a | n/a | n/a |
| (iii) honest recal. [primary] | 25C | 22/21/19/16 | n/a | 1.048 | 1.013 | 1.090 |
| (iii) honest recal. [primary] | 35C | 11/10/8/5 | 0.635 | 0.661 | 0.680 | 0.695 |
| (iv) batch-effect conformal | 25C | 22/21/19/16 | 2.309 | 2.138 | 1.966 | 1.842 |
| (iv) batch-effect conformal | 35C | 11/10/8/5 | 2.487 | 2.301 | 2.114 | 1.979 |

#### SNL: Mean Winkler score (log10, finite intervals) vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | 25C | 22/21/19/16 | n/a | n/a | n/a | n/a |
| (a) no correction | 35C | 11/10/8/5 | n/a | n/a | n/a | n/a |
| (i) bias correction | 25C | 22/21/19/16 | n/a | n/a | n/a | n/a |
| (i) bias correction | 35C | 11/10/8/5 | n/a | n/a | n/a | n/a |
| (iii) honest recal. [primary] | 25C | 22/21/19/16 | n/a | 1.637 | 1.397 | 1.335 |
| (iii) honest recal. [primary] | 35C | 11/10/8/5 | 1.012 | 0.844 | 0.836 | 0.786 |
| (iv) batch-effect conformal | 25C | 22/21/19/16 | 2.309 | 2.138 | 1.966 | 1.842 |
| (iv) batch-effect conformal | 35C | 11/10/8/5 | 2.487 | 2.301 | 2.114 | 1.979 |
## Tongji

Kept cells 92; features (7): Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6. dQ features dropped: Qdlin usable in 0/92 kept cells (< 90%) T_max dropped: NaN for every kept cell T_mean dropped: NaN for every kept cell T_min dropped: NaN for every kept cell

Groups: Tongji1 47, Tongji2 36, Tongji3 9 (kept cells).

| held-out group | n group | training range (cycles) | in-range pool n | out-of-range n | n eval at k=5 |
|---|---|---|---|---|---|
| Tongji1 | 47 | 194-546 | 29 | 18 | 24 |
| Tongji2 | 36 | 118-474 | 35 | 1 | 30 |
| Tongji3 | 9 | 118-546 | 9 | 0 | 4 |

### Gate, Tongji (method (iii), k = 5)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. mean in-range coverage over 3 groups | 0.85-0.95 | **0.930** (Tongji1 0.894, Tongji2 0.897, Tongji3 1.000) | yes |
| 2. every group | >= 0.80 | min **0.894** | yes |
| 3. width (iii) / width (a) | <= 1.3 | **1.061** (0.281 / 0.264; infinite intervals: (a) 0, (iii) 0 of 300 runs) | yes |
| (a) fails: some group < 0.80 | required for overall | (Tongji1 0.757, Tongji2 0.912, Tongji3 0.128) | yes |

**Tongji gate: PASS**; (a) fails: yes


#### Tongji: Coverage [10th-90th pct] vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | Tongji1 | 27/26/24/21 | 0.755 [0.66-1.00] | 0.753 [0.65-1.00] | 0.757 [0.67-1.00] | 0.758 [0.62-1.00] |
| (a) no correction | Tongji2 | 33/32/30/27 | 0.915 [0.76-1.00] | 0.915 [0.78-1.00] | 0.912 [0.77-1.00] | 0.916 [0.78-1.00] |
| (a) no correction | Tongji3 | 7/6/4/- | 0.113 [0.00-0.43] | 0.108 [0.00-0.50] | 0.128 [0.00-0.50] | n/a |
| (i) bias correction | Tongji1 | 27/26/24/21 | 0.710 [0.55-1.00] | 0.713 [0.50-1.00] | 0.742 [0.62-1.00] | 0.737 [0.57-1.00] |
| (i) bias correction | Tongji2 | 33/32/30/27 | 0.890 [0.73-0.97] | 0.909 [0.81-1.00] | 0.926 [0.87-1.00] | 0.920 [0.85-1.00] |
| (i) bias correction | Tongji3 | 7/6/4/- | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | n/a |
| (iii) honest recal. [primary] | Tongji1 | 27/26/24/21 | 0.779 [0.63-1.00] | 0.796 [0.62-1.00] | 0.894 [0.70-1.00] | 0.837 [0.61-1.00] |
| (iii) honest recal. [primary] | Tongji2 | 33/32/30/27 | 0.931 [0.85-1.00] | 0.938 [0.88-1.00] | 0.897 [0.80-0.97] | 0.901 [0.85-1.00] |
| (iii) honest recal. [primary] | Tongji3 | 7/6/4/- | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | n/a |
| (iv) batch-effect conformal | Tongji1 | 27/26/24/21 | 0.987 [1.00-1.00] | 0.983 [0.98-1.00] | 0.999 [1.00-1.00] | 0.997 [1.00-1.00] |
| (iv) batch-effect conformal | Tongji2 | 33/32/30/27 | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] |
| (iv) batch-effect conformal | Tongji3 | 7/6/4/- | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | n/a |

#### Tongji: Mean width (log10, finite intervals) vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | Tongji1 | 27/26/24/21 | 0.299 | 0.299 | 0.299 | 0.299 |
| (a) no correction | Tongji2 | 33/32/30/27 | 0.273 | 0.273 | 0.273 | 0.273 |
| (a) no correction | Tongji3 | 7/6/4/- | 0.222 | 0.222 | 0.222 | n/a |
| (i) bias correction | Tongji1 | 27/26/24/21 | 0.299 | 0.299 | 0.299 | 0.299 |
| (i) bias correction | Tongji2 | 33/32/30/27 | 0.273 | 0.273 | 0.273 | 0.273 |
| (i) bias correction | Tongji3 | 7/6/4/- | 0.222 | 0.222 | 0.222 | n/a |
| (iii) honest recal. [primary] | Tongji1 | 27/26/24/21 | 0.339 | 0.363 | 0.394 | 0.326 |
| (iii) honest recal. [primary] | Tongji2 | 33/32/30/27 | 0.299 | 0.299 | 0.226 | 0.232 |
| (iii) honest recal. [primary] | Tongji3 | 7/6/4/- | 0.222 | 0.222 | 0.222 | n/a |
| (iv) batch-effect conformal | Tongji1 | 27/26/24/21 | 0.540 | 0.506 | 0.471 | 0.446 |
| (iv) batch-effect conformal | Tongji2 | 33/32/30/27 | 0.951 | 0.877 | 0.802 | 0.749 |
| (iv) batch-effect conformal | Tongji3 | 7/6/4/- | 0.714 | 0.659 | 0.603 | n/a |

#### Tongji: Mean Winkler score (log10, finite intervals) vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | Tongji1 | 27/26/24/21 | 0.762 | 0.761 | 0.763 | 0.762 |
| (a) no correction | Tongji2 | 33/32/30/27 | 0.356 | 0.356 | 0.357 | 0.354 |
| (a) no correction | Tongji3 | 7/6/4/- | 2.096 | 2.113 | 2.099 | n/a |
| (i) bias correction | Tongji1 | 27/26/24/21 | 0.663 | 0.693 | 0.558 | 0.530 |
| (i) bias correction | Tongji2 | 33/32/30/27 | 0.367 | 0.360 | 0.342 | 0.352 |
| (i) bias correction | Tongji3 | 7/6/4/- | 0.222 | 0.222 | 0.222 | n/a |
| (iii) honest recal. [primary] | Tongji1 | 27/26/24/21 | 0.642 | 0.640 | 0.500 | 0.452 |
| (iii) honest recal. [primary] | Tongji2 | 33/32/30/27 | 0.361 | 0.364 | 0.330 | 0.346 |
| (iii) honest recal. [primary] | Tongji3 | 7/6/4/- | 0.222 | 0.222 | 0.222 | n/a |
| (iv) batch-effect conformal | Tongji1 | 27/26/24/21 | 0.542 | 0.514 | 0.471 | 0.446 |
| (iv) batch-effect conformal | Tongji2 | 33/32/30/27 | 0.951 | 0.877 | 0.802 | 0.749 |
| (iv) batch-effect conformal | Tongji3 | 7/6/4/- | 0.714 | 0.659 | 0.603 | n/a |
## ZN-coin

Kept cells 95; features (7): Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6. dQ features dropped: Qdlin usable in 0/95 kept cells (< 90%) T_max dropped: NaN for every kept cell T_mean dropped: NaN for every kept cell T_min dropped: NaN for every kept cell

Groups: package1 73, package2 12, package3 10 (kept cells).

| held-out group | n group | training range (cycles) | in-range pool n | out-of-range n | n eval at k=5 |
|---|---|---|---|---|---|
| package1 | 73 | 106-742 | 50 | 23 | 45 |
| package2 | 12 | 102-1460 | 12 | 0 | 7 |
| package3 | 10 | 102-1460 | 10 | 0 | 5 |

### Gate, ZN-coin (method (iii), k = 5)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. mean in-range coverage over 3 groups | 0.85-0.95 | **0.920** (package1 0.936, package2 0.836, package3 0.988) | yes |
| 2. every group | >= 0.80 | min **0.836** | yes |
| 3. width (iii) / width (a) | <= 1.3 | **n/a** (n/a / n/a; infinite intervals: (a) 100, (iii) 0 of 300 runs) | no |
| (a) fails: some group < 0.80 | required for overall | (package1 1.000, package2 0.796, package3 0.986) | yes |

**ZN-coin gate: FAIL**; (a) fails: yes


#### ZN-coin: Coverage [10th-90th pct] vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | package1 | 48/47/45/42 | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) |
| (a) no correction | package2 | 10/9/7/4 | 0.833 [0.70-0.90] | 0.834 [0.67-1.00] | 0.796 [0.57-0.87] | 0.830 [0.50-1.00] |
| (a) no correction | package3 | 8/7/5/- | 0.985 [0.88-1.00] | 0.983 [0.86-1.00] | 0.986 [1.00-1.00] | n/a |
| (i) bias correction | package1 | 48/47/45/42 | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) | 1.000 [1.00-1.00] (100 inf) |
| (i) bias correction | package2 | 10/9/7/4 | 0.808 [0.60-0.90] | 0.844 [0.78-0.89] | 0.816 [0.71-0.86] | 0.850 [0.75-1.00] |
| (i) bias correction | package3 | 8/7/5/- | 0.965 [0.88-1.00] | 0.973 [0.86-1.00] | 0.984 [1.00-1.00] | n/a |
| (iii) honest recal. [primary] | package1 | 48/47/45/42 | 1.000 [1.00-1.00] (100 inf) | 0.924 [0.74-1.00] | 0.936 [0.80-1.00] | 0.944 [0.79-1.00] |
| (iii) honest recal. [primary] | package2 | 10/9/7/4 | 0.845 [0.80-0.90] | 0.868 [0.78-1.00] | 0.836 [0.71-1.00] | 0.858 [0.75-1.00] |
| (iii) honest recal. [primary] | package3 | 8/7/5/- | 0.970 [0.88-1.00] | 0.973 [0.86-1.00] | 0.988 [1.00-1.00] | n/a |
| (iv) batch-effect conformal | package1 | 48/47/45/42 | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] |
| (iv) batch-effect conformal | package2 | 10/9/7/4 | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] |
| (iv) batch-effect conformal | package3 | 8/7/5/- | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | 1.000 [1.00-1.00] | n/a |

#### ZN-coin: Mean width (log10, finite intervals) vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | package1 | 48/47/45/42 | n/a | n/a | n/a | n/a |
| (a) no correction | package2 | 10/9/7/4 | 0.838 | 0.838 | 0.838 | 0.838 |
| (a) no correction | package3 | 8/7/5/- | 0.791 | 0.791 | 0.791 | n/a |
| (i) bias correction | package1 | 48/47/45/42 | n/a | n/a | n/a | n/a |
| (i) bias correction | package2 | 10/9/7/4 | 0.838 | 0.838 | 0.838 | 0.838 |
| (i) bias correction | package3 | 8/7/5/- | 0.791 | 0.791 | 0.791 | n/a |
| (iii) honest recal. [primary] | package1 | 48/47/45/42 | n/a | 0.664 | 0.657 | 0.667 |
| (iii) honest recal. [primary] | package2 | 10/9/7/4 | 0.939 | 0.944 | 0.916 | 0.882 |
| (iii) honest recal. [primary] | package3 | 8/7/5/- | 0.798 | 0.794 | 0.799 | n/a |
| (iv) batch-effect conformal | package1 | 48/47/45/42 | 1.618 | 1.504 | 1.390 | 1.308 |
| (iv) batch-effect conformal | package2 | 10/9/7/4 | 2.054 | 1.903 | 1.753 | 1.644 |
| (iv) batch-effect conformal | package3 | 8/7/5/- | 1.977 | 1.829 | 1.680 | n/a |

#### ZN-coin: Mean Winkler score (log10, finite intervals) vs k

| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|
| (a) no correction | package1 | 48/47/45/42 | n/a | n/a | n/a | n/a |
| (a) no correction | package2 | 10/9/7/4 | 1.186 | 1.184 | 1.268 | 1.200 |
| (a) no correction | package3 | 8/7/5/- | 0.795 | 0.796 | 0.795 | n/a |
| (i) bias correction | package1 | 48/47/45/42 | n/a | n/a | n/a | n/a |
| (i) bias correction | package2 | 10/9/7/4 | 1.468 | 1.359 | 1.416 | 1.265 |
| (i) bias correction | package3 | 8/7/5/- | 0.821 | 0.806 | 0.801 | n/a |
| (iii) honest recal. [primary] | package1 | 48/47/45/42 | n/a | 0.783 | 0.744 | 0.739 |
| (iii) honest recal. [primary] | package2 | 10/9/7/4 | 1.414 | 1.350 | 1.399 | 1.356 |
| (iii) honest recal. [primary] | package3 | 8/7/5/- | 0.828 | 0.809 | 0.808 | n/a |
| (iv) batch-effect conformal | package1 | 48/47/45/42 | 1.618 | 1.504 | 1.390 | 1.308 |
| (iv) batch-effect conformal | package2 | 10/9/7/4 | 2.054 | 1.903 | 1.753 | 1.644 |
| (iv) batch-effect conformal | package3 | 8/7/5/- | 1.977 | 1.829 | 1.680 | n/a |
