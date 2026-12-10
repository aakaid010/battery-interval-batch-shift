# Manuscript draft: Introduction, Related work, Discussion

Dec 10, 2026 · @Akaid

The remaining sections of the paper. Numbers match the Results draft; references marked \[cite\] still need full entries.

## 1. Introduction

Predicting the cycle life of a lithium-ion cell from its first hundred cycles shortens ageing tests from months to days, and is now used to screen fast-charging protocols, rank cell designs and flag weak cells early \[cite Severson 2019; Attia 2020\]. Each of these uses is a decision, and a decision needs to know how far the prediction can be trusted. A point estimate of 900 cycles means one thing if the true value is very likely between 800 and 1,000, and another if it could be 500. Prediction intervals carry this information, and conformal prediction has become a popular way to build them, because it gives a finite-sample coverage guarantee for any point model \[cite Vovk; Angelopoulos and Bates\].

That guarantee rests on exchangeability: the cells used to calibrate the interval must behave like the cells it is applied to. Most studies check intervals on a random split of cells, which satisfies this assumption by construction. In practice, however, a model is applied to cells from a new production lot or a new test campaign. Batteries from different batches can differ in ways the early-cycle features do not capture, through manufacturing variation, storage time or test-chamber conditions. Whether battery-life intervals remain valid on a new batch is therefore an empirical question, and one that random-split validation cannot answer.

This paper answers it for early-life cycle-life prediction, using public data and a pre-registered design in which every pass/fail criterion was fixed before the corresponding evaluation was run. On the 169-cell MATR dataset, split-conformal 90% intervals are well calibrated on random splits but fail on every held-out collection batch, and the cause is a systematic shift of the predictions rather than intervals that are too narrow. We then test whether a few labelled cells from the new batch can repair the intervals, and report a confirmatory test on three further datasets that did not succeed.

The contributions are:

1. **A measured failure.** Under batch hold-out, coverage of nominal 90% intervals falls to 0.146–0.620 on in-range cells across all four MATR batches, robust to extrapolation, to a resistance-data artifact and to the choice of interval method. Gaussian-process intervals keep coverage only when they are wide.
2. **A diagnosis.** The failure is miscentring: each batch is predicted with an offset of 0.09–0.15 log10 units, comparable to the interval half-width, while interval width does not change.
3. **An honest test of a few-shot fix.** Recalibrating with about five labelled cells from the new batch brought coverage near target on MATR (0.887) and wherever it could be measured on the confirmation sets, but the pre-registered confirmation failed. The main reason is that public battery datasets have groups too small for an uncorrected baseline to be defined. We report both the result and the reasons, including two flaws in our own gate designs.

All protocols, amendments, code and results are released so that each verdict can be traced to its pre-registered criterion.

## 2. Related work

**Early-life cycle-life prediction.** Severson et al. (2019) showed that features from the first 100 cycles, above all the variance of the change in the discharge capacity–voltage curve, predict the cycle life of LFP cells with about 9% error, and Attia et al. (2020) used such predictions to optimise fast-charging protocols. Later work extended these models to other chemistries and conditions, for example through inter-cell difference features (Zhang et al., BatLiNet) and large harmonised benchmarks such as BatteryML and BatteryLife (Tan et al., 2025). Transfer learning has been used to adapt point predictors to new datasets with few target cells; Yu et al. (2024) reached accuracy close to full training with 5–10 target cells. These studies evaluate point accuracy; they do not report interval coverage under shift.

**Uncertainty for battery and prognostics models.** Gaussian processes, quantile regression, ensembles and conformal methods have all been applied to battery state-of-health and lifetime prediction \[cite reviews\]. In prognostics more widely, Javanmardi and Hüllermeier (2022) compared split conformal, conformalised quantile regression and a non-exchangeable variant for remaining useful life on simulated turbofan data. For early-life battery prediction, Wu et al. (2026) evaluated ten uncertainty methods on the 124-cell MIT-Stanford data and found that composite-kernel GPR intervals kept 97.5% coverage at the 95% level on a later batch, with wide intervals. Pregowska and Marynowicz (2026) reported conformal coverage of 90–96% for early-life prediction with charging protocols held out, pooled over folds, again with wide intervals.

**Coverage across groups.** The study closest to ours is Liu (2026), which, like this work, used a pre-registered protocol on the MIT-Stanford cells. For state-of-health intervals, it showed that pooled coverage near 0.90 can hide individual cells covered almost never, and that coverage fell to 0.799 when the model was trained on the 2017 batches and tested on the 2018 batch; a hierarchically weighted conformal method partly repaired cell-level coverage. Our work differs in task and scope: we study early-life cycle-life prediction, where each cell receives one prediction, hold out each of four batches, diagnose the failure as miscentring, test few-shot recalibration, and attempt confirmation on three further datasets. The failure we observe is also larger (in-range coverage 0.146–0.620).

**Conformal prediction under shift.** Exchangeability fails under covariate and label shift, and methods have been proposed to restore validity by reweighting calibration scores \[cite Tibshirani et al. 2019; Barber et al. 2023\] or by calibrating separately within groups (Mondrian conformal) \[cite Vovk\]. Weighting requires an estimate of how the new data differ, and group-wise calibration requires enough calibration cells per group. Our results show that neither condition is easily met at the group sizes of public battery datasets, which motivates the few-shot correction studied here.

