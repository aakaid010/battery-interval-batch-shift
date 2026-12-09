"""Amendment R2 summary, gate, tables and figure.

Usage: python src/r2_report.py <r2_dir> <fig_dir> <r1_dir>
Writes: <r2_dir>/r2_summary.csv, <r2_dir>/r2_report.md, <fig_dir>/coverage_vs_k.png
"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB = {"none": "(0) no correction", "i_bias": "(i) bias correction", "ii_recal": "(ii) recalibration"}


def main(r2, figdir, r1):
    os.makedirs(figdir, exist_ok=True)
    runs = pd.read_csv(os.path.join(r2, "r2_runs.csv"))
    summ = (runs.groupby(["method", "heldout", "k"])
            .agg(n_runs=("coverage", "size"), n_pool=("n_pool", "first"), n_eval=("n_eval", "first"),
                 coverage=("coverage", "mean"), cov_p10=("coverage", lambda s: s.quantile(0.1)),
                 cov_p90=("coverage", lambda s: s.quantile(0.9)), width=("width", "mean"),
                 winkler=("winkler", "mean"), signed_err=("signed_err", "mean"),
                 q_mean=("q", "mean"), q_src_mean=("q_src", "mean"),
                 share_q_changed=("q", lambda s: np.nan))
            .reset_index())
    # how often (ii) changes the quantile relative to the source quantile
    ch = runs.assign(changed=~np.isclose(runs.q, runs.q_src)).groupby(["method", "heldout", "k"]).changed.mean()
    summ["share_q_changed"] = summ.set_index(["method", "heldout", "k"]).index.map(ch)
    summ.to_csv(os.path.join(r2, "r2_summary.csv"), index=False)
    batches = sorted(summ.heldout.unique())
    ks = sorted(summ.k.unique())

    L = ["# Amendment R2 results (pre-registered in docs/amendment_r2.md)\n",
         "S2 batch held out, R1 features, LightGBM + split conformal base; k labelled in-range cells from the "
         "held-out batch; evaluation on the remaining in-range cells. Means over 5 seeds x 20 draws = 100 runs "
         "per cell of the tables.\n",
         "## R2 gate: method (ii) recalibration, k <= 5\n",
         "| k | mean in-range coverage (4 batches) | min batch (which) | b1 | b2 | b3 | b4 | mean >= 0.85 | min >= 0.75 | k satisfies gate |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    passing = []
    for k in ks:
        r = summ[(summ.method == "ii_recal") & (summ.k == k)].set_index("heldout").coverage
        mean, mn = r.mean(), r.min()
        ok = k <= 5 and mean >= 0.85 and mn >= 0.75
        if ok:
            passing.append(k)
        L.append(f"| {k}{' (not eligible)' if k > 5 else ''} | **{mean:.3f}** | {mn:.3f} ({r.idxmin()}) | "
                 + " | ".join(f"{r[b]:.3f}" for b in batches)
                 + f" | {'yes' if mean >= 0.85 else 'no'} | {'yes' if mn >= 0.75 else 'no'} | {'yes' if ok else 'no'} |")
    verdict = "PASS" if passing else "FAIL"
    L.append(f"\n### **R2 GATE: {verdict}**" + (f" (smallest qualifying k = {min(passing)})" if passing else "") + "\n")

    # ---- coverage vs k per batch ----
    L.append("## Coverage vs k per held-out batch (mean [10th-90th percentile over 100 runs])\n")
    L.append("| method | held-out | n pool | " + " | ".join(f"k={k}" for k in ks) + " |")
    L.append("|---|---|---|" + "---|" * len(ks))
    for meth in ("none", "i_bias", "ii_recal"):
        for b in batches:
            g = summ[(summ.method == meth) & (summ.heldout == b)].set_index("k")
            L.append(f"| {LAB[meth]} | {b} | {int(g.n_pool.iloc[0])} | " + " | ".join(
                f"{g.loc[k, 'coverage']:.3f} [{g.loc[k, 'cov_p10']:.2f}-{g.loc[k, 'cov_p90']:.2f}]" for k in ks) + " |")
    L.append("\nMean across the four batches:\n")
    L.append("| method | " + " | ".join(f"k={k}" for k in ks) + " |")
    L.append("|---|" + "---|" * len(ks))
    for meth in ("none", "i_bias", "ii_recal"):
        L.append(f"| {LAB[meth]} | " + " | ".join(
            f"{summ[(summ.method == meth) & (summ.k == k)].coverage.mean():.3f}" for k in ks) + " |")

    # ---- width / Winkler / bias ----
    L.append("\n## Width, Winkler score and remaining bias (log10 units; mean over 100 runs)\n")
    L.append("| method | held-out | k | n eval | coverage | mean width | Winkler | signed error | share of runs where (ii) changed q |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for b in batches:
        for k in ks:
            for meth in ("none", "i_bias", "ii_recal"):
                r = summ[(summ.method == meth) & (summ.heldout == b) & (summ.k == k)].iloc[0]
                L.append(f"| {LAB[meth]} | {b} | {k} | {int(r.n_eval)} | {r.coverage:.3f} | {r.width:.3f} | "
                         f"{r.winkler:.3f} | {r.signed_err:+.3f} | {'' if meth != 'ii_recal' else f'{r.share_q_changed:.2f}'} |")

    # ---- GPR ----
    g = pd.read_csv(os.path.join(r2, "gpr_runs.csv"))
    r1runs = pd.read_csv(os.path.join(r1, "pilot_runs.csv"))
    L.append("\n## Secondary: Gaussian-process regression, native 90% intervals (no conformal)\n")
    L.append("Kernel: ConstantKernel x RBF (isotropic) + WhiteKernel, standardised R1 features, trained on all "
             "training cells. Fitted kernels are identical across the 5 seeds within each split instance.\n")
    s1 = g[(g.split == "S1")]
    s1p = s1.groupby(["instance", "seed"]).apply(lambda d: d.coverage.iloc[0]).values
    L.append(f"* **S1 random:** mean pooled coverage {s1.coverage.mean():.3f} (sd {np.std(s1p, ddof=1):.3f}, "
             f"range {s1.coverage.min():.3f}-{s1.coverage.max():.3f}; 50 runs), mean width {s1.width.mean():.3f}, "
             f"Winkler {s1.winkler.mean():.3f}. For comparison, R1 split conformal LightGBM S1: "
             f"{r1runs[(r1runs.split == 'S1') & (r1runs.group_type == 'pooled') & (r1runs.model == 'lgbm') & (r1runs.method == 'a_split')].coverage.mean():.3f}, "
             f"width {r1runs[(r1runs.split == 'S1') & (r1runs.group_type == 'pooled') & (r1runs.model == 'lgbm') & (r1runs.method == 'a_split')].mean_width_log10.mean():.3f}.\n")
    r1in = pd.read_csv(os.path.join(r1, "r1_inrange.csv"))
    L.append("| S2 held-out | subset | n | GPR coverage | GPR width | GPR Winkler | GPR signed error | R1 split-conformal LightGBM coverage (same subset) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for b in batches:
        for sub in ("all", "in_range"):
            d = g[(g.split == "S2") & (g.instance == b) & (g.subset == sub)]
            ref = r1in[(r1in.model == "lgbm") & (r1in.method == "a_split") & (r1in.heldout_batch == b) & (r1in.subset == sub)]
            L.append(f"| {b} | {sub} | {int(d.n.iloc[0])} | **{d.coverage.mean():.3f}** | {d.width.mean():.3f} | "
                     f"{d.winkler.mean():.3f} | {d.signed_err.mean():+.3f} | {ref.coverage.iloc[0]:.3f} |")
    s2a = g[(g.split == "S2") & (g.subset == "all")]
    L.append(f"\nGPR S2 pooled coverage (all held-out cells, cell-weighted): "
             f"{(s2a.coverage * s2a.n).sum() / s2a.n.sum():.3f}; worst batch {s2a.groupby('instance').coverage.mean().min():.3f} "
             f"({s2a.groupby('instance').coverage.mean().idxmin()}).")
    open(os.path.join(r2, "r2_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))

    # ---- figure ----
    sty = {"none": ("#257de0", "o"), "i_bias": ("#f47230", "s"), "ii_recal": ("#00b894", "^")}
    fig, axes = plt.subplots(1, 4, figsize=(14, 4.2), sharey=True)
    for ax, b in zip(axes, batches):
        for j, meth in enumerate(("none", "i_bias", "ii_recal")):
            col, mk = sty[meth]
            g2 = summ[(summ.method == meth) & (summ.heldout == b)].sort_values("k")
            x = np.arange(len(ks)) + (j - 1) * 0.12
            ax.vlines(x, g2.cov_p10, g2.cov_p90, color=col, lw=2, alpha=0.45)
            ax.plot(x, g2.coverage, color=col, lw=2, marker=mk, ms=7, mec="white", mew=1.2,
                    label=LAB[meth] if b == batches[0] else None)
        ax.axhline(0.9, color="#555555", lw=1, ls="--")
        ax.axhline(0.75, color="#999999", lw=1, ls=":")
        n_pool = int(summ[summ.heldout == b].n_pool.iloc[0])
        ax.set_title(f"{b} held out (in-range pool n = {n_pool})", fontsize=10, loc="left")
        ax.set_xticks(range(len(ks)))
        ax.set_xticklabels([str(k) for k in ks])
        ax.set_xlabel("k labelled cells from the new batch", fontsize=9)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylim(0, 1.02)
    axes[0].set_ylabel("coverage on remaining in-range cells\n(line = mean of 100 runs, bar = 10th-90th pct)")
    axes[1].text(2.0, 0.875, "target 0.90", fontsize=8, color="#555555", va="top", ha="center")
    axes[1].text(2.0, 0.735, "per-batch floor 0.75", fontsize=8, color="#777777", va="top", ha="center")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(figdir, "coverage_vs_k.png"), dpi=160)
    print("figure written")


if __name__ == "__main__":
    main(*sys.argv[1:4])
