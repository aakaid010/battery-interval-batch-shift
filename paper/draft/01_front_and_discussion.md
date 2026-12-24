# Manuscript draft: Introduction, Related work, Discussion

Dec 10, 2026 · @Akaid

The remaining sections of the paper. Numbers match the Results draft; references marked \[cite\] still need full entries.

## 1. Introduction

Predicting the cycle life of a lithium-ion cell from its first hundred cycles shortens ageing tests from months to days, and is now used to screen fast-charging protocols, rank cell designs and flag weak cells early \[cite Severson 2019; Attia 2020\]. Each of these uses is a decision, and a decision needs to know how far the prediction can be trusted. A point estimate of 900 cycles means one thing if the true value is very likely between 800 and 1,000, and another if it could be 500. Prediction intervals carry this information, and conformal prediction has become a popular way to build them, because it gives a finite-sample coverage guarantee for any point model \[cite Vovk; Angelopoulos and Bates\].

That guarantee rests on exchangeability: the cells used to calibrate the interval must behave like the cells it is applied to. Most studies check intervals on a random split of cells, which satisfies this assumption by construction. In practice, however, a model is applied to cells from a new production lot or test campaign, and batches can differ in ways that early-cycle features do not capture. Whether battery-life intervals remain valid on a new batch is therefore an empirical question that random-split validation cannot answer.

This paper answers it for early-life cycle-life prediction, using public data and a pre-registered design in which every pass/fail criterion was fixed before the corresponding evaluation ran. The contributions are:

1. **A measured failure and its cause.** On the 169-cell MATR dataset, split-conformal 90% intervals are calibrated on random splits but cover only 0.146–0.620 of in-range cells when a whole batch is held out. The cause is a batch-specific offset of 0.09–0.15 log10 units in the predictions, not intervals that are too narrow, and the failure persists across interval methods and model classes.
2. **An honest test of few-shot fixes.** Recalibrating with about five labelled cells from the new batch brought coverage near target on MATR (0.887), whereas refitting the model with the same cells reached 0.821 and weighted conformal prediction returned mostly infinite intervals. Simulations and the real batches indicate that recalibration helps mainly when a new batch is noisier than the training data, that is, under scale as well as location shift. A pre-registered confirmation on three further datasets failed, mainly because their groups were too small for an uncorrected baseline to be defined.
3. **A data-adequacy result.** None of 15 further public datasets in BatteryLife has three natural groups of at least 20 cells, and a power calculation shows that a coverage test needs about 40 cells per group.

All protocols, amendments, code and results are released, so that each verdict can be traced to its pre-registered criterion.

## 2. Related work

**Early-life cycle-life prediction.** Severson et al. (2019) showed that features from the first 100 cycles predict the cycle life of LFP cells with about 9% error, and Attia et al. (2020) used such predictions to optimise fast-charging protocols. Later work added inter-cell difference features (Zhang et al., BatLiNet) and large harmonised benchmarks such as BatteryML and BatteryLife (Tan et al., 2025). Yu et al. (2024) reached accuracy close to full training with 5–10 target cells by transfer learning. These studies evaluate point accuracy, not interval coverage under shift.

**Uncertainty for battery and prognostics models.** Gaussian processes, quantile regression, ensembles and conformal methods have been applied to battery lifetime prediction \[cite Hu et al. 2020, Joule, "Battery lifetime prognostics"; Sulzer et al. 2021, Joule\], and Javanmardi and Hüllermeier (2022) compared conformal variants for remaining useful life on simulated turbofan data. For early-life battery prediction, Wu et al. (2026) found that composite-kernel GPR intervals kept 97.5% coverage at the 95% level on a later batch, and Pregowska and Marynowicz (2026) reported 90–96% conformal coverage with charging protocols held out; in both cases the intervals were wide. The study closest to ours is Liu (2026), which also used a pre-registered protocol on the MIT-Stanford cells and showed, for state-of-health intervals, that coverage fell to 0.799 when the model was trained on the 2017 batches and tested on the 2018 batch. We study cycle-life prediction instead, hold out each of four batches, diagnose the failure, test few-shot recalibration and attempt confirmation on further datasets; the failure we observe is also larger.

**Conformal prediction under shift.** Reweighting calibration scores \[cite Tibshirani et al. 2019; Barber et al. 2023\] requires an estimate of how the new data differ, and calibrating within groups (Mondrian conformal) \[cite Vovk\] requires enough calibration cells per group. Neither condition is met at the group sizes of public battery data, which motivates the few-shot correction studied here.

## 7. Discussion

### 7.1 Practical guidance

1. **Validate on held-out batches, not only random splits.** Random-split coverage of 0.90 coexisted with batch-held-out coverage as low as 0.146.
2. **Report coverage per group.** Pooled figures average over batches that are over- and under-covered, as b2 and b3 were under the same corrected method.
3. **Spend a few labelled cells on each new batch, and use them to recalibrate.** On MATR, five cells gave mean coverage of 0.887 when used to recalibrate the interval but 0.821 when used to refit the model, and recalibration matters most when the new batch is noisier than the training data; coverage still varied between draws.
4. **Do not rely on group-wise calibration or likelihood-ratio weighting at public-dataset sizes.** A 90% conformal interval needs at least nine calibration scores to be finite, and weighting collapses when batches are nearly separable.

