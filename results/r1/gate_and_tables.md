## Gate (method (a) split conformal, LightGBM)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. S1 mean pooled coverage (10 repeats x 5 seeds = 50 runs) | 0.87-0.93 | 0.896 (sd 0.068, range 0.745-1.000) | yes |
| 2. S2 worst-group coverage | < 0.80 | 0.126 (b2, n=43) | yes |
| 2. S3 worst-group coverage | < 0.80 | 0.575 (cluster4, n=16) | yes |

**GATE: PASS** (criterion 1 met; criterion 2 met)

## Summary by split and method

Coverage = mean over runs; worst group = min over groups of seed-averaged group coverage. Width = mean interval width in log10(cycles) (finite only); cycles = mean of per-run median width in cycles.

| split | model | method | pooled coverage | worst group (n) | mean width log10 | median width (cycles) | infinite intervals | cells n/a |
|---|---|---|---|---|---|---|---|---|
| S1 | lgbm | a_split | 0.896 | 0.855 (batch b4, ~14.7/run) | 0.228 | 415 | 0 | 0 |
| S1 | enet | a_split | 0.890 | 0.864 (batch b2, ~12.6/run) | 0.210 | 384 | 0 | 0 |
| S1 | lgbm_quantile | b_cqr | 0.897 | 0.853 (batch b4, ~14.7/run) | 0.241 | 384 | 0 | 0 |
| S1 | lgbm | c_mondrian_batch | 0.969 | 0.957 (batch b3, ~12.7/run) | 0.285 | 499 | 1909 | 0 |
| S1 | enet | c_mondrian_batch | 0.973 | 0.952 (batch b1, ~11.0/run) | 0.291 | 523 | 1909 | 0 |
| S2 | lgbm | a_split | 0.477 | 0.126 (b2, n=43) | 0.221 | 389 | 0 | 0 |
| S2 | enet | a_split | 0.622 | 0.377 (b2, n=43) | 0.196 | 365 | 0 | 0 |
| S2 | lgbm_quantile | b_cqr | 0.484 | 0.079 (b2, n=43) | 0.247 | 403 | 0 | 0 |
| S2 | lgbm | c_mondrian_batch | n/a | n/a | n/a | n/a | 0 | 845 |
| S2 | enet | c_mondrian_batch | n/a | n/a | n/a | n/a | 0 | 845 |
| S3 | lgbm | a_split | 0.860 | 0.575 (cluster4, n=16) | 0.231 | 394 | 0 | 0 |
| S3 | enet | a_split | 0.870 | 0.775 (cluster4, n=16) | 0.225 | 368 | 0 | 0 |
| S3 | lgbm_quantile | b_cqr | 0.830 | 0.625 (cluster1, n=16) | 0.234 | 387 | 0 | 0 |
| S3 | lgbm | c_mondrian_batch | 0.948 | 0.850 (cluster4, n=16) | 0.246 | 396 | 599 | 0 |
| S3 | enet | c_mondrian_batch | 0.973 | 0.850 (cluster4, n=16) | 0.236 | 365 | 599 | 0 |

## S2: per held-out group

Coverage is the mean over 5 seeds (min-max across seeds in brackets). Per-cell: mean per-cell coverage; cells<0.5 = cells covered in fewer than half of the seeds. p = one-sided binomial P(X <= k | n, 0.9) with k = round(mean coverage x n).

| group | model | method | n test | n cal | coverage [min-max] | mean width log10 | median width cycles | inf | per-cell mean | cells<0.5 | p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| b1 | lgbm | a_split | 41 | 32 | 0.571 [0.34-0.78] | 0.235 | 333 | 0 | 0.571 | 18 | 2.07e-08 |
| b2 | lgbm | a_split | 43 | 32 | 0.126 [0.00-0.28] | 0.205 | 325 | 0 | 0.126 | 41 | 5.77e-33 |
| b3 | lgbm | a_split | 40 | 32 | 0.620 [0.47-0.80] | 0.222 | 418 | 0 | 0.620 | 15 | 3.48e-06 |
| b4 | lgbm | a_split | 45 | 31 | 0.600 [0.44-0.87] | 0.222 | 478 | 0 | 0.600 | 16 | 1.18e-07 |
| b1 | enet | a_split | 41 | 32 | 0.702 [0.66-0.76] | 0.187 | 308 | 0 | 0.702 | 14 | 0.00049 |
| b2 | enet | a_split | 43 | 32 | 0.377 [0.26-0.51] | 0.170 | 236 | 0 | 0.377 | 28 | 5.24e-17 |
| b3 | enet | a_split | 40 | 32 | 0.840 [0.80-0.90] | 0.217 | 440 | 0 | 0.840 | 7 | 0.206 |
| b4 | enet | a_split | 45 | 31 | 0.591 [0.44-0.71] | 0.210 | 476 | 0 | 0.591 | 17 | 1.18e-07 |
| b1 | lgbm_quantile | b_cqr | 41 | 32 | 0.405 [0.22-0.80] | 0.231 | 288 | 0 | 0.405 | 26 | 2.73e-14 |
| b2 | lgbm_quantile | b_cqr | 43 | 32 | 0.079 [0.05-0.12] | 0.224 | 379 | 0 | 0.079 | 40 | 9.07e-37 |
| b3 | lgbm_quantile | b_cqr | 40 | 32 | 0.580 [0.53-0.65] | 0.217 | 334 | 0 | 0.580 | 17 | 9.14e-08 |
| b4 | lgbm_quantile | b_cqr | 45 | 31 | 0.858 [0.62-0.98] | 0.316 | 611 | 0 | 0.858 | 3 | 0.292 |
| b1 | lgbm | c_mondrian_batch | 41 | 32 | n/a (batch unseen) | | | | | | |
| b2 | lgbm | c_mondrian_batch | 43 | 32 | n/a (batch unseen) | | | | | | |
| b3 | lgbm | c_mondrian_batch | 40 | 32 | n/a (batch unseen) | | | | | | |
| b4 | lgbm | c_mondrian_batch | 45 | 31 | n/a (batch unseen) | | | | | | |
| b1 | enet | c_mondrian_batch | 41 | 32 | n/a (batch unseen) | | | | | | |
| b2 | enet | c_mondrian_batch | 43 | 32 | n/a (batch unseen) | | | | | | |
| b3 | enet | c_mondrian_batch | 40 | 32 | n/a (batch unseen) | | | | | | |
| b4 | enet | c_mondrian_batch | 45 | 31 | n/a (batch unseen) | | | | | | |

