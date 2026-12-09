# Amendment R2 results (pre-registered in docs/amendment_r2.md)

S2 batch held out, R1 features, LightGBM + split conformal base; k labelled in-range cells from the held-out batch; evaluation on the remaining in-range cells. Means over 5 seeds x 20 draws = 100 runs per cell of the tables.

## R2 gate: method (ii) recalibration, k <= 5

| k | mean in-range coverage (4 batches) | min batch (which) | b1 | b2 | b3 | b4 | mean >= 0.85 | min >= 0.75 | k satisfies gate |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **0.803** | 0.708 (b3) | 0.792 | 0.968 | 0.708 | 0.744 | no | no | no |
| 2 | **0.828** | 0.729 (b3) | 0.803 | 0.983 | 0.729 | 0.799 | no | no | no |
| 3 | **0.854** | 0.771 (b3) | 0.825 | 0.983 | 0.771 | 0.838 | yes | yes | yes |
| 5 | **0.872** | 0.786 (b3) | 0.851 | 0.987 | 0.786 | 0.863 | yes | yes | yes |
| 8 (not eligible) | **0.856** | 0.783 (b3) | 0.845 | 0.977 | 0.783 | 0.821 | yes | yes | no |

### **R2 GATE: PASS** (smallest qualifying k = 3)

## Coverage vs k per held-out batch (mean [10th-90th percentile over 100 runs])

| method | held-out | n pool | k=1 | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|---|---|
| (0) no correction | b1 | 39 | 0.600 [0.37-0.82] | 0.601 [0.35-0.81] | 0.601 [0.36-0.81] | 0.602 [0.38-0.79] | 0.592 [0.35-0.81] |
| (0) no correction | b2 | 37 | 0.149 [0.00-0.33] | 0.146 [0.00-0.32] | 0.145 [0.00-0.32] | 0.146 [0.00-0.31] | 0.144 [0.00-0.31] |
| (0) no correction | b3 | 40 | 0.617 [0.46-0.79] | 0.620 [0.47-0.79] | 0.616 [0.49-0.78] | 0.620 [0.48-0.77] | 0.632 [0.47-0.81] |
| (0) no correction | b4 | 45 | 0.596 [0.43-0.86] | 0.602 [0.44-0.86] | 0.600 [0.45-0.86] | 0.602 [0.45-0.88] | 0.602 [0.46-0.86] |
| (i) bias correction | b1 | 39 | 0.792 [0.58-0.97] | 0.803 [0.67-0.95] | 0.819 [0.69-0.98] | 0.843 [0.71-0.97] | 0.856 [0.71-1.00] |
| (i) bias correction | b2 | 37 | 0.968 [0.92-1.00] | 0.983 [0.94-1.00] | 0.983 [0.94-1.00] | 0.987 [0.94-1.00] | 0.986 [0.93-1.00] |
| (i) bias correction | b3 | 40 | 0.708 [0.41-0.92] | 0.725 [0.42-0.95] | 0.746 [0.48-0.95] | 0.750 [0.49-0.94] | 0.772 [0.53-0.94] |
| (i) bias correction | b4 | 45 | 0.744 [0.48-0.98] | 0.796 [0.53-0.98] | 0.824 [0.62-1.00] | 0.832 [0.62-1.00] | 0.847 [0.67-1.00] |
| (ii) recalibration | b1 | 39 | 0.792 [0.58-0.97] | 0.803 [0.67-0.95] | 0.825 [0.69-0.98] | 0.851 [0.71-0.97] | 0.845 [0.74-0.97] |
| (ii) recalibration | b2 | 37 | 0.968 [0.92-1.00] | 0.983 [0.94-1.00] | 0.983 [0.94-1.00] | 0.987 [0.94-1.00] | 0.977 [0.93-1.00] |
| (ii) recalibration | b3 | 40 | 0.708 [0.41-0.92] | 0.729 [0.47-0.95] | 0.771 [0.54-0.95] | 0.786 [0.60-0.94] | 0.783 [0.62-0.94] |
| (ii) recalibration | b4 | 45 | 0.744 [0.48-0.98] | 0.799 [0.53-0.98] | 0.838 [0.62-1.00] | 0.863 [0.70-1.00] | 0.821 [0.67-0.95] |

Mean across the four batches:

| method | k=1 | k=2 | k=3 | k=5 | k=8 |
|---|---|---|---|---|---|
| (0) no correction | 0.490 | 0.492 | 0.490 | 0.492 | 0.492 |
| (i) bias correction | 0.803 | 0.827 | 0.843 | 0.853 | 0.865 |
| (ii) recalibration | 0.803 | 0.828 | 0.854 | 0.872 | 0.856 |