### 7.2 Why batches differ, and what data a confirmation needs

Our data show that batches are offset, not why; plausible causes are differences in cell lot, storage time and test-chamber conditions, none of which is recorded in the public data. A confirmatory test of coverage per group should rarely fail a method whose true coverage is 0.90 (observed below 0.80) and rarely pass one whose true coverage is 0.75 (observed at or above 0.85). Under a binomial model (R5, post hoc; Fig. 8), both error rates stay below 0.10 from 35 evaluation cells per group, or about 40 cells per group once five are used for correction. The MATR batches sit at this threshold, almost every public confirmation group falls below it, and the threshold is optimistic because it ignores variation from the calibration draw. Publishing lot and campaign identifiers with ageing data, and testing about 40 cells per lot across at least three lots, would make such a test possible.

### 7.3 Lessons on pre-registered gates

Three of our gates were flawed. The R3 gate set only lower bounds on coverage, so a method with very wide intervals passed; a coverage gate needs an upper bound or a width criterion. The confirmatory gate compared widths with an uncorrected baseline that becomes infinite with fewer than nine calibration cells; gates should be checked for such degenerate cases at the planned group sizes, for example by stating a capped quantile rank in advance, as Pregowska and Marynowicz (2026) do. The R6 simulation gate required honest recalibration to beat bias correction without a tolerance, although the two are nearly equivalent under a pure offset, and did not anticipate that source-batch offsets would inflate the source quantile; a gate should be checked against the expected behaviour of its design before it is fixed. We report these flaws rather than redesign the gates after seeing the results, because a gate changed after the fact no longer tests anything.

## 8. Limitations

- **One development dataset.** The main finding rests on four batches of one LFP cell type, and the batches behaved differently after correction (b2 over-covered, b3 under-covered).
- **Development rather than confirmation.** Amendments R1–R4 were designed after earlier results, so MATR is a development set; the few-shot correction was not confirmed independently, and the R4 comparison rule was written after the R3 results were known. The R6 and R7 simulations support the offset and spread mechanisms but cannot replace confirmation on real data, and R7 was designed, and its gate tolerances set, after R6 was known.
- **Confirmation data.** Several confirmation groups had only 4–7 evaluation cells, the groups mixed temperature and chemistry shifts rather than batch shift alone, and only 7–10 features were available, without capacity–voltage curves.
- **Labels and models.** The end-of-life tolerance shifted MATR labels by 3–4 cycles on average relative to BatteryLife's, and interval methods were tested mainly with LightGBM, with the elastic net, quantile regression and GPR as secondary checks.

## 9. Conclusion

Conformal intervals for early-life cycle-life prediction were calibrated on random splits but failed on every held-out MATR batch, with coverage of nominal 90% intervals between 0.146 and 0.620, because of batch-specific prediction offsets rather than narrow intervals. Recalibration with about five labelled cells from the new batch restored coverage in development and outperformed refitting and weighted conformal prediction, mainly for batches noisier than the training data, but a pre-registered confirmation failed, and no further public dataset was large enough per group for another. Battery-life intervals should be validated on held-out batches and reported per group, and claims of coverage under shift need about 40 cells per group to be tested meaningfully.

## Abstract

Early-life prediction of lithium-ion cell cycle life is used to screen charging protocols and cell designs, and conformal prediction intervals are increasingly used to state how far such predictions can be trusted. Their coverage guarantee assumes that new cells resemble the calibration cells, yet intervals are usually validated on random cell splits. We tested this assumption under batch shift with a pre-registered design, in which every pass/fail criterion was committed before its evaluation. On the 169-cell MATR dataset, split-conformal 90% intervals were calibrated on random splits (coverage 0.896–0.903) but failed on every held-out collection batch, with in-range coverage of 0.146–0.620. The failure was caused by batch-specific offsets of 0.09–0.15 log10 cycles rather than by intervals that were too narrow, and it persisted for quantile regression, an elastic net and Gaussian-process intervals. Recalibration with five labelled cells from the new batch raised mean coverage to 0.887 in development; refitting the model with the same cells reached only 0.821, and weighted conformal prediction returned infinite intervals for 88% of cells because the batches were nearly separable on early-cycle features; simulations indicate that the recalibration gain comes mainly from batches whose spread differs from the training data. A pre-registered confirmation on three further datasets did not succeed: the criteria were met in one of three, mainly because small groups made the uncorrected baseline intervals infinite, and none of 15 further public datasets had enough cells per group for a second test. We recommend validating battery-life intervals on held-out batches and reporting coverage per group, and we release all protocols, code and results.

**Keywords:** lithium-ion battery; cycle-life prediction; conformal prediction; uncertainty quantification; distribution shift; pre-registration
