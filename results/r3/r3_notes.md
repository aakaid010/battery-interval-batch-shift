# R3: notes on suspicious or fragile findings (written by hand after the run)

All numbers are from `results/r3/r3_report.md` / `r3_summary.csv` / `r3_iv_params.csv`.

1. **(iv) passes by over-covering, not by being calibrated.** Mean in-range coverage is
   0.977-0.996 for every k (target 0.90). b2 is covered 1.000 at every k. Mean width is
   0.502 log10 at k = 1 and 0.356 at k = 5, against 0.221 for (i): 2.3x and 1.6x wider. The
   gate sets only lower bounds, so this conservativeness passes it.
2. **Why it is too wide, by construction:** the half-width is q_w + 1.645 * sigma_w / sqrt(k).
   q_w is already a 90% quantile of the within-batch noise (0.102-0.140), and the
   bias-uncertainty term is added linearly (k = 1: 0.11-0.15; k = 5: 0.05-0.07). A
   quadrature combination, or a quantile of e plus the simulated bias error, would be
   narrower. This was specified and is noted as a caveat in the amendment.
3. **Within-batch noise is not smaller than the pooled calibration noise.** q_w
   (0.102 / 0.108 / 0.124 / 0.140 for b1-b4) is at least as large as R2's q_src
   (0.118 / 0.102 / 0.111 / 0.111) for b2-b4. That runs against the premise that removing
   batch offsets narrows the noise. It is consistent with the leave-one-source-batch-out
   models being trained on two batches, not three (pre-registered caveat), so the
   residuals include extra extrapolation error.
4. **On Winkler score, (iv) is the worst corrected method at every k >= 2** (mean over
   batches, k = 5: (iv) 0.364, (i) 0.341, (ii) 0.331, (iii) 0.325). It buys coverage with
   width rather than accuracy.
5. **Honest recalibration (iii) is close to target, but it was not gated.** At k = 5: b1 0.866,
   b2 0.987, b3 0.806, b4 0.887, mean 0.887, width 0.237. That would meet the R3
   thresholds (mean >= 0.85, every batch >= 0.80), but b3 clears by only 0.006, and at k = 3
   b3 is 0.787. It is a post-hoc observation, not a pre-registered result.
6. **The drop from k = 5 to k = 8 survives in the honest version** ((iii): mean 0.887 ->
   0.871, b4 0.887 -> 0.846, widths shrink, e.g. b4 0.251 -> 0.214). So R2's k = 8 drop is not
   explained by in-sample scores alone. A candidate is the conformal rank picking up more
   of the small within-batch scores as k grows relative to n_cal (31-32). Not investigated.
7. **b2 over-covers under every corrected method** (0.97-1.00), and b3 is the hardest
   batch for (i)-(iii). Shifting the centre fixes the bias but not the batch-specific
   spread, which none of these methods estimates.
8. **Confound in (iv):** its point model is trained on all source cells. Without any
   correction, that model already covers b4 at 0.831 (vs 0.600 for the 75% base model),
   because its b4 bias is smaller (+0.073 vs +0.091) and its q_w is wider. So (iv) vs (i)
   is not a pure comparison of interval rules.
9. As in R2, the 100 runs per entry are 20 draws x 5 seeds with the draws shared across
   seeds.
