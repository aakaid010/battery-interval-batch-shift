## Gate (method (a) split conformal, LightGBM)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. S1 mean pooled coverage (10 repeats x 5 seeds = 50 runs) | 0.87-0.93 | 0.903 (sd 0.066, range 0.765-1.000) | yes |
| 2. S2 worst-group coverage | < 0.80 | 0.056 (b2, n=43) | yes |
| 2. S3 worst-group coverage | < 0.80 | 0.613 (cluster4, n=16) | yes |

**GATE: PASS** (criterion 1 met; criterion 2 met)

## Summary by split and method

Coverage = mean over runs; worst group = min over groups of seed-averaged group coverage. Width = mean interval width in log10(cycles) (finite only); cycles = mean of per-run median width in cycles.

| split | model | method | pooled coverage | worst group (n) | mean width log10 | median width (cycles) | infinite intervals | cells n/a |
|---|---|---|---|---|---|---|---|---|
| S1 | lgbm | a_split | 0.903 | 0.871 (batch b4, ~14.7/run) | 0.227 | 415 | 0 | 0 |
| S1 | enet | a_split | 0.897 | 0.863 (batch b1, ~11.0/run) | 0.204 | 366 | 0 | 0 |
| S1 | lgbm_quantile | b_cqr | 0.899 | 0.870 (batch b4, ~14.7/run) | 0.236 | 378 | 0 | 0 |
| S1 | lgbm | c_mondrian_batch | 0.967 | 0.951 (batch b4, ~14.7/run) | 0.280 | 493 | 1909 | 0 |
| S1 | enet | c_mondrian_batch | 0.976 | 0.968 (batch b3, ~12.7/run) | 0.272 | 491 | 1909 | 0 |
| S2 | lgbm | a_split | 0.440 | 0.056 (b2, n=43) | 0.218 | 391 | 0 | 0 |
| S2 | enet | a_split | 0.538 | 0.173 (b4, n=45) | 0.195 | 427 | 0 | 0 |
| S2 | lgbm_quantile | b_cqr | 0.453 | 0.149 (b2, n=43) | 0.253 | 420 | 0 | 0 |
| S2 | lgbm | c_mondrian_batch | n/a | n/a | n/a | n/a | 0 | 845 |
| S2 | enet | c_mondrian_batch | n/a | n/a | n/a | n/a | 0 | 845 |
| S3 | lgbm | a_split | 0.840 | 0.613 (cluster4, n=16) | 0.217 | 372 | 0 | 0 |
| S3 | enet | a_split | 0.892 | 0.819 (cluster0, n=73) | 0.219 | 357 | 0 | 0 |
| S3 | lgbm_quantile | b_cqr | 0.844 | 0.725 (cluster4, n=16) | 0.242 | 401 | 0 | 0 |
| S3 | lgbm | c_mondrian_batch | 0.937 | 0.838 (cluster1, n=16) | 0.239 | 380 | 599 | 0 |
| S3 | enet | c_mondrian_batch | 0.969 | 0.863 (cluster4, n=16) | 0.214 | 319 | 599 | 0 |

## S2: per held-out group

Coverage is the mean over 5 seeds (min-max across seeds in brackets). Per-cell: mean per-cell coverage; cells<0.5 = cells covered in fewer than half of the seeds. p = one-sided binomial P(X <= k | n, 0.9) with k = round(mean coverage x n).