## Width, Winkler score and remaining bias (log10 units; mean over 100 runs)

| method | held-out | k | n eval | coverage | mean width | Winkler | signed error | share of runs where (ii) changed q |
|---|---|---|---|---|---|---|---|---|
| (0) no correction | b1 | 1 | 38 | 0.600 | 0.235 | 0.704 | -0.105 |  |
| (i) bias correction | b1 | 1 | 38 | 0.792 | 0.235 | 0.410 | +0.010 |  |
| (ii) recalibration | b1 | 1 | 38 | 0.792 | 0.235 | 0.410 | +0.010 | 0.00 |
| (0) no correction | b1 | 2 | 37 | 0.601 | 0.235 | 0.702 | -0.106 |  |
| (i) bias correction | b1 | 2 | 37 | 0.803 | 0.235 | 0.398 | -0.001 |  |
| (ii) recalibration | b1 | 2 | 37 | 0.803 | 0.235 | 0.398 | -0.001 | 0.00 |
| (0) no correction | b1 | 3 | 36 | 0.601 | 0.235 | 0.704 | -0.106 |  |
| (i) bias correction | b1 | 3 | 36 | 0.819 | 0.235 | 0.369 | -0.000 |  |
| (ii) recalibration | b1 | 3 | 36 | 0.825 | 0.238 | 0.366 | -0.000 | 0.12 |
| (0) no correction | b1 | 5 | 34 | 0.602 | 0.235 | 0.698 | -0.105 |  |
| (i) bias correction | b1 | 5 | 34 | 0.843 | 0.235 | 0.341 | +0.005 |  |
| (ii) recalibration | b1 | 5 | 34 | 0.851 | 0.240 | 0.336 | +0.005 | 0.21 |
| (0) no correction | b1 | 8 | 31 | 0.592 | 0.235 | 0.712 | -0.107 |  |
| (i) bias correction | b1 | 8 | 31 | 0.856 | 0.235 | 0.324 | -0.005 |  |
| (ii) recalibration | b1 | 8 | 31 | 0.845 | 0.221 | 0.317 | -0.005 | 0.77 |
| (0) no correction | b2 | 1 | 36 | 0.149 | 0.205 | 1.193 | +0.148 |  |
| (i) bias correction | b2 | 1 | 36 | 0.968 | 0.205 | 0.219 | -0.017 |  |
| (ii) recalibration | b2 | 1 | 36 | 0.968 | 0.205 | 0.219 | -0.017 | 0.00 |
| (0) no correction | b2 | 2 | 35 | 0.146 | 0.205 | 1.202 | +0.148 |  |
| (i) bias correction | b2 | 2 | 35 | 0.983 | 0.205 | 0.210 | -0.000 |  |
| (ii) recalibration | b2 | 2 | 35 | 0.983 | 0.205 | 0.210 | -0.000 | 0.00 |
| (0) no correction | b2 | 3 | 34 | 0.145 | 0.205 | 1.201 | +0.148 |  |
| (i) bias correction | b2 | 3 | 34 | 0.983 | 0.205 | 0.209 | +0.000 |  |
| (ii) recalibration | b2 | 3 | 34 | 0.983 | 0.205 | 0.209 | +0.000 | 0.00 |
| (0) no correction | b2 | 5 | 32 | 0.146 | 0.205 | 1.202 | +0.148 |  |
| (i) bias correction | b2 | 5 | 32 | 0.987 | 0.205 | 0.208 | +0.000 |  |
| (ii) recalibration | b2 | 5 | 32 | 0.987 | 0.205 | 0.208 | +0.000 | 0.02 |
| (0) no correction | b2 | 8 | 29 | 0.144 | 0.205 | 1.208 | +0.149 |  |
| (i) bias correction | b2 | 8 | 29 | 0.986 | 0.205 | 0.209 | +0.002 |  |
| (ii) recalibration | b2 | 8 | 29 | 0.977 | 0.184 | 0.193 | +0.002 | 0.98 |
| (0) no correction | b3 | 1 | 39 | 0.617 | 0.222 | 0.802 | -0.101 |  |
| (i) bias correction | b3 | 1 | 39 | 0.708 | 0.222 | 0.608 | -0.023 |  |
| (ii) recalibration | b3 | 1 | 39 | 0.708 | 0.222 | 0.608 | -0.023 | 0.00 |
| (0) no correction | b3 | 2 | 38 | 0.620 | 0.222 | 0.799 | -0.100 |  |
| (i) bias correction | b3 | 2 | 38 | 0.725 | 0.222 | 0.524 | -0.000 |  |
| (ii) recalibration | b3 | 2 | 38 | 0.729 | 0.223 | 0.519 | -0.000 | 0.07 |
| (0) no correction | b3 | 3 | 37 | 0.616 | 0.222 | 0.799 | -0.101 |  |
| (i) bias correction | b3 | 3 | 37 | 0.746 | 0.222 | 0.488 | -0.005 |  |
| (ii) recalibration | b3 | 3 | 37 | 0.771 | 0.230 | 0.474 | -0.005 | 0.26 |
| (0) no correction | b3 | 5 | 35 | 0.620 | 0.222 | 0.793 | -0.100 |  |
| (i) bias correction | b3 | 5 | 35 | 0.750 | 0.222 | 0.464 | +0.005 |  |
| (ii) recalibration | b3 | 5 | 35 | 0.786 | 0.236 | 0.443 | +0.005 | 0.44 |
| (0) no correction | b3 | 8 | 32 | 0.632 | 0.222 | 0.778 | -0.099 |  |
| (i) bias correction | b3 | 8 | 32 | 0.772 | 0.222 | 0.428 | +0.006 |  |
| (ii) recalibration | b3 | 8 | 32 | 0.783 | 0.217 | 0.413 | +0.006 | 0.67 |
| (0) no correction | b4 | 1 | 44 | 0.596 | 0.222 | 0.631 | +0.091 |  |
| (i) bias correction | b4 | 1 | 44 | 0.744 | 0.222 | 0.482 | +0.017 |  |
| (ii) recalibration | b4 | 1 | 44 | 0.744 | 0.222 | 0.482 | +0.017 | 0.00 |
| (0) no correction | b4 | 2 | 43 | 0.602 | 0.222 | 0.626 | +0.090 |  |
| (i) bias correction | b4 | 2 | 43 | 0.796 | 0.222 | 0.398 | -0.011 |  |
| (ii) recalibration | b4 | 2 | 43 | 0.799 | 0.224 | 0.396 | -0.011 | 0.03 |
| (0) no correction | b4 | 3 | 42 | 0.600 | 0.222 | 0.626 | +0.090 |  |
| (i) bias correction | b4 | 3 | 42 | 0.824 | 0.222 | 0.363 | -0.002 |  |
| (ii) recalibration | b4 | 3 | 42 | 0.838 | 0.229 | 0.358 | -0.002 | 0.17 |
| (0) no correction | b4 | 5 | 40 | 0.602 | 0.222 | 0.626 | +0.091 |  |
| (i) bias correction | b4 | 5 | 40 | 0.832 | 0.222 | 0.351 | -0.001 |  |
| (ii) recalibration | b4 | 5 | 40 | 0.863 | 0.234 | 0.336 | -0.001 | 0.40 |
| (0) no correction | b4 | 8 | 37 | 0.602 | 0.222 | 0.631 | +0.090 |  |
| (i) bias correction | b4 | 8 | 37 | 0.847 | 0.222 | 0.341 | -0.003 |  |
| (ii) recalibration | b4 | 8 | 37 | 0.821 | 0.201 | 0.334 | -0.003 | 0.82 |