## S3: per held-out group

Coverage is the mean over 5 seeds (min-max across seeds in brackets). Per-cell: mean per-cell coverage; cells<0.5 = cells covered in fewer than half of the seeds. p = one-sided binomial P(X <= k | n, 0.9) with k = round(mean coverage x n).

| group | model | method | n test | n cal | coverage [min-max] | mean width log10 | median width cycles | inf | per-cell mean | cells<0.5 | p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cluster0 | lgbm | a_split | 73 | 24 | 0.858 [0.81-0.88] | 0.264 | 496 | 0 | 0.858 | 9 | 0.191 |
| cluster1 | lgbm | a_split | 16 | 38 | 0.713 [0.44-1.00] | 0.245 | 396 | 0 | 0.713 | 5 | 0.017 |
| cluster2 | lgbm | a_split | 47 | 30 | 0.974 [0.91-1.00] | 0.236 | 447 | 0 | 0.974 | 0 | 0.993 |
| cluster3 | lgbm | a_split | 17 | 38 | 0.965 [0.94-1.00] | 0.234 | 421 | 0 | 0.965 | 0 | 0.833 |
| cluster4 | lgbm | a_split | 16 | 38 | 0.575 [0.50-0.69] | 0.176 | 209 | 0 | 0.575 | 6 | 0.000505 |
| cluster0 | enet | a_split | 73 | 24 | 0.781 [0.66-0.95] | 0.200 | 383 | 0 | 0.781 | 15 | 0.00203 |
| cluster1 | enet | a_split | 16 | 38 | 1.000 [1.00-1.00] | 0.244 | 342 | 0 | 1.000 | 0 | 1 |
| cluster2 | enet | a_split | 47 | 30 | 0.957 [0.83-1.00] | 0.232 | 440 | 0 | 0.957 | 0 | 0.956 |
| cluster3 | enet | a_split | 17 | 38 | 0.976 [0.94-1.00] | 0.234 | 423 | 0 | 0.976 | 0 | 1 |
| cluster4 | enet | a_split | 16 | 38 | 0.775 [0.56-0.88] | 0.213 | 253 | 0 | 0.775 | 3 | 0.0684 |
| cluster0 | lgbm_quantile | b_cqr | 73 | 24 | 0.863 [0.85-0.88] | 0.271 | 465 | 0 | 0.863 | 9 | 0.191 |
| cluster1 | lgbm_quantile | b_cqr | 16 | 38 | 0.625 [0.50-0.69] | 0.192 | 315 | 0 | 0.625 | 5 | 0.0033 |
| cluster2 | lgbm_quantile | b_cqr | 47 | 30 | 0.847 [0.74-0.94] | 0.226 | 385 | 0 | 0.847 | 6 | 0.186 |
| cluster3 | lgbm_quantile | b_cqr | 17 | 38 | 0.929 [0.88-0.94] | 0.219 | 387 | 0 | 0.929 | 1 | 0.833 |
| cluster4 | lgbm_quantile | b_cqr | 16 | 38 | 0.725 [0.69-0.81] | 0.260 | 384 | 0 | 0.725 | 5 | 0.0684 |
| cluster0 | lgbm | c_mondrian_batch | 73 | 24 | 0.964 [0.90-1.00] | 0.235 | 452 | 326 | 0.964 | 0 | 0.981 |
| cluster1 | lgbm | c_mondrian_batch | 16 | 38 | 0.875 [0.62-1.00] | 0.324 | 488 | 34 | 0.875 | 1 | 0.485 |
| cluster2 | lgbm | c_mondrian_batch | 47 | 30 | 0.991 [0.98-1.00] | 0.232 | 287 | 183 | 0.991 | 0 | 1 |
| cluster3 | lgbm | c_mondrian_batch | 17 | 38 | 0.918 [0.82-1.00] | 0.228 | 423 | 24 | 0.918 | 0 | 0.833 |
| cluster4 | lgbm | c_mondrian_batch | 16 | 38 | 0.850 [0.69-1.00] | 0.221 | 369 | 32 | 0.850 | 3 | 0.485 |
| cluster0 | enet | c_mondrian_batch | 73 | 24 | 0.984 [0.93-1.00] | 0.250 | 511 | 326 | 0.984 | 0 | 1 |
| cluster1 | enet | c_mondrian_batch | 16 | 38 | 1.000 [1.00-1.00] | 0.262 | 366 | 34 | 1.000 | 0 | 1 |
| cluster2 | enet | c_mondrian_batch | 47 | 30 | 0.991 [0.98-1.00] | 0.249 | 345 | 183 | 0.991 | 0 | 1 |
| cluster3 | enet | c_mondrian_batch | 17 | 38 | 0.965 [0.88-1.00] | 0.208 | 383 | 24 | 0.965 | 0 | 0.833 |
| cluster4 | enet | c_mondrian_batch | 16 | 38 | 0.850 [0.62-1.00] | 0.221 | 280 | 32 | 0.850 | 2 | 0.485 |

