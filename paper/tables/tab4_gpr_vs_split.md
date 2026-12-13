**Coverage, width and signed error of Gaussian-process (GPR) and split-conformal (a) intervals on the in-range cells of each held-out MATR batch.**

| Held-out batch | n | GPR coverage | GPR width | GPR signed err. | Split conf. coverage | Split conf. width | Split conf. signed err. |
|---|---|---|---|---|---|---|---|
| b1 | 39 | 0.744 | 0.202 | -0.060 | 0.600 | 0.235 | -0.106 |
| b2 | 37 | 0.378 | 0.246 | +0.130 | 0.146 | 0.205 | +0.148 |
| b3 | 40 | 0.750 | 0.176 | -0.062 | 0.620 | 0.222 | -0.100 |
| b4 | 45 | 0.733 | 0.228 | +0.072 | 0.600 | 0.222 | +0.091 |

In-range cells are held-out cells whose true life lies within the training range. Over all held-out cells, GPR coverage is 0.707 (b1), 0.349 (b2), 0.750 (b3) and 0.733 (b4), pooled 0.633; b3 and b4 have no out-of-range cells. GPR: central 90% Gaussian interval (R2 secondary analysis). Split conformal: LightGBM, R1 features; width = 2 x recorded mean half-width. Widths in log10 units; signed error = interval centre minus truth. GPR coverage under the random split S1 is 0.898. Batch: held-out MATR batch; n: in-range cells; Signed err.: signed error.
