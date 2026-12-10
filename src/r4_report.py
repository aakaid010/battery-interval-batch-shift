"""Amendment R4 summary, pre-registered comparison, tables (docs/amendment_r4.md).

Usage: python -I src/r4_report.py <repo_root>
Reads results/r4/parts/*, results/r3/r3_summary.csv.
Writes results/r4/: r4_runs.csv, r4_summary.csv, r4_v_diag.csv, diag_confirmatory.csv, r4_report.md
"""
import glob, os, sys
import numpy as np
import pandas as pd

LAB = {"none": "(a) no correction", "i_bias": "(i) bias correction", "ii_recal": "(ii) in-sample recal.",
       "iii_honest": "(iii) honest recal.", "iv_batch": "(iv) batch-effect conformal",
       "v_weighted": "(v) weighted split conformal", "vi_refit": "(vi) refit",
       "vi_refit_w5": "(vi-w) refit, weight 5"}
BATCHES = ["b1", "b2", "b3", "b4"]
CMP = ["iii_honest", "v_weighted", "vi_refit", "vi_refit_w5"]


def f3(x):
    return "inf" if np.isinf(x) else f"{x:.3f}"


def main(root):
    r4 = os.path.join(root, "results", "r4")
    parts = os.path.join(r4, "parts")
    runs = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(os.path.join(parts, "runs_*.csv")))], ignore_index=True)
    assert sorted(runs.heldout.unique()) == BATCHES, "Part 1 incomplete"
    runs.to_csv(os.path.join(r4, "r4_runs.csv"), index=False)
    vdiag = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(os.path.join(parts, "vdiag_*.csv")))], ignore_index=True)
    vdiag.to_csv(os.path.join(r4, "r4_v_diag.csv"), index=False)

    g = runs.groupby(["method", "heldout", "k"])
    summ = g.agg(n_runs=("coverage", "size"), n_pool=("n_pool", "first"), n_eval=("n_eval", "first"),
                 coverage=("coverage", "mean"), cov_p10=("coverage", lambda s: s.quantile(0.1)),
                 cov_p90=("coverage", lambda s: s.quantile(0.9)), width=("width", "mean"),
                 winkler=("winkler", "mean"), signed_err=("signed_err", "mean"), q=("q", "mean"),
                 n_inf=("n_inf", "sum"), n_cells=("n_eval", "sum"), n_finite=("n_finite", "sum"),
                 n_finite_covered=("n_finite_covered", "sum")).reset_index()
    summ["share_inf"] = summ.n_inf / summ.n_cells
    summ["coverage_finite_only"] = np.where(summ.n_finite > 0, summ.n_finite_covered / summ.n_finite.clip(lower=1), np.nan)
    summ.to_csv(os.path.join(r4, "r4_summary.csv"), index=False)

    def agg(meth, k, src=summ):
        s = src[(src.method == meth) & (src.k == k)].set_index("heldout").reindex(BATCHES)
        return s

    def overall(s):
        return dict(cov=s.coverage.mean(), worst=s.coverage.min(), worst_b=s.coverage.idxmin(),
                    width=s.width.mean(), wink=s.winkler.mean())

    kk = {m: (0 if m == "v_weighted" else 5) for m in CMP}
    res = {m: overall(agg(m, kk[m])) for m in CMP}
    # criterion 1: worst-batch coverage, finite intervals only (equals ordinary coverage where nothing is infinite)
    c1 = {}
    for m in CMP:
        s = agg(m, kk[m])
        c1[m] = (s.coverage_finite_only.fillna(-np.inf)).min()
    crit1 = all(not (c1[m] > c1["iii_honest"]) for m in CMP if m != "iii_honest")
    band = [m for m in CMP if 0.85 <= res[m]["cov"] <= 0.95]
    iii_in = "iii_honest" in band
    crit2 = iii_in and all(not (res[m]["wink"] < res["iii_honest"]["wink"]) for m in band if m != "iii_honest")
    holds = crit1 and crit2

    # secondary: criterion 2 with (i) and (iv) added (R3 numbers; (i) also recomputed here)
    r3s = pd.read_csv(os.path.join(root, "results", "r3", "r3_summary.csv"))
    r3o = {m: overall(agg(m, 5, r3s)) for m in ["none", "i_bias", "ii_recal", "iii_honest", "iv_batch"]}
    ext = dict(res, i_bias=r3o["i_bias"], iv_batch=r3o["iv_batch"])
    band2 = [m for m in ext if 0.85 <= ext[m]["cov"] <= 0.95]
    crit2_ext = "iii_honest" in band2 and all(not (ext[m]["wink"] < ext["iii_honest"]["wink"]) for m in band2 if m != "iii_honest")

    L = ["# Amendment R4 results (pre-registered in docs/amendment_r4.md)\n",
         "MATR, S2 batch held out, R1 features, in-range cells. (a), (i), (iii) were recomputed and reproduce "
         "results/r3/r3_runs.csv run by run (see run log). (vi), (vi-w): 5 seeds x 20 draws = 100 runs per (batch, k), "
         "evaluated on E = P_b minus the k labelled cells. (v) uses no labels: 5 runs (seeds) per batch on the full "
         "in-range pool P_b, k-independent.\n",
         "## Pre-registered comparison at k = 5: \"(iii) is the best calibrated few-shot method\"\n",
         "| method | mean coverage | worst batch (ordinary) | worst batch, finite intervals only (criterion 1) | "
         "mean width | mean Winkler | in [0.85, 0.95] | share infinite intervals |",
         "|---|---|---|---|---|---|---|---|"]
    for m in CMP:
        s = agg(m, kk[m])
        r = res[m]
        L.append(f"| {LAB[m]}{' (k-independent)' if m == 'v_weighted' else ''} | {r['cov']:.3f} | {r['worst']:.3f} "
                 f"({r['worst_b']}) | {f3(c1[m]) if np.isfinite(c1[m]) else 'no finite interval in some batch'} | "
                 f"{f3(r['width'])} | {f3(r['wink'])} | {'yes' if m in band else 'no'} | "
                 f"{s.n_inf.sum() / s.n_cells.sum():.3f} |")
    best1 = max(CMP, key=lambda m: c1[m])
    L += ["",
          f"* **Criterion 1** (highest worst-batch coverage among (iii), (v), (vi), (vi-w)): "
          f"**{'met' if crit1 else 'NOT met'}**. (iii) {f3(c1['iii_honest'])}; highest is {LAB[best1]} {f3(c1[best1])}.",
          f"* **Criterion 2** (lowest mean Winkler among methods with mean coverage in [0.85, 0.95]): "
          f"**{'met' if crit2 else 'NOT met'}**. In band: {'; '.join(LAB[m] for m in band) or 'none'}"
          + ("" if iii_in else "; (iii) itself is outside the band"),
          f"\n### **R4 VERDICT: the claim {'HOLDS' if holds else 'DOES NOT HOLD'}**\n",
          "**Sensitivity of criterion 1 to the pre-registered infinite-interval rule (not part of the verdict).** "
          "The rule (finite intervals only, for criterion 1) was added in the amendment to resolve how infinite "
          "intervals enter a worst-batch comparison; it is not in the original request. With ordinary coverage "
          "(infinite intervals counted as covering), the worst-batch coverages are "
          + ", ".join(f"{LAB[m]} {res[m]['worst']:.3f}" for m in CMP)
          + f", so criterion 1 would be {'met' if all(res[m]['worst'] <= res['iii_honest']['worst'] for m in CMP) else 'NOT met'} "
          f"and the claim would {'hold' if all(res[m]['worst'] <= res['iii_honest']['worst'] for m in CMP) and crit2 else 'NOT hold'}. "
          f"(v)'s coverage comes mostly from infinite intervals ({agg('v_weighted', 0).n_inf.sum() / agg('v_weighted', 0).n_cells.sum():.1%} "
          "of cells; every cell in b2).\n"]
    # ---- Verdict under both readings (section added 2026-12-11 on request; no result changed)
    rawc1 = all(not (res[m]["worst"] > res["iii_honest"]["worst"]) for m in CMP if m != "iii_honest")
    holds_b = rawc1 and crit2
    L += ["## Verdict under both readings\n",
          "| reading | criterion 1: worst-batch coverage used | (iii) | (v) | (vi) | (vi-w) | criterion 1 | criterion 2 | verdict |",
          "|---|---|---|---|---|---|---|---|---|",
          "| **(A) as committed in docs/amendment_r4.md (PRE-REGISTERED)** | finite intervals only; a method with no "
          "finite interval in some batch cannot exceed (iii) | "
          + " | ".join(f3(c1[m]) if np.isfinite(c1[m]) else "none in b2" for m in CMP)
          + f" | {'met' if crit1 else 'NOT met'} | {'met' if crit2 else 'NOT met'} | **{'HOLDS' if holds else 'DOES NOT HOLD'}** |",
          "| (B) (v) as a competitor on raw coverage (NOT pre-registered) | ordinary coverage, infinite intervals "
          "count as covering | " + " | ".join(f"{res[m]['worst']:.3f}" for m in CMP)
          + f" | {'met' if rawc1 else 'NOT met'} | {'met' if crit2 else 'NOT met'} | **{'HOLDS' if holds_b else 'DOES NOT HOLD'}** |",
          "",
          "Reading (A) is the pre-registered one: the rule was in `docs/amendment_r4.md` at commit db1bd8a "
          "(2026-12-10 23:28:03 +06:00), before `src/r4.py` was written (23:28:52) and before the first R4 result "
          "file (results/r4/parts/diag_SNL.csv, 23:29:01; first Part 1 file runs_b1.csv, 23:29:45); results were "
          "committed in 5024e16 (23:32:52). The rule was written by the analyst when drafting the amendment; it was "
          "not part of the request that specified the comparison. Criterion 2 is the same under both readings: (v)'s "
          f"mean coverage ({res['v_weighted']['cov']:.3f}) is outside [0.85, 0.95] either way.\n",
          f"Secondary (not part of the verdict): with (i) and (iv) added to criterion 2 (R3 values), "
          f"criterion 2 would be {'met' if crit2_ext else 'not met'}; in band: {', '.join(LAB[m] for m in band2)}.\n"]

    L += ["## All methods at k = 5 (means over the four held-out batches)\n",
          "| method | source | mean coverage | worst batch | mean width (log10) | mean Winkler |", "|---|---|---|---|---|---|"]
    allk5 = [(m, "R3", r3o[m]) for m in ["none", "i_bias", "ii_recal"]] + [("iii_honest", "R4 (= R3)", res["iii_honest"]),
              ("iv_batch", "R3", r3o["iv_batch"])] + [(m, "R4", res[m]) for m in ["v_weighted", "vi_refit", "vi_refit_w5"]]
    for m, src, r in allk5:
        L.append(f"| {LAB[m]}{' (k-independent)' if m == 'v_weighted' else ''} | {src} | {r['cov']:.3f} | "
                 f"{r['worst']:.3f} ({r['worst_b']}) | {f3(r['width'])} | {f3(r['wink'])} |")
    final_table = L[-(len(allk5) + 2):]

    L += ["\n## New methods by k (mean coverage / worst batch / mean width / mean Winkler)\n",
          "| method | k | mean cov. | worst batch | b1 | b2 | b3 | b4 | mean width | mean Winkler |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for m in ["iii_honest", "vi_refit", "vi_refit_w5", "v_weighted"]:
        for k in sorted(summ[summ.method == m].k.unique()):
            s = agg(m, k); r = overall(s)
            L.append(f"| {LAB[m]} | {'any' if m == 'v_weighted' else k} | {r['cov']:.3f} | {r['worst']:.3f} ({r['worst_b']}) | "
                     + " | ".join(f"{s.coverage[b]:.3f}" for b in BATCHES) + f" | {f3(r['width'])} | {f3(r['wink'])} |")

    L += ["\n## (v) diagnostics (per held-out batch; means over 5 seeds)\n",
          "| batch | classifier AUC (in-sample) | Kish ESS of calibration weights (n_cal) | share of infinite intervals | "
          "median finite q_v | q_src (split conformal) | coverage | coverage, finite intervals only | signed error |",
          "|---|---|---|---|---|---|---|---|---|"]
    sv = agg("v_weighted", 0)
    for b in BATCHES:
        v = vdiag[vdiag.heldout == b]
        L.append(f"| {b} | {v.auc_in_sample.iloc[0]:.3f} | {v.ess_cal.mean():.2f} ({int(v.n_cal.iloc[0])}) | "
                 f"{v.share_inf.mean():.3f} | {f3(v.q_v_median_finite.mean())} | {v.q_src.mean():.3f} | "
                 f"{sv.coverage[b]:.3f} | {f3(sv.coverage_finite_only[b]) if not np.isnan(sv.coverage_finite_only[b]) else 'n/a'} | "
                 f"{sv.signed_err[b]:+.3f} |")

    sep_p = os.path.join(r4, "r4_v_separability.csv")
    if os.path.exists(sep_p):
        sep = pd.read_csv(sep_p)
        L += ["\n## (v) separability of each held-out batch (post-hoc diagnostic, NOT pre-registered; added 2026-12-11)\n",
              "Same classifier as (v) (standardised features, logistic regression, max_iter 1000; class 1 = all cells of the "
              "held-out batch, class 0 = all source cells), scored out of fold: 5-fold stratified CV, scaler fit within "
              "folds, shuffle seeds 0-4 (mean, min-max). ESS = Kish effective sample size of the calibration weights, "
              "per seed (mean, min-max over 5 seeds). Source: results/r4/r4_v_separability.csv "
              "(src/r4_v_separability.py).\n",
              "| held-out batch | cells (target / source) | share of infinite (v) intervals | CV AUC mean (min-max) | "
              "in-sample AUC | ESS mean (min-max) | n_cal |",
              "|---|---|---|---|---|---|---|"]
        for r in sep.itertuples():
            L.append(f"| {r.heldout} | {r.n_target} / {r.n_source} | {r.share_infinite:.3f} | {r.auc_cv_mean:.3f} "
                     f"({r.auc_cv_min:.3f}-{r.auc_cv_max:.3f}) | {r.auc_in_sample:.3f} | {r.ess_mean:.2f} "
                     f"({r.ess_min:.2f}-{r.ess_max:.2f}) | {r.n_cal} |")

    # ---------------- Part 2
    cells = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(os.path.join(parts, "diag_*.csv")))], ignore_index=True)
    drows = []
    for (ds, grp), d in cells.groupby(["dataset", "group"], sort=False):
        fin_seeds = d.groupby("seed").q_src.first()
        n_inf_seeds = int(np.isinf(fin_seeds).sum())
        fin = d[np.isfinite(d.q_src)]
        miss = fin.miss_above | fin.miss_below
        nm = int(miss.sum())
        n = d.cell_id.nunique()
        drows.append(dict(dataset=ds, group=grp, n=n, n_cell_seed=len(d),
                          mean_signed_err=d.err.mean(), mean_abs_err=d.err.abs().mean(),
                          half_width=fin_seeds.mean() if n_inf_seeds == 0 else np.inf,
                          seeds_infinite=n_inf_seeds, n_cal=int(d.n_cal.iloc[0]),
                          miss_rate=(nm / len(fin)) if len(fin) else np.nan,
                          frac_misses_above=(fin.miss_above.sum() / nm) if nm else np.nan,
                          frac_misses_below=(fin.miss_below.sum() / nm) if nm else np.nan,
                          flag=("not evaluable in confirmatory test (4 in-range cells)" if (ds, grp) == ("SNL", "15C")
                                else "n < 10" if n < 10 else "")))
    diag = pd.DataFrame(drows)
    diag.to_csv(os.path.join(r4, "diag_confirmatory.csv"), index=False)
    L += ["\n## Part 2: method (a) on the confirmation sets (diagnostic only, no gate)\n",
          "Leave-one-group-out, in-range cells of the held-out group (P_g), 5 seeds; signed error = centre minus truth "
          "(log10); 'above' = truth above the interval (life under-predicted), 'below' = truth below it (over-predicted). "
          "Fractions of misses are over finite intervals.\n",
          "| dataset | group | n | mean signed err. | mean abs. err. | half-width | miss rate | misses above | misses below | flag |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in diag.itertuples():
        hw = f"{r.half_width:.3f}" if np.isfinite(r.half_width) else f"inf ({r.seeds_infinite}/5 seeds; n_cal {r.n_cal})"
        fm = lambda x: "n/a" if pd.isna(x) else f"{x:.3f}"
        L.append(f"| {r.dataset} | {r.group} | {r.n} | {r.mean_signed_err:+.3f} | {r.mean_abs_err:.3f} | {hw} | "
                 f"{fm(r.miss_rate)} | {fm(r.frac_misses_above)} | {fm(r.frac_misses_below)} | {r.flag} |")
    open(os.path.join(r4, "r4_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
