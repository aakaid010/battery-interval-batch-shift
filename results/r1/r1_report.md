# Amendment R1 results (pre-registered in docs/amendment_r1.md)

R1: IR2 and IR100_minus_IR2 dropped for all cells (12 features). R2: S2 coverage also on held-out cells whose cycle life lies in the training range.

## R1 gate (method (a) split conformal, LightGBM)

| criterion | threshold | observed | met |
|---|---|---|---|
| 1. S1 mean pooled coverage under R1 (50 runs) | 0.87-0.93 | **0.896** (sd 0.068, range 0.745-1.000) | yes |
| 2. S2 held-out b1: in-range coverage (in-range n / batch n) | < 0.80 with n >= 15 | **0.600** (n = 39 / 41; training range 144-1924 cycles) | yes |
| 2. S2 held-out b2: in-range coverage (in-range n / batch n) | < 0.80 with n >= 15 | **0.146** (n = 37 / 43; training range 440-2228 cycles) | yes |
| 2. S2 held-out b3: in-range coverage (in-range n / batch n) | < 0.80 with n >= 15 | **0.620** (n = 40 / 40; training range 144-2228 cycles) | yes |
| 2. S2 held-out b4: in-range coverage (in-range n / batch n) | < 0.80 with n >= 15 | **0.600** (n = 45 / 45; training range 144-2228 cycles) | yes |

Criterion 2 needs at least one 'yes' row: 4 batch(es) qualify (b1, b2, b3, b4).

### **R1 GATE: PASS**

PASS = the batch-shift failure is not just label extrapolation or the b4 data bug; FAIL = it mostly was.

## Secondary: S2 coverage by subset and bias (mean over 5 seeds)

Signed error = interval midpoint - true log10 life (> 0 = life over-predicted). 'miss above/below' = share of misses with the true value above/below the interval.