## Secondary: Gaussian-process regression, native 90% intervals (no conformal)

Kernel: ConstantKernel x RBF (isotropic) + WhiteKernel, standardised R1 features, trained on all training cells. Fitted kernels are identical across the 5 seeds within each split instance.

* **S1 random:** mean pooled coverage 0.898 (sd 0.053, range 0.784-0.980; 50 runs), mean width 0.192, Winkler 0.275. For comparison, R1 split conformal LightGBM S1: 0.896, width 0.228.

| S2 held-out | subset | n | GPR coverage | GPR width | GPR Winkler | GPR signed error | R1 split-conformal LightGBM coverage (same subset) |
|---|---|---|---|---|---|---|---|
| b1 | all | 41 | **0.707** | 0.213 | 0.475 | -0.069 | 0.571 |
| b1 | in_range | 39 | **0.744** | 0.202 | 0.443 | -0.060 | 0.600 |
| b2 | all | 43 | **0.349** | 0.275 | 1.070 | +0.156 | 0.126 |
| b2 | in_range | 37 | **0.378** | 0.246 | 0.859 | +0.130 | 0.146 |
| b3 | all | 40 | **0.750** | 0.176 | 0.506 | -0.062 | 0.620 |
| b3 | in_range | 40 | **0.750** | 0.176 | 0.506 | -0.062 | 0.620 |
| b4 | all | 45 | **0.733** | 0.228 | 0.340 | +0.072 | 0.600 |
| b4 | in_range | 45 | **0.733** | 0.228 | 0.340 | +0.072 | 0.600 |

GPR S2 pooled coverage (all held-out cells, cell-weighted): 0.633; worst batch 0.349 (b2).
