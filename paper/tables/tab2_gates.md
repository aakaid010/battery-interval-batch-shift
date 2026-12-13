**Pre-registered gates of the pilot, rounds R1-R3, the confirmatory test and the R4 comparison, with the observed values and verdicts.**

| Round | Criterion | Threshold | Observed | Met | Verdict |
|---|---|---|---|---|---|
| Pilot | S1 mean pooled coverage | 0.87-0.93 | 0.903 | yes |  |
| Pilot | S2 or S3 worst group | < 0.80 | S2 0.056 (b2, n 43); S3 0.613 (cluster4, n 16) | yes |  |
| Pilot | verdict |  | both criteria met |  | PASS |
| R1 | S1 mean pooled coverage | 0.87-0.93 | 0.896 | yes |  |
| R1 | some batch in-range < 0.80, n >= 15 | < 0.80 | b1 0.600 (n 39), b2 0.146 (n 37), b3 0.620 (n 40), b4 0.600 (n 45) | yes (4/4) |  |
| R1 | verdict |  | both criteria met |  | PASS |
| R2 | (ii), k = 1: mean; min batch | >= 0.85; >= 0.75 | 0.803; 0.708 (b3) | no |  |
| R2 | (ii), k = 2: mean; min batch | >= 0.85; >= 0.75 | 0.828; 0.729 (b3) | no |  |
| R2 | (ii), k = 3: mean; min batch | >= 0.85; >= 0.75 | 0.854; 0.771 (b3) | yes |  |
| R2 | (ii), k = 5: mean; min batch | >= 0.85; >= 0.75 | 0.872; 0.786 (b3) | yes |  |
| R2 | verdict |  | criteria met at k = 3 and k = 5 (smallest k = 3) |  | PASS (not trusted: margin 0.004) |
| R3 | (iv), k = 1: mean; min batch | >= 0.85; >= 0.80 | 0.996; 0.989 (b3) | yes |  |
| R3 | (iv), k = 2: mean; min batch | >= 0.85; >= 0.80 | 0.985; 0.961 (b1) | yes |  |
| R3 | (iv), k = 3: mean; min batch | >= 0.85; >= 0.80 | 0.987; 0.974 (b1) | yes |  |
| R3 | (iv), k = 5: mean; min batch | >= 0.85; >= 0.80 | 0.982; 0.958 (b1) | yes |  |
| R3 | verdict |  | met at every k <= 5, by over-coverage |  | VOID (addendum: gate had no upper bound) |
| Conf. SNL | (iii) mean coverage, k = 5 | 0.85-0.95 | 0.884 | yes |  |
| Conf. SNL | (iii) every group | >= 0.80 | min 0.876 | yes |  |
| Conf. SNL | width (iii) / width (a) | <= 1.3 | ∞ (a) infinite | no |  |
| Conf. SNL | (a) fails: some group < 0.80 | required | 25C 1.000 (∞); 35C 1.000 (∞) | no |  |
| Conf. SNL | verdict |  | criteria met: 1, 2; not met: 3; (a) does not fail |  | gate FAIL |
| Conf. Tongji | (iii) mean coverage, k = 5 | 0.85-0.95 | 0.930 | yes |  |
| Conf. Tongji | (iii) every group | >= 0.80 | min 0.894 | yes |  |
| Conf. Tongji | width (iii) / width (a) | <= 1.3 | 1.061 | yes |  |
| Conf. Tongji | (a) fails: some group < 0.80 | required | Tongji1 0.757; Tongji2 0.912; Tongji3 0.128 | yes |  |
| Conf. Tongji | verdict |  | criteria met: 1, 2, 3; not met: none; (a) fails |  | gate PASS |
| Conf. ZN-coin | (iii) mean coverage, k = 5 | 0.85-0.95 | 0.920 | yes |  |
| Conf. ZN-coin | (iii) every group | >= 0.80 | min 0.836 | yes |  |
| Conf. ZN-coin | width (iii) / width (a) | <= 1.3 | ∞ (a) infinite | no |  |
| Conf. ZN-coin | (a) fails: some group < 0.80 | required | package1 1.000 (∞); package2 0.796; package3 0.986 | yes |  |
| Conf. ZN-coin | verdict |  | criteria met: 1, 2; not met: 3; (a) fails |  | gate FAIL |
| Conf. overall | gate + (a) fails in >= 2 of 3 datasets | >= 2 | 1 (Tongji) | no |  |
| Conf. overall | verdict |  |  |  | FAIL |
| R4 | criterion 1, reading A: worst-batch coverage, finite intervals only, k = 5 | (iii) highest of (iii), (v), (vi), (vi-w) | (iii) 0.806 (b3); (v) no finite interval in b2; (vi) 0.734 (b4); (vi-w) 0.721 (b4) | yes |  |
| R4 | criterion 2: mean Winkler among methods with mean coverage in [0.85, 0.95] | (iii) lowest | in band: (iii) only (0.887; Winkler 0.325); outside: (v) 0.959, (vi) 0.821, (vi-w) 0.828 | yes |  |
| R4 | verdict, reading A (pre-registered) |  | criteria 1 and 2 met |  | HOLDS |
| R4 | criterion 1, reading B: worst-batch coverage, infinite intervals count as covering | (iii) highest of (iii), (v), (vi), (vi-w) | (iii) 0.806 (b3); (v) 0.913 (b1); (vi) 0.734 (b4); (vi-w) 0.720 (b4) | no |  |
| R4 | verdict, reading B (not pre-registered) |  | criterion 1 not met; criterion 2 met |  | DOES NOT HOLD |

Verdict rows give each round's outcome; criterion rows show only whether that criterion was met. R2 and R3 gates required some k <= 5 to meet both criteria, so k rows marked no do not decide the verdict. Coverage of nominal 90% intervals. Pilot and R1: split conformal (a), LightGBM. R2 and R3 means are unweighted over the 4 held-out MATR batches, in-range cells. Confirmatory: leave-one-group-out, in-range cells, means over evaluable groups; ∞, interval infinite in all runs (calibration n < 9), counted as covered. R4: MATR, k = 5 ((v) uses no labels), means over the 4 held-out batches, in-range cells; reading A is the pre-registered rule, under which criterion 1 uses finite intervals only (pooled over each batch's runs); reading B, not pre-registered, counts infinite intervals as covering.
