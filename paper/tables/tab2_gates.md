**All pre-registered gates**

| round | criterion | threshold | observed | met | verdict |
|---|---|---|---|---|---|
| Pilot | S1 mean pooled coverage | 0.87-0.93 | 0.903 | yes | PASS |
| Pilot | S2 or S3 worst group | < 0.80 | S2 0.056 (b2, n 43); S3 0.613 (cluster4, n 16) | yes |  |
| R1 | S1 mean pooled coverage | 0.87-0.93 | 0.896 | yes | PASS |
| R1 | some batch in-range < 0.80, n >= 15 | < 0.80 | b1 0.600 (n 39), b2 0.146 (n 37), b3 0.620 (n 40), b4 0.600 (n 45) | yes (4/4) |  |
| R2 | (ii), k = 1: mean; min batch | >= 0.85; >= 0.75 | 0.803; 0.708 (b3) | no | PASS (not trusted) |
| R2 | (ii), k = 2: mean; min batch | >= 0.85; >= 0.75 | 0.828; 0.729 (b3) | no |  |
| R2 | (ii), k = 3: mean; min batch | >= 0.85; >= 0.75 | 0.854; 0.771 (b3) | yes |  |
| R2 | (ii), k = 5: mean; min batch | >= 0.85; >= 0.75 | 0.872; 0.786 (b3) | yes |  |
| R3 | (iv), k = 1: mean; min batch | >= 0.85; >= 0.80 | 0.996; 0.989 (b3) | yes | VOID (gate flaw: over-coverage) |
| R3 | (iv), k = 2: mean; min batch | >= 0.85; >= 0.80 | 0.985; 0.961 (b1) | yes |  |
| R3 | (iv), k = 3: mean; min batch | >= 0.85; >= 0.80 | 0.987; 0.974 (b1) | yes |  |
| R3 | (iv), k = 5: mean; min batch | >= 0.85; >= 0.80 | 0.982; 0.958 (b1) | yes |  |
| Conf. SNL | (iii) mean coverage, k = 5 | 0.85-0.95 | 0.884 | yes | FAIL |
| Conf. SNL | (iii) every group | >= 0.80 | min 0.876 | yes |  |
| Conf. SNL | width (iii) / width (a) | <= 1.3 | ∞ (a) infinite | no |  |
| Conf. SNL | (a) fails: some group < 0.80 | required | 25C 1.000 (∞); 35C 1.000 (∞) | no |  |
| Conf. Tongji | (iii) mean coverage, k = 5 | 0.85-0.95 | 0.930 | yes | PASS |
| Conf. Tongji | (iii) every group | >= 0.80 | min 0.894 | yes |  |
| Conf. Tongji | width (iii) / width (a) | <= 1.3 | 1.061 | yes |  |
| Conf. Tongji | (a) fails: some group < 0.80 | required | Tongji1 0.757; Tongji2 0.912; Tongji3 0.128 | yes |  |
| Conf. ZN-coin | (iii) mean coverage, k = 5 | 0.85-0.95 | 0.920 | yes | FAIL |
| Conf. ZN-coin | (iii) every group | >= 0.80 | min 0.836 | yes |  |
| Conf. ZN-coin | width (iii) / width (a) | <= 1.3 | ∞ (a) infinite | no |  |
| Conf. ZN-coin | (a) fails: some group < 0.80 | required | package1 1.000 (∞); package2 0.796; package3 0.986 | yes |  |
| Conf. overall | gate + (a) fails in >= 2 of 3 datasets | >= 2 | 1 (Tongji) | no | FAIL |

Coverage of nominal 90% intervals. Pilot/R1: split conformal (a), LightGBM. R2/R3 means are unweighted over the 4 held-out MATR batches, in-range cells. Confirmatory: leave-one-group-out, in-range cells, means over evaluable groups; ∞ = interval infinite in all runs (calibration n < 9), counted as covered. Sources: results/r1/r1_report.md, results/r1/r1_inrange.csv, results/r2/r2_summary.csv, results/r3/r3_summary.csv, results/conf/<dataset>/summary.csv.