## 7. Discussion

### 7.1 What practitioners should do

The results lead to four practical recommendations for anyone reporting or using interval predictions of battery life.

1. **Validate on held-out batches, not only random splits.** Random-split coverage of 0.90 coexisted with batch-held-out coverage as low as 0.146. If cells will be used from a new lot or test campaign, the validation should hold out a whole batch.
2. **Report coverage per group, not only pooled.** Pooled figures average over groups that are badly over- and under-covered; in our data b2 was over-covered and b3 under-covered under the same corrected method.
3. **Expect to spend labelled cells on each new batch.** Because the failure is an offset, a handful of labelled cells from the new batch can estimate and remove it. On MATR about five cells brought mean coverage to 0.887, but coverage varied between draws, and the confirmation did not establish this as a general rule.
4. **Do not rely on group-wise calibration at public-dataset sizes.** With about eight calibration cells per group, Mondrian conformal produced infinite intervals in most cases. A 90% conformal interval needs at least nine calibration scores to be finite.

### 7.2 Why batches differ

Our data show that batches are offset, not why. Plausible causes include differences between cell lots, time in storage before testing, and test-chamber conditions between campaigns, none of which is recorded as a feature. The early-cycle features capture the cell's degradation rate under its own conditions but not these batch-level factors. Distinguishing them would need datasets that record lot, storage and chamber information, which the public datasets we used do not.

### 7.3 Lessons on pre-registered gates

Two of our five gates were flawed, and both flaws are instructive. The R3 gate set only lower bounds on coverage, so a method that produced very wide intervals passed; a gate on coverage needs an upper bound or a width criterion. The confirmatory gate compared widths with an uncorrected baseline, which becomes infinite when calibration sets have fewer than nine cells; a gate should be checked for degenerate cases at the planned group sizes before it is fixed. Pregowska and Marynowicz (2026) avoid infinite intervals by capping the quantile rank, at the cost of the finite-sample guarantee; stating such a rule in advance would have made our confirmatory test evaluable. We report these flaws rather than redesigning the gates after seeing the results, because a gate changed after the fact no longer tests anything.

## 8. Limitations

- **One development dataset with four batches.** The main finding rests on four batches of one LFP cell type. Batch hold-out gives four test cases, and their behaviour differed (b2 over-covered after correction, b3 under-covered).
- **Rounds informed by earlier rounds.** Amendments R1–R3 were designed after the preceding results, so MATR served as a development set; only the confirmatory protocol was fixed before its data were seen.
- **Small confirmation groups.** Several groups had 4–7 evaluation cells, so one cell moves coverage by 0.14–0.25, and small calibration sets made uncorrected intervals infinite.
- **Mixed shifts in the confirmation sets.** SNL temperature groups mix three chemistries, and Tongji groups are themselves chemistries, so the confirmatory test held out combined temperature and chemistry shifts rather than batch shift alone.
- **Fewer features outside MATR.** None of the confirmation sets had usable capacity–voltage curves, and two had no temperature data, leaving 7–10 features.
- **Label rule deviation.** The end-of-life tolerance was changed before any model was fitted, shifting MATR labels by 3–4 cycles on average relative to BatteryLife's.
- **One model family per method.** Interval methods were tested mainly with LightGBM point predictions, with the elastic net, quantile regression and GPR as secondary checks.

## 9. Conclusion

Conformal intervals for early-life battery cycle-life prediction were well calibrated on random cell splits but failed on every held-out batch of the MATR dataset, with coverage of nominal 90% intervals between 0.146 and 0.620. The failure is caused by batch-specific offsets in the predictions, not by intervals that are too narrow, and it persisted across interval methods and model classes. Recalibration with about five labelled cells from the new batch brought coverage close to target in development, but a pre-registered confirmation on three further datasets failed, chiefly because their groups were too small for the uncorrected baseline to be defined. Battery-life intervals should therefore be validated on held-out batches and reported per group, and claims of coverage under shift should be tested on datasets with enough cells per group to make the test meaningful.

## Abstract

Early-life prediction of lithium-ion cell cycle life is used to screen charging protocols and cell designs, and conformal prediction intervals are increasingly used to state how far such predictions can be trusted. Their coverage guarantee assumes that new cells resemble the calibration cells, yet intervals are usually validated on random cell splits. We tested this assumption under batch shift with a pre-registered design, in which every pass/fail criterion was committed before its evaluation. On the 169-cell MATR dataset, split-conformal 90% intervals were calibrated on random splits (coverage 0.896–0.903) but failed on every held-out collection batch, with in-range coverage of 0.146–0.620. The failure was caused by batch-specific offsets of 0.09–0.15 log10 cycles rather than by intervals that were too narrow, and it persisted for quantile regression, an elastic net and Gaussian-process intervals. Recalibration with five labelled cells from the new batch raised mean coverage to 0.887 in development. A pre-registered confirmation on three further datasets did not succeed: the criteria were met in one of three, mainly because small groups made the uncorrected baseline intervals infinite. We recommend validating battery-life intervals on held-out batches and reporting coverage per group, and we release all protocols, code and results.

**Keywords:** lithium-ion battery; cycle-life prediction; conformal prediction; uncertainty quantification; distribution shift; pre-registration