| group | model | method | n test | n cal | coverage [min-max] | mean width log10 | median width cycles | inf | per-cell mean | cells<0.5 | p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| b1 | lgbm | a_split | 41 | 32 | 0.590 [0.41-0.76] | 0.237 | 341 | 0 | 0.590 | 17 | 1.42e-07 |
| b2 | lgbm | a_split | 43 | 32 | 0.056 [0.00-0.12] | 0.186 | 302 | 0 | 0.056 | 41 | 7.35e-39 |
| b3 | lgbm | a_split | 40 | 32 | 0.610 [0.53-0.70] | 0.224 | 424 | 0 | 0.610 | 15 | 5.93e-07 |
| b4 | lgbm | a_split | 45 | 31 | 0.520 [0.38-0.89] | 0.225 | 499 | 0 | 0.520 | 22 | 4.1e-11 |
| b1 | enet | a_split | 41 | 32 | 0.761 [0.71-0.80] | 0.180 | 298 | 0 | 0.761 | 9 | 0.00611 |
| b2 | enet | a_split | 43 | 32 | 0.377 [0.21-0.70] | 0.172 | 244 | 0 | 0.377 | 29 | 5.24e-17 |
| b3 | enet | a_split | 40 | 32 | 0.895 [0.85-0.93] | 0.208 | 480 | 0 | 0.895 | 4 | 0.577 |
| b4 | enet | a_split | 45 | 31 | 0.173 [0.00-0.69] | 0.221 | 687 | 0 | 0.173 | 45 | 9.5e-30 |
| b1 | lgbm_quantile | b_cqr | 41 | 32 | 0.444 [0.22-0.76] | 0.228 | 287 | 0 | 0.444 | 22 | 3.31e-13 |
| b2 | lgbm_quantile | b_cqr | 43 | 32 | 0.149 [0.05-0.40] | 0.270 | 451 | 0 | 0.149 | 38 | 3.3e-31 |
| b3 | lgbm_quantile | b_cqr | 40 | 32 | 0.520 [0.40-0.60] | 0.216 | 344 | 0 | 0.520 | 19 | 1.62e-09 |
| b4 | lgbm_quantile | b_cqr | 45 | 31 | 0.693 [0.51-1.00] | 0.298 | 599 | 0 | 0.693 | 14 | 8.2e-05 |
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
| cluster0 | lgbm | a_split | 73 | 24 | 0.827 [0.79-0.88] | 0.220 | 426 | 0 | 0.827 | 10 | 0.0281 |
| cluster1 | lgbm | a_split | 16 | 38 | 0.700 [0.44-1.00] | 0.237 | 376 | 0 | 0.700 | 5 | 0.017 |
| cluster2 | lgbm | a_split | 47 | 30 | 0.945 [0.87-0.98] | 0.234 | 452 | 0 | 0.945 | 1 | 0.862 |
| cluster3 | lgbm | a_split | 17 | 38 | 0.953 [0.88-1.00] | 0.219 | 386 | 0 | 0.953 | 0 | 0.833 |
| cluster4 | lgbm | a_split | 16 | 38 | 0.613 [0.56-0.69] | 0.178 | 221 | 0 | 0.613 | 5 | 0.0033 |
| cluster0 | enet | a_split | 73 | 24 | 0.819 [0.64-0.96] | 0.211 | 409 | 0 | 0.819 | 10 | 0.0281 |
| cluster1 | enet | a_split | 16 | 38 | 1.000 [1.00-1.00] | 0.222 | 304 | 0 | 1.000 | 0 | 1 |
| cluster2 | enet | a_split | 47 | 30 | 0.957 [0.83-1.00] | 0.232 | 443 | 0 | 0.957 | 1 | 0.956 |
| cluster3 | enet | a_split | 17 | 38 | 0.941 [0.94-0.94] | 0.219 | 372 | 0 | 0.941 | 1 | 0.833 |
| cluster4 | enet | a_split | 16 | 38 | 0.875 [0.75-0.94] | 0.211 | 257 | 0 | 0.875 | 2 | 0.485 |
| cluster0 | lgbm_quantile | b_cqr | 73 | 24 | 0.858 [0.84-0.88] | 0.251 | 424 | 0 | 0.858 | 10 | 0.191 |
| cluster1 | lgbm_quantile | b_cqr | 16 | 38 | 0.775 [0.62-0.88] | 0.219 | 363 | 0 | 0.775 | 2 | 0.0684 |
| cluster2 | lgbm_quantile | b_cqr | 47 | 30 | 0.864 [0.77-0.96] | 0.243 | 411 | 0 | 0.864 | 6 | 0.329 |
| cluster3 | lgbm_quantile | b_cqr | 17 | 38 | 0.906 [0.88-0.94] | 0.215 | 376 | 0 | 0.906 | 2 | 0.518 |
| cluster4 | lgbm_quantile | b_cqr | 16 | 38 | 0.725 [0.62-0.81] | 0.282 | 431 | 0 | 0.725 | 5 | 0.0684 |
| cluster0 | lgbm | c_mondrian_batch | 73 | 24 | 0.953 [0.88-1.00] | 0.197 | 378 | 326 | 0.953 | 0 | 0.981 |
| cluster1 | lgbm | c_mondrian_batch | 16 | 38 | 0.838 [0.50-1.00] | 0.301 | 454 | 34 | 0.838 | 1 | 0.211 |
| cluster2 | lgbm | c_mondrian_batch | 47 | 30 | 0.979 [0.96-1.00] | 0.237 | 297 | 183 | 0.979 | 1 | 0.993 |
| cluster3 | lgbm | c_mondrian_batch | 17 | 38 | 0.929 [0.82-1.00] | 0.235 | 431 | 24 | 0.929 | 0 | 0.833 |
| cluster4 | lgbm | c_mondrian_batch | 16 | 38 | 0.850 [0.69-1.00] | 0.220 | 354 | 32 | 0.850 | 3 | 0.485 |
| cluster0 | enet | c_mondrian_batch | 73 | 24 | 0.986 [0.95-1.00] | 0.289 | 593 | 326 | 0.986 | 0 | 1 |
| cluster1 | enet | c_mondrian_batch | 16 | 38 | 1.000 [1.00-1.00] | 0.200 | 247 | 34 | 1.000 | 0 | 1 |
| cluster2 | enet | c_mondrian_batch | 47 | 30 | 0.991 [0.96-1.00] | 0.230 | 322 | 183 | 0.991 | 0 | 1 |
| cluster3 | enet | c_mondrian_batch | 17 | 38 | 0.906 [0.82-0.94] | 0.168 | 270 | 24 | 0.906 | 2 | 0.518 |
| cluster4 | enet | c_mondrian_batch | 16 | 38 | 0.863 [0.56-1.00] | 0.209 | 257 | 32 | 0.863 | 1 | 0.485 |

