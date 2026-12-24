**R6 semi-synthetic simulation at k = 5 and k = 8: mean coverage of bias correction (i), in-sample recalibration (ii) and honest recalibration (iii), and the 10th percentile of coverage of (iii) across virtual held-out batches.**

| Source offsets | τ/σ | k | (i) | (ii) | (iii) | (iii) p10 |
|---|---|---|---|---|---|---|
| Random (gate) | 0 | 5 | 0.878 | 0.889 | 0.899 | 0.800 |
| Random (gate) | 0 | 8 | 0.891 | 0.879 | 0.889 | 0.800 |
| Random (gate) | 0.5 | 5 | 0.911 | 0.916 | 0.924 | 0.825 |
| Random (gate) | 0.5 | 8 | 0.922 | 0.909 | 0.916 | 0.825 |
| Random (gate) | 1 | 5 | 0.952 | 0.955 | 0.957 | 0.875 |
| Random (gate) | 1 | 8 | 0.959 | 0.948 | 0.951 | 0.875 |
| Random (gate) | 2 | 5 | 0.987 | 0.987 | 0.988 | 0.950 |
| Random (gate) | 2 | 8 | 0.989 | 0.985 | 0.986 | 0.950 |
| None | 0 | 5 | 0.878 | 0.889 | 0.899 | 0.800 |
| None | 0 | 8 | 0.891 | 0.879 | 0.889 | 0.800 |
| None | 0.5 | 5 | 0.878 | 0.889 | 0.899 | 0.800 |
| None | 0.5 | 8 | 0.891 | 0.879 | 0.889 | 0.800 |
| None | 1 | 5 | 0.878 | 0.889 | 0.899 | 0.800 |
| None | 1 | 8 | 0.891 | 0.879 | 0.889 | 0.800 |
| None | 2 | 5 | 0.878 | 0.889 | 0.899 | 0.800 |
| None | 2 | 8 | 0.891 | 0.879 | 0.889 | 0.800 |

Normal noise, 40 evaluation cells per virtual held-out batch, 2,000 virtual batches per row; τ/σ: ratio of batch-offset SD to within-batch noise SD (σ = 0.068 log10). Random (gate): the three source batches also carry offsets drawn from N(0, τ²), the pre-registered model on which the gate failed. None: source batches without offsets (secondary variant, not used for the gate); (i)-(iii) then do not depend on τ/σ. p10: 10th percentile of coverage across virtual batches.
