**Coverage, width and Winkler score of each interval method with k = 5 labelled cells from the held-out group, on MATR and the three confirmation datasets.**

| dataset | method | mean coverage (finite groups) | min group (finite) | groups with infinite intervals | mean width (log10) | mean Winkler | infinite intervals |
|---|---|---|---|---|---|---|---|
| MATR (dev.) | (a) no correction | 0.492 | 0.146 (b2) | none | 0.221 | 0.830 | 0/400 |
| MATR (dev.) | (i) bias correction | 0.853 | 0.750 (b3) | none | 0.221 | 0.341 | 0/400 |
| MATR (dev.) | (ii) in-sample recal. | 0.872 | 0.786 (b3) | none | 0.229 | 0.331 | 0/400 |
| MATR (dev.) | (iii) honest recal. | 0.887 | 0.806 (b3) | none | 0.237 | 0.325 | 0/400 |
| MATR (dev.) | (iv) batch-effect conformal | 0.982 | 0.958 (b1) | none | 0.356 | 0.364 | 0/400 |
| MATR (dev.) | (v) weighted split conformal | 0.959† | 0.913 (b1)† | b1 83%, b2 100%, b3 76%, b4 94% of cells | ∞ | ∞ | 710/805 cells (88%) |
| MATR (dev.) | (vi) refit | 0.821 | 0.734 (b4) | none | 0.218 | 0.389 | 0/400 |
| MATR (dev.) | (vi-w) refit, weight 5 | 0.828 | 0.720 (b4) | none | 0.217 | 0.377 | 0/400 |
| SNL | (a) no correction | ∞ (all groups) | ∞ | 25C ∞, 35C ∞ | ∞ | ∞ | 200/200 |
| SNL | (i) bias correction | ∞ (all groups) | ∞ | 25C ∞, 35C ∞ | ∞ | ∞ | 200/200 |
| SNL | (iii) honest recal. | 0.884 | 0.876 (25C) | none | 0.846 | 1.117 | 0/200 |
| SNL | (iv) batch-effect conformal | 1.000 | 1.000 (25C) | none | 2.040 | 2.040 | 0/200 |
| Tongji | (a) no correction | 0.599 | 0.128 (Tongji3) | none | 0.264 | 1.073 | 0/300 |
| Tongji | (i) bias correction | 0.889 | 0.742 (Tongji1) | none | 0.264 | 0.374 | 0/300 |
| Tongji | (iii) honest recal. | 0.930 | 0.894 (Tongji1) | none | 0.281 | 0.351 | 0/300 |
| Tongji | (iv) batch-effect conformal | 1.000 | 0.999 (Tongji1) | none | 0.625 | 0.625 | 0/300 |
| ZN-coin | (a) no correction | 0.891 | 0.796 (package2) | package1 ∞ | ∞ | ∞ | 100/300 |
| ZN-coin | (i) bias correction | 0.900 | 0.816 (package2) | package1 ∞ | ∞ | ∞ | 100/300 |
| ZN-coin | (iii) honest recal. | 0.920 | 0.836 (package2) | none | 0.791 | 0.984 | 0/300 |
| ZN-coin | (iv) batch-effect conformal | 1.000 | 1.000 (package1) | none | 1.608 | 1.608 | 0/300 |

Coverage means and minima are unweighted over held-out groups whose intervals are finite; groups whose intervals are infinite in every run (calibration n < 9) are shown as ∞ and excluded. 6 group-method entries were excluded in total: SNL (a) and (i) 2 of 2 groups each, ZN-coin (a) and (i) 1 of 3 groups each (package1); none in MATR or Tongji. Width and Winkler are ∞ when any group is infinite. (ii) was not run in the confirmatory protocol. (v), (vi) and (vi-w) were added in R4 on the same draws as R3. †(v) gives infinite intervals for individual cells; these are counted as covering, and its width and Winkler score are therefore infinite. Over finite intervals only, its coverage is 0.485 (b1), 0.833 (b3), 0.429 (b4), with no finite interval in b2. (v) uses no labelled cells, so it is evaluated on all in-range cells of the held-out batch, with 5 runs per batch.
