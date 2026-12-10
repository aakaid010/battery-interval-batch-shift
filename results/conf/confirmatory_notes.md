# Confirmatory test: notes on suspicious or fragile findings (written by hand after the run)

All numbers are from `results/conf/confirmatory_report.md`, `results/conf/<ds>/folds.csv`,
`runs.csv` and `data_summary.md`. Nothing in the frozen protocol was changed after loading
data. The only post-load code change was figure labelling.

1. **SNL and ZN-coin fail on calibration size, not on the primary method's coverage.**
   Whenever training is small, the 25% calibration split has fewer than the 9 cells a
   finite 90% conformal quantile needs: SNL 25C held out (n_train 24, n_cal 6), SNL 35C (32 / 8),
   ZN-coin package1 (22 / 6). There the source quantile is infinite in 5/5 seeds, so (a)
   and (i) are infinite in every run (SNL 200 of 200 (a) runs at k = 5; ZN-coin 100 of 300).
   Under the frozen rules that makes criterion 3 (width ratio) fail, and means (a) cannot
   fail in SNL. Method (iii) stays finite there because it adds the k honest scores to
   the calibration set, and its coverage met criteria 1-2 in both datasets (SNL mean 0.884,
   min 0.876; ZN-coin mean 0.920, min 0.836).
2. **Tongji's PASS depends on the conformal rank at exactly k = 5.** With n_cal = 11
   (Tongji1 held out), k = 5 gives n = 16 and rank 16, the largest score. k = 3 and k = 8
   take the second-largest. Tongji1 (iii) coverage is 0.779 / 0.796 / 0.894 / 0.837 at
   k = 2 / 3 / 5 / 8, with widths 0.339 / 0.363 / 0.394 / 0.326. At k = 3, Tongji1 would fail
   criterion 2. For Tongji2 (n_cal 14) the rank effect goes the other way: at k = 5 the (iii)
   width (0.226) is narrower than (a) (0.273).
3. **Tongji3 has only 4 evaluation cells at k = 5** (9 cells in total), so its (iii) coverage
   of 1.000 can move only in steps of 0.25. It pulls the Tongji mean up (0.930; the other
   two groups are 0.894 and 0.897). Its (a) coverage of 0.128 shows a large offset, but
   Tongji's "(a) fails" also holds on Tongji1 alone (0.757, n = 24).
4. **Bias correction alone (i) made Tongji1 worse than no correction** (0.742 vs 0.757 at
   k = 5). Only the honest recalibration (iii) widened the interval enough.
5. **Out-of-range exclusion is large for Tongji1:** 18 of 47 cells (38%) lie outside the
   training cycle-life range and are excluded from evaluation. ZN-coin package1 excludes
   23 of 73, SNL 15C 4 of 8 (that fold has only 4 in-range cells and is not evaluable at
   any k).
6. **SNL's "valid" (iii) intervals are very wide:** at k = 5, 1.013 log10 units for 25C
   and 0.680 for 35C, i.e. a factor of about 5-10 in cycle life. Coverage near target does not
   mean the intervals are useful.
7. **(iv) covers 0.98-1.00 everywhere**, with widths up to about 2.1 log10 in SNL; the same
   over-coverage seen on MATR.
8. **The feature sets differ from MATR:** no dataset has Qdlin, so the ΔQ features are
   absent everywhere; Tongji and ZN-coin also have no temperature data (7 features each,
   SNL 10).
9. **Label quality:** SNL labels differ from BatteryLife's by up to 393 cycles (5/47
   identical; 6/48 kept cells cross the threshold only briefly). Tongji differs by up
   to 30 cycles (median −11; 4/92 identical) and ZN-coin by up to 45 (2/95 identical).
   The Tongji comparison in `data_summary.md` reads 0/0 because BatteryLife's label file names cells `…_1-#19`
   while the zip uses `…_1--19`; the numbers here map `--` to `-#` (diagnostic only).
10. **Many cells are dropped by the frozen label rules:** SNL 13/61, Tongji 38/130 (29 never
    reach 80.45%), ZN-coin 45/140 (23 lives <= 100 cycles, 22 never reach). ZN-coin package2
    keeps 12 of 31.
11. All groups are small. With n evaluation cells, one cell moves coverage by 1/n
    (0.25 for n = 4, 0.13 for n = 8).
