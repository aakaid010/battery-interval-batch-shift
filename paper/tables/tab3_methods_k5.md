**Method comparison at k = 5 labelled cells from the held-out group**

| dataset | method | mean coverage | min group | mean width (log10) | mean Winkler | infinite runs |
|---|---|---|---|---|---|---|
| MATR (dev.) | (a) no correction | 0.492 | 0.146 (b2) | 0.221 | 0.830 | 0/400 |
| MATR (dev.) | (i) bias correction | 0.853 | 0.750 (b3) | 0.221 | 0.341 | 0/400 |
| MATR (dev.) | (ii) in-sample recal. | 0.872 | 0.786 (b3) | 0.229 | 0.331 | 0/400 |
| MATR (dev.) | (iii) honest recal. | 0.887 | 0.806 (b3) | 0.237 | 0.325 | 0/400 |
| MATR (dev.) | (iv) batch-effect conformal | 0.982 | 0.958 (b1) | 0.356 | 0.364 | 0/400 |
| SNL | (a) no correction | 1.000 | 1.000 (25C) | ∞ | ∞ | 200/200 |
| SNL | (i) bias correction | 1.000 | 1.000 (25C) | ∞ | ∞ | 200/200 |
| SNL | (iii) honest recal. | 0.884 | 0.876 (25C) | 0.846 | 1.117 | 0/200 |
| SNL | (iv) batch-effect conformal | 1.000 | 1.000 (25C) | 2.040 | 2.040 | 0/200 |
| Tongji | (a) no correction | 0.599 | 0.128 (Tongji3) | 0.264 | 1.073 | 0/300 |
| Tongji | (i) bias correction | 0.889 | 0.742 (Tongji1) | 0.264 | 0.374 | 0/300 |
| Tongji | (iii) honest recal. | 0.930 | 0.894 (Tongji1) | 0.281 | 0.351 | 0/300 |
| Tongji | (iv) batch-effect conformal | 1.000 | 0.999 (Tongji1) | 0.625 | 0.625 | 0/300 |
| ZN-coin | (a) no correction | 0.927 | 0.796 (package2) | ∞ | ∞ | 100/300 |
| ZN-coin | (i) bias correction | 0.933 | 0.816 (package2) | ∞ | ∞ | 100/300 |
| ZN-coin | (iii) honest recal. | 0.920 | 0.836 (package2) | 0.791 | 0.984 | 0/300 |
| ZN-coin | (iv) batch-effect conformal | 1.000 | 1.000 (package1) | 1.608 | 1.608 | 0/300 |

Means unweighted over held-out groups (4 MATR batches; evaluable confirmatory groups). Infinite intervals count as covered; width and Winkler shown as ∞ when any group's intervals are infinite. (ii) was not run in the confirmatory protocol. Sources: results/r3/r3_summary.csv, results/r3/r3_runs.csv, results/conf/<dataset>/summary.csv.
