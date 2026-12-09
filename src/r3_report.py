"""Amendment R3 summary, gate, tables and figure.

Usage: python src/r3_report.py <r3_dir> <fig_dir>
Writes: <r3_dir>/r3_summary.csv, <r3_dir>/r3_report.md, <fig_dir>/coverage_vs_k.png
"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB = {"none": "(0) no correction", "i_bias": "(i) bias correction", "ii_recal": "(ii) recal., in-sample",
       "iii_honest": "(iii) recal., honest", "iv_batch": "(iv) batch-effect conformal",
       "none_iv_model": "(0-iv) no correction, all-source model"}
ORDER = ["none", "none_iv_model", "i_bias", "ii_recal", "iii_honest", "iv_batch"]


def main(r3, figdir):
    os.makedirs(figdir, exist_ok=True)
    runs = pd.read_csv(os.path.join(r3, "r3_runs.csv"))
    summ = (runs.groupby(["method", "heldout", "k"])
            .agg(n_runs=("coverage", "size"), n_pool=("n_pool", "first"), n_eval=("n_eval", "first"),
                 coverage=("coverage", "mean"), cov_p10=("coverage", lambda s: s.quantile(0.1)),
                 cov_p90=("coverage", lambda s: s.quantile(0.9)), width=("width", "mean"),
                 winkler=("winkler", "mean"), signed_err=("signed_err", "mean"), q=("q", "mean"))
            .reset_index())
    summ.to_csv(os.path.join(r3, "r3_summary.csv"), index=False)
    batches = sorted(summ.heldout.unique())
    ks = sorted(summ.k.unique())

    def cell(meth, b, k, col="coverage", d=3):
        r = summ[(summ.method == meth) & (summ.heldout == b) & (summ.k == k)]
        return "n/a" if r.empty else f"{r[col].iloc[0]:.{d}f}"

    L = ["# Amendment R3 results (pre-registered in docs/amendment_r3.md)\n",
         "S2 batch held out, R1 features, in-range cells; k labelled cells from the held-out batch, evaluation on the "
         "remaining in-range cells. Means over 5 seeds x 20 draws = 100 runs. (0), (i), (ii) reproduce R2 exactly "
         "(6,000/6,000 rows, max deviation 1e-15).\n",
         "## R3 gate: method (iv) batch-effect conformal, k <= 5\n",
         "| k | mean in-range coverage (4 batches) | min batch (which) | b1 | b2 | b3 | b4 | mean >= 0.85 | every batch >= 0.80 | k satisfies gate |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    passing = []
    for k in ks:
        r = summ[(summ.method == "iv_batch") & (summ.k == k)].set_index("heldout").coverage
        mean, mn = r.mean(), r.min()
        ok = k <= 5 and mean >= 0.85 and mn >= 0.80
        if ok:
            passing.append(k)
        L.append(f"| {k}{' (not eligible)' if k > 5 else ''} | **{mean:.3f}** | {mn:.3f} ({r.idxmin()}) | "
                 + " | ".join(f"{r[b]:.3f}" for b in batches)
                 + f" | {'yes' if mean >= 0.85 else 'no'} | {'yes' if mn >= 0.80 else 'no'} | {'yes' if ok else 'no'} |")
    L.append(f"\n### **R3 GATE: {'PASS' if passing else 'FAIL'}**"
             + (f" (smallest qualifying k = {min(passing)})" if passing else "") + "\n")

    L.append("## Mean across the four batches\n")
    L.append("| method | " + " | ".join(f"k={k} cov / width / Winkler" for k in ks) + " |")
    L.append("|---|" + "---|" * len(ks))
    for meth in ORDER:
        parts = []
        for k in ks:
            g = summ[(summ.method == meth) & (summ.k == k)]
            parts.append("n/a" if g.empty else f"{g.coverage.mean():.3f} / {g.width.mean():.3f} / {g.winkler.mean():.3f}")
        L.append(f"| {LAB[meth]} | " + " | ".join(parts) + " |")

    for col, title in (("coverage", "Coverage"), ("width", "Mean width (log10)"), ("winkler", "Mean Winkler score (log10)")):
        L.append(f"\n## {title} vs k per held-out batch\n")
        extra = " [10th-90th pct]" if col == "coverage" else ""
        L.append(f"| method | held-out | n pool | " + " | ".join(f"k={k}" for k in ks) + " |")
        L.append("|---|---|---|" + "---|" * len(ks))
        for meth in ORDER:
            for b in batches:
                n_pool = int(summ[summ.heldout == b].n_pool.iloc[0])
                vals = []
                for k in ks:
                    v = cell(meth, b, k, col)
                    if col == "coverage" and v != "n/a":
                        v += f" [{cell(meth, b, k, 'cov_p10', 2)}-{cell(meth, b, k, 'cov_p90', 2)}]"
                    vals.append(v)
                L.append(f"| {LAB[meth]} | {b} | {n_pool} | " + " | ".join(vals) + " |")

    L.append("\n## Remaining signed error (interval centre - true, log10) per batch, mean over runs\n")
    L.append("| method | held-out | " + " | ".join(f"k={k}" for k in ks) + " |")
    L.append("|---|---|" + "---|" * len(ks))
    for meth in ("none", "none_iv_model", "i_bias", "iv_batch"):
        for b in batches:
            L.append(f"| {LAB[meth]} | {b} | " + " | ".join(
                ("n/a" if cell(meth, b, k, 'signed_err') == "n/a" else f"{float(cell(meth, b, k, 'signed_err')):+.3f}")
                for k in ks) + " |")

    p = pd.read_csv(os.path.join(r3, "r3_iv_params.csv"))
    L.append("\n## (iv) parameters per held-out batch (mean over 5 seeds)\n")
    L.append("| held-out | source cells | q_w (within-batch) | sigma_w | half-width k=1 | k=3 | k=5 | q_src (R2 base) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for b, g in p.groupby("heldout"):
        qw, sw = g.q_w.mean(), g.sigma_w.mean()
        L.append(f"| {b} | {int(g.n_source.iloc[0])} | {qw:.3f} | {sw:.3f} | "
                 + " | ".join(f"{(g.q_w + 1.6448536269514722 * g.sigma_w / np.sqrt(k)).mean():.3f}" for k in (1, 3, 5))
                 + f" | {g.q_src.mean():.3f} |")
    open(os.path.join(r3, "r3_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))

    # ---- figure ----
    sty = {"i_bias": ("#257de0", "o"), "ii_recal": ("#f47230", "s"), "iii_honest": ("#00b894", "^"),
           "iv_batch": ("#f2a600", "D")}
    fig, axes = plt.subplots(1, 4, figsize=(14, 4.3), sharey=True)
    for ax, b in zip(axes, batches):
        for j, meth in enumerate(sty):
            col, mk = sty[meth]
            g = summ[(summ.method == meth) & (summ.heldout == b)].sort_values("k")
            x = np.array([ks.index(k) for k in g.k]) + (j - 1.5) * 0.1
            ax.vlines(x, g.cov_p10, g.cov_p90, color=col, lw=2, alpha=0.4)
            ax.plot(x, g.coverage, color=col, lw=2, marker=mk, ms=7, mec="white", mew=1.2,
                    label=LAB[meth] if b == batches[0] else None)
        ax.axhline(0.9, color="#555555", lw=1, ls="--")
        ax.axhline(0.8, color="#999999", lw=1, ls=":")
        ax.set_title(f"{b} held out (in-range pool n = {int(summ[summ.heldout == b].n_pool.iloc[0])})",
                     fontsize=10, loc="left")
        ax.set_xticks(range(len(ks)))
        ax.set_xticklabels([str(k) for k in ks])
        ax.set_xlabel("k labelled cells from the new batch", fontsize=9)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylim(0.3, 1.02)
    axes[0].set_ylabel("coverage on remaining in-range cells\n(line = mean of 100 runs, bar = 10th-90th pct)")
    axes[1].text(2.0, 0.45, "dashed: target 0.90\ndotted: per-batch floor 0.80", fontsize=8, color="#555555",
                 ha="center", va="center")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(figdir, "coverage_vs_k.png"), dpi=160)
    print("figure written")


if __name__ == "__main__":
    main(*sys.argv[1:3])