| method | held-out | subset | n cells | coverage [seed min-max] | signed error log10 | miss above / below | half-width log10 |
|---|---|---|---|---|---|---|---|
| (a) split conformal, LightGBM | b1 | all | 41 | 0.571 [0.341-0.780] | -0.109 | 1.000 / 0.000 | 0.118 |
| (a) split conformal, LightGBM | b1 | in_range | 39 | 0.600 [0.359-0.821] | -0.106 | 1.000 / 0.000 | 0.118 |
| (a) split conformal, LightGBM | b1 | out_of_range | 2 | 0.000 [0.000-0.000] | -0.180 | 1.000 / 0.000 | 0.118 |
| (a) split conformal, LightGBM | b2 | all | 43 | 0.126 [0.000-0.279] | +0.174 | 0.000 / 1.000 | 0.102 |
| (a) split conformal, LightGBM | b2 | in_range | 37 | 0.146 [0.000-0.324] | +0.148 | 0.000 / 1.000 | 0.102 |
| (a) split conformal, LightGBM | b2 | out_of_range | 6 | 0.000 [0.000-0.000] | +0.332 | 0.000 / 1.000 | 0.102 |
| (a) split conformal, LightGBM | b3 | all | 40 | 0.620 [0.475-0.800] | -0.100 | 1.000 / 0.000 | 0.111 |
| (a) split conformal, LightGBM | b3 | in_range | 40 | 0.620 [0.475-0.800] | -0.100 | 1.000 / 0.000 | 0.111 |
| (a) split conformal, LightGBM | b3 | out_of_range | 0 | n/a | | | |
| (a) split conformal, LightGBM | b4 | all | 45 | 0.600 [0.444-0.867] | +0.091 | 0.011 / 0.989 | 0.111 |
| (a) split conformal, LightGBM | b4 | in_range | 45 | 0.600 [0.444-0.867] | +0.091 | 0.011 / 0.989 | 0.111 |
| (a) split conformal, LightGBM | b4 | out_of_range | 0 | n/a | | | |
| (a) split conformal, elastic net | b1 | all | 41 | 0.702 [0.659-0.756] | -0.069 | 1.000 / 0.000 | 0.094 |
| (a) split conformal, elastic net | b1 | in_range | 39 | 0.728 [0.667-0.795] | -0.066 | 1.000 / 0.000 | 0.094 |
| (a) split conformal, elastic net | b1 | out_of_range | 2 | 0.200 [0.000-0.500] | -0.138 | 1.000 / 0.000 | 0.094 |
| (a) split conformal, elastic net | b2 | all | 43 | 0.377 [0.256-0.512] | +0.104 | 0.022 / 0.978 | 0.085 |
| (a) split conformal, elastic net | b2 | in_range | 37 | 0.368 [0.270-0.514] | +0.090 | 0.026 / 0.974 | 0.085 |
| (a) split conformal, elastic net | b2 | out_of_range | 6 | 0.433 [0.167-0.500] | +0.190 | 0.000 / 1.000 | 0.085 |
| (a) split conformal, elastic net | b3 | all | 40 | 0.840 [0.800-0.900] | -0.056 | 1.000 / 0.000 | 0.108 |
| (a) split conformal, elastic net | b3 | in_range | 40 | 0.840 [0.800-0.900] | -0.056 | 1.000 / 0.000 | 0.108 |
| (a) split conformal, elastic net | b3 | out_of_range | 0 | n/a | | | |
| (a) split conformal, elastic net | b4 | all | 45 | 0.591 [0.444-0.711] | +0.097 | 0.000 / 1.000 | 0.105 |
| (a) split conformal, elastic net | b4 | in_range | 45 | 0.591 [0.444-0.711] | +0.097 | 0.000 / 1.000 | 0.105 |
| (a) split conformal, elastic net | b4 | out_of_range | 0 | n/a | | | |
| (b) CQR, LightGBM quantiles | b1 | all | 41 | 0.405 [0.220-0.805] | -0.131 | 1.000 / 0.000 | 0.116 |
| (b) CQR, LightGBM quantiles | b1 | in_range | 39 | 0.426 [0.231-0.846] | -0.122 | 1.000 / 0.000 | 0.111 |
| (b) CQR, LightGBM quantiles | b1 | out_of_range | 2 | 0.000 [0.000-0.000] | -0.307 | 1.000 / 0.000 | 0.204 |
| (b) CQR, LightGBM quantiles | b2 | all | 43 | 0.079 [0.047-0.116] | +0.194 | 0.000 / 1.000 | 0.112 |
| (b) CQR, LightGBM quantiles | b2 | in_range | 37 | 0.092 [0.054-0.135] | +0.169 | 0.000 / 1.000 | 0.111 |
| (b) CQR, LightGBM quantiles | b2 | out_of_range | 6 | 0.000 [0.000-0.000] | +0.349 | 0.000 / 1.000 | 0.120 |
| (b) CQR, LightGBM quantiles | b3 | all | 40 | 0.580 [0.525-0.650] | -0.099 | 1.000 / 0.000 | 0.108 |
| (b) CQR, LightGBM quantiles | b3 | in_range | 40 | 0.580 [0.525-0.650] | -0.099 | 1.000 / 0.000 | 0.108 |
| (b) CQR, LightGBM quantiles | b3 | out_of_range | 0 | n/a | | | |
| (b) CQR, LightGBM quantiles | b4 | all | 45 | 0.858 [0.622-0.978] | +0.084 | 0.000 / 1.000 | 0.158 |
| (b) CQR, LightGBM quantiles | b4 | in_range | 45 | 0.858 [0.622-0.978] | +0.084 | 0.000 / 1.000 | 0.158 |
| (b) CQR, LightGBM quantiles | b4 | out_of_range | 0 | n/a | | | |

## Secondary: R1 (no IR features) vs pilot, all subsets

Coverage is cell-weighted over runs (same definition as the pilot report); n = test cells per run.