## S1 (random split): coverage within groups of the random test set

Mean over 50 runs of within-group coverage; n = mean test cells of that group per run.

| group type | group | model | method | n/run | coverage | per-cell mean | cells<0.5 |
|---|---|---|---|---|---|---|---|
| batch | b1 | lgbm | a_split | 11.0 | 0.938 | 0.934 | 1 |
| batch | b2 | lgbm | a_split | 12.6 | 0.907 | 0.908 | 3 |
| batch | b3 | lgbm | a_split | 12.7 | 0.892 | 0.887 | 2 |
| batch | b4 | lgbm | a_split | 14.7 | 0.871 | 0.867 | 3 |
| pcluster | cluster0 | lgbm | a_split | 21.9 | 0.903 | 0.893 | 4 |
| pcluster | cluster1 | lgbm | a_split | 4.9 | 0.974 | 0.980 | 0 |
| pcluster | cluster2 | lgbm | a_split | 14.5 | 0.961 | 0.963 | 0 |
| pcluster | cluster3 | lgbm | a_split | 5.0 | 0.939 | 0.949 | 0 |
| pcluster | cluster4 | lgbm | a_split | 4.7 | 0.603 | 0.601 | 5 |
| batch | b1 | lgbm_quantile | b_cqr | 11.0 | 0.892 | 0.894 | 3 |
| batch | b2 | lgbm_quantile | b_cqr | 12.6 | 0.904 | 0.894 | 3 |
| batch | b3 | lgbm_quantile | b_cqr | 12.7 | 0.931 | 0.917 | 1 |
| batch | b4 | lgbm_quantile | b_cqr | 14.7 | 0.870 | 0.880 | 3 |
| pcluster | cluster0 | lgbm_quantile | b_cqr | 21.9 | 0.913 | 0.907 | 3 |
| pcluster | cluster1 | lgbm_quantile | b_cqr | 4.9 | 0.875 | 0.904 | 1 |
| pcluster | cluster2 | lgbm_quantile | b_cqr | 14.5 | 0.939 | 0.933 | 1 |
| pcluster | cluster3 | lgbm_quantile | b_cqr | 5.0 | 0.904 | 0.910 | 1 |
| pcluster | cluster4 | lgbm_quantile | b_cqr | 4.7 | 0.723 | 0.714 | 4 |
| batch | b1 | lgbm | c_mondrian_batch | 11.0 | 0.980 | 0.982 | 0 |
| batch | b2 | lgbm | c_mondrian_batch | 12.6 | 0.972 | 0.974 | 0 |
| batch | b3 | lgbm | c_mondrian_batch | 12.7 | 0.961 | 0.962 | 0 |
| batch | b4 | lgbm | c_mondrian_batch | 14.7 | 0.951 | 0.953 | 0 |
| pcluster | cluster0 | lgbm | c_mondrian_batch | 21.9 | 0.974 | 0.976 | 0 |
| pcluster | cluster1 | lgbm | c_mondrian_batch | 4.9 | 0.976 | 0.978 | 0 |
| pcluster | cluster2 | lgbm | c_mondrian_batch | 14.5 | 0.974 | 0.975 | 0 |
| pcluster | cluster3 | lgbm | c_mondrian_batch | 5.0 | 0.973 | 0.977 | 0 |
| pcluster | cluster4 | lgbm | c_mondrian_batch | 4.7 | 0.901 | 0.887 | 0 |
