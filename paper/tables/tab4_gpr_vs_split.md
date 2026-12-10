**GPR vs split conformal (a), LightGBM, MATR batch held out (in-range cells)**

| held-out batch | n (in-range) | GPR coverage | GPR width | GPR signed err. | split conf. coverage | split conf. width | split conf. signed err. |
|---|---|---|---|---|---|---|---|
| b1 | 39 | 0.744 | 0.202 | -0.060 | 0.600 | 0.235 | -0.106 |
| b2 | 37 | 0.378 | 0.246 | +0.130 | 0.146 | 0.205 | +0.148 |
| b3 | 40 | 0.750 | 0.176 | -0.062 | 0.620 | 0.222 | -0.100 |
| b4 | 45 | 0.733 | 0.228 | +0.072 | 0.600 | 0.222 | +0.091 |

GPR: central 90% Gaussian interval (R2 secondary). Split conformal: R1 features; width = 2 x recorded mean half-width. Widths in log10; signed error = interval centre minus truth. GPR S1 coverage 0.898. Sources: results/r2/r2_report.md, results/r1/r1_inrange.csv.