## S1 (random split): coverage within groups of the random test set

Mean over 50 runs of within-group coverage; n = mean test cells of that group per run.

| group type | group | model | method | n/run | coverage | per-cell mean | cells<0.5 |
|---|---|---|---|---|---|---|---|
| batch | b1 | lgbm | a_split | 11.0 | 0.936 | 0.933 | 1 |
| batch | b2 | lgbm | a_split | 12.6 | 0.908 | 0.910 | 3 |
| batch | b3 | lgbm | a_split | 12.7 | 0.890 | 0.892 | 3 |
| batch | b4 | lgbm | a_split | 14.7 | 0.855 | 0.852 | 2 |
| pcluster | cluster0 | lgbm | a_split | 21.9 | 0.905 | 0.900 | 4 |
| pcluster | cluster1 | lgbm | a_split | 4.9 | 0.966 | 0.968 | 0 |
| pcluster | cluster2 | lgbm | a_split | 14.5 | 0.953 | 0.956 | 0 |
| pcluster | cluster3 | lgbm | a_split | 5.0 | 0.908 | 0.922 | 0 |
| pcluster | cluster4 | lgbm | a_split | 4.7 | 0.581 | 0.608 | 5 |
| batch | b1 | lgbm_quantile | b_cqr | 11.0 | 0.908 | 0.911 | 2 |
| batch | b2 | lgbm_quantile | b_cqr | 12.6 | 0.899 | 0.893 | 3 |
| batch | b3 | lgbm_quantile | b_cqr | 12.7 | 0.936 | 0.916 | 1 |
| batch | b4 | lgbm_quantile | b_cqr | 14.7 | 0.853 | 0.859 | 5 |
| pcluster | cluster0 | lgbm_quantile | b_cqr | 21.9 | 0.904 | 0.903 | 4 |
| pcluster | cluster1 | lgbm_quantile | b_cqr | 4.9 | 0.883 | 0.900 | 1 |
| pcluster | cluster2 | lgbm_quantile | b_cqr | 14.5 | 0.942 | 0.929 | 1 |
| pcluster | cluster3 | lgbm_quantile | b_cqr | 5.0 | 0.892 | 0.904 | 1 |
| pcluster | cluster4 | lgbm_quantile | b_cqr | 4.7 | 0.728 | 0.732 | 4 |
| batch | b1 | lgbm | c_mondrian_batch | 11.0 | 0.975 | 0.979 | 0 |
| batch | b2 | lgbm | c_mondrian_batch | 12.6 | 0.974 | 0.975 | 0 |
| batch | b3 | lgbm | c_mondrian_batch | 12.7 | 0.957 | 0.961 | 0 |
| batch | b4 | lgbm | c_mondrian_batch | 14.7 | 0.962 | 0.961 | 0 |
| pcluster | cluster0 | lgbm | c_mondrian_batch | 21.9 | 0.977 | 0.979 | 0 |
| pcluster | cluster1 | lgbm | c_mondrian_batch | 4.9 | 0.981 | 0.981 | 0 |
| pcluster | cluster2 | lgbm | c_mondrian_batch | 14.5 | 0.975 | 0.976 | 0 |
| pcluster | cluster3 | lgbm | c_mondrian_batch | 5.0 | 0.971 | 0.975 | 0 |
| pcluster | cluster4 | lgbm | c_mondrian_batch | 4.7 | 0.896 | 0.884 | 0 |