| split | method | group | n | pilot coverage | R1 coverage | pilot width log10 | R1 width log10 |
|---|---|---|---|---|---|---|---|
| S1 | (a) split conformal, LightGBM | pooled:all | 51.0 | 0.903 | 0.896 | 0.227 | 0.228 |
| S1 | (a) split conformal, LightGBM | batch:b1 | 11.0 | 0.942 | 0.938 | 0.227 | 0.228 |
| S1 | (a) split conformal, LightGBM | batch:b2 | 12.6 | 0.911 | 0.910 | 0.227 | 0.228 |
| S1 | (a) split conformal, LightGBM | batch:b3 | 12.7 | 0.901 | 0.899 | 0.227 | 0.228 |
| S1 | (a) split conformal, LightGBM | batch:b4 | 14.7 | 0.868 | 0.850 | 0.227 | 0.228 |
| S1 | (a) split conformal, elastic net | pooled:all | 51.0 | 0.897 | 0.890 | 0.204 | 0.210 |
| S1 | (a) split conformal, elastic net | batch:b1 | 11.0 | 0.862 | 0.895 | 0.204 | 0.210 |
| S1 | (a) split conformal, elastic net | batch:b2 | 12.6 | 0.887 | 0.865 | 0.204 | 0.210 |
| S1 | (a) split conformal, elastic net | batch:b3 | 12.7 | 0.893 | 0.901 | 0.204 | 0.210 |
| S1 | (a) split conformal, elastic net | batch:b4 | 14.7 | 0.935 | 0.898 | 0.204 | 0.210 |
| S1 | (b) CQR, LightGBM quantiles | pooled:all | 51.0 | 0.899 | 0.897 | 0.236 | 0.241 |
| S1 | (b) CQR, LightGBM quantiles | batch:b1 | 11.0 | 0.891 | 0.909 | 0.220 | 0.230 |
| S1 | (b) CQR, LightGBM quantiles | batch:b2 | 12.6 | 0.906 | 0.902 | 0.267 | 0.256 |
| S1 | (b) CQR, LightGBM quantiles | batch:b3 | 12.7 | 0.934 | 0.937 | 0.228 | 0.248 |
| S1 | (b) CQR, LightGBM quantiles | batch:b4 | 14.7 | 0.869 | 0.850 | 0.231 | 0.233 |
| S1 | (c) Mondrian, LightGBM | pooled:all | 51.0 | 0.967 | 0.969 | 0.280 | 0.285 |
| S1 | (c) Mondrian, LightGBM | batch:b1 | 11.0 | 0.980 | 0.976 | 0.276 | 0.262 |
| S1 | (c) Mondrian, LightGBM | batch:b2 | 12.6 | 0.975 | 0.976 | 0.399 | 0.408 |
| S1 | (c) Mondrian, LightGBM | batch:b3 | 12.7 | 0.967 | 0.964 | 0.265 | 0.270 |
| S1 | (c) Mondrian, LightGBM | batch:b4 | 14.7 | 0.952 | 0.962 | 0.259 | 0.281 |
| S2 | (a) split conformal, LightGBM | pooled:all | 42.2 | 0.440 | 0.477 | 0.218 | 0.221 |
| S2 | (a) split conformal, LightGBM | heldout:b1 | 41.0 | 0.590 | 0.571 | 0.237 | 0.235 |
| S2 | (a) split conformal, LightGBM | heldout:b2 | 43.0 | 0.056 | 0.126 | 0.186 | 0.205 |
| S2 | (a) split conformal, LightGBM | heldout:b3 | 40.0 | 0.610 | 0.620 | 0.224 | 0.222 |
| S2 | (a) split conformal, LightGBM | heldout:b4 | 45.0 | 0.520 | 0.600 | 0.225 | 0.222 |
| S2 | (a) split conformal, elastic net | pooled:all | 42.2 | 0.538 | 0.622 | 0.195 | 0.196 |
| S2 | (a) split conformal, elastic net | heldout:b1 | 41.0 | 0.761 | 0.702 | 0.180 | 0.187 |
| S2 | (a) split conformal, elastic net | heldout:b2 | 43.0 | 0.377 | 0.377 | 0.172 | 0.170 |
| S2 | (a) split conformal, elastic net | heldout:b3 | 40.0 | 0.895 | 0.840 | 0.208 | 0.217 |
| S2 | (a) split conformal, elastic net | heldout:b4 | 45.0 | 0.173 | 0.591 | 0.221 | 0.210 |
| S2 | (b) CQR, LightGBM quantiles | pooled:all | 42.2 | 0.453 | 0.484 | 0.253 | 0.247 |
| S2 | (b) CQR, LightGBM quantiles | heldout:b1 | 41.0 | 0.444 | 0.405 | 0.228 | 0.231 |
| S2 | (b) CQR, LightGBM quantiles | heldout:b2 | 43.0 | 0.149 | 0.079 | 0.270 | 0.224 |
| S2 | (b) CQR, LightGBM quantiles | heldout:b3 | 40.0 | 0.520 | 0.580 | 0.216 | 0.217 |
| S2 | (b) CQR, LightGBM quantiles | heldout:b4 | 45.0 | 0.693 | 0.858 | 0.298 | 0.316 |
| S3 | (a) split conformal, LightGBM | pooled:all | 33.8 | 0.840 | 0.860 | 0.217 | 0.231 |
| S3 | (a) split conformal, LightGBM | heldout:cluster0 | 73.0 | 0.827 | 0.858 | 0.220 | 0.264 |
| S3 | (a) split conformal, LightGBM | heldout:cluster1 | 16.0 | 0.700 | 0.713 | 0.237 | 0.245 |
| S3 | (a) split conformal, LightGBM | heldout:cluster2 | 47.0 | 0.945 | 0.974 | 0.234 | 0.236 |
| S3 | (a) split conformal, LightGBM | heldout:cluster3 | 17.0 | 0.953 | 0.965 | 0.219 | 0.234 |
| S3 | (a) split conformal, LightGBM | heldout:cluster4 | 16.0 | 0.613 | 0.575 | 0.178 | 0.176 |
| S3 | (a) split conformal, elastic net | pooled:all | 33.8 | 0.892 | 0.870 | 0.219 | 0.225 |
| S3 | (a) split conformal, elastic net | heldout:cluster0 | 73.0 | 0.819 | 0.781 | 0.211 | 0.200 |
| S3 | (a) split conformal, elastic net | heldout:cluster1 | 16.0 | 1.000 | 1.000 | 0.222 | 0.244 |
| S3 | (a) split conformal, elastic net | heldout:cluster2 | 47.0 | 0.957 | 0.957 | 0.232 | 0.232 |
| S3 | (a) split conformal, elastic net | heldout:cluster3 | 17.0 | 0.941 | 0.976 | 0.219 | 0.234 |
| S3 | (a) split conformal, elastic net | heldout:cluster4 | 16.0 | 0.875 | 0.775 | 0.211 | 0.213 |
| S3 | (b) CQR, LightGBM quantiles | pooled:all | 33.8 | 0.844 | 0.830 | 0.242 | 0.234 |
| S3 | (b) CQR, LightGBM quantiles | heldout:cluster0 | 73.0 | 0.858 | 0.863 | 0.251 | 0.271 |
| S3 | (b) CQR, LightGBM quantiles | heldout:cluster1 | 16.0 | 0.775 | 0.625 | 0.219 | 0.192 |
| S3 | (b) CQR, LightGBM quantiles | heldout:cluster2 | 47.0 | 0.864 | 0.847 | 0.243 | 0.226 |
| S3 | (b) CQR, LightGBM quantiles | heldout:cluster3 | 17.0 | 0.906 | 0.929 | 0.215 | 0.219 |
| S3 | (b) CQR, LightGBM quantiles | heldout:cluster4 | 16.0 | 0.725 | 0.725 | 0.282 | 0.260 |
| S3 | (c) Mondrian, LightGBM | pooled:all | 33.8 | 0.937 | 0.948 | 0.239 | 0.246 |
| S3 | (c) Mondrian, LightGBM | heldout:cluster0 | 73.0 | 0.953 | 0.964 | 0.197 | 0.235 |
| S3 | (c) Mondrian, LightGBM | heldout:cluster1 | 16.0 | 0.838 | 0.875 | 0.301 | 0.324 |
| S3 | (c) Mondrian, LightGBM | heldout:cluster2 | 47.0 | 0.979 | 0.991 | 0.237 | 0.232 |
| S3 | (c) Mondrian, LightGBM | heldout:cluster3 | 17.0 | 0.929 | 0.918 | 0.235 | 0.228 |
| S3 | (c) Mondrian, LightGBM | heldout:cluster4 | 16.0 | 0.850 | 0.850 | 0.220 | 0.221 |
