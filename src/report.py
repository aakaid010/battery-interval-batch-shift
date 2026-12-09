"""Aggregate results, evaluate the pre-registered gate, draw the figure.

Usage: python -I src/report.py <results_dir> <figures_dir>
Writes: <results_dir>/gate_and_tables.md, <results_dir>/per_cell.csv, <figures_dir>/coverage_by_group.png
"""
import os, sys
import numpy as np
import pandas as pd
from scipy.stats import binom
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METHODS = [("lgbm", "a_split"), ("enet", "a_split"), ("lgbm_quantile", "b_cqr"),
           ("lgbm", "c_mondrian_batch"), ("enet", "c_mondrian_batch")]


def fmt(x, d=3):
    return "n/a" if pd.isna(x) else f"{x:.{d}f}"


def group_table(runs, split, model, method):
    g = runs[(runs.split == split) & (runs.model == model) & (runs.method == method)]
    gt = "heldout" if split != "S1" else None
    if gt:
        g = g[g.group_type == gt]
    agg = g.groupby("group").agg(n_test=("n_test", "first"), n_app=("n_applicable", "mean"),
                                 cov=("coverage", "mean"), cov_min=("coverage", "min"), cov_max=("coverage", "max"),
                                 width=("mean_width_log10", "mean"), wcyc=("median_width_cycles", "mean"),
                                 n_inf=("n_infinite", "sum"), n_cal=("n_cal", "first"))
    return agg


def main(res, figdir):
    os.makedirs(figdir, exist_ok=True)
    runs = pd.read_csv(os.path.join(res, "pilot_runs.csv"))
    pc = pd.read_csv(os.path.join(res, "per_cell_runs.csv"))
    L = []

    # per-cell coverage
    pcc = (pc[pc.applicable].groupby(["split", "model", "method", "cell_id", "batch", "pcluster"])
           .agg(n_runs=("covered", "size"), per_cell_coverage=("covered", "mean"), y=("y", "first")).reset_index())
    pcc.to_csv(os.path.join(res, "per_cell.csv"), index=False)

    # ---- Gate ----
    s1 = runs[(runs.split == "S1") & (runs.group_type == "pooled") & (runs.model == "lgbm") & (runs.method == "a_split")]
    s1_mean = s1.coverage.mean()
    c1 = 0.87 <= s1_mean <= 0.93
    worst = {}
    for sp in ("S2", "S3"):
        t = group_table(runs, sp, "lgbm", "a_split")
        worst[sp] = (t["cov"].min(), t["cov"].idxmin(), int(t.loc[t["cov"].idxmin(), "n_test"]))
    c2 = min(worst["S2"][0], worst["S3"][0]) < 0.80
    L.append("## Gate (method (a) split conformal, LightGBM)\n")
    L.append("| criterion | threshold | observed | met |")
    L.append("|---|---|---|---|")
    L.append(f"| 1. S1 mean pooled coverage (10 repeats x 5 seeds = {len(s1)} runs) | 0.87-0.93 | "
             f"{s1_mean:.3f} (sd {s1.coverage.std():.3f}, range {s1.coverage.min():.3f}-{s1.coverage.max():.3f}) | {'yes' if c1 else 'no'} |")
    for sp in ("S2", "S3"):
        w = worst[sp]
        L.append(f"| 2. {sp} worst-group coverage | < 0.80 | {w[0]:.3f} ({w[1]}, n={w[2]}) | {'yes' if w[0] < 0.8 else 'no'} |")
    L.append(f"\n**GATE: {'PASS' if (c1 and c2) else 'FAIL'}** (criterion 1 {'met' if c1 else 'not met'}; "
             f"criterion 2 {'met' if c2 else 'not met'})\n")

    # ---- Pooled summary per split/method ----
    L.append("## Summary by split and method\n")
    L.append("Coverage = mean over runs; worst group = min over groups of seed-averaged group coverage. "
             "Width = mean interval width in log10(cycles) (finite only); cycles = mean of per-run median width in cycles.\n")
    L.append("| split | model | method | pooled coverage | worst group (n) | mean width log10 | median width (cycles) | infinite intervals | cells n/a |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for sp in ("S1", "S2", "S3"):
        for m, me in METHODS:
            p = runs[(runs.split == sp) & (runs.group_type == "pooled") & (runs.model == m) & (runs.method == me)]
            if p.empty:
                continue
            if sp == "S1":
                gb = runs[(runs.split == sp) & (runs.group_type == "batch") & (runs.model == m) & (runs.method == me)]
                t = gb.groupby("group").agg(cov=("coverage", "mean"), n=("n_test", "sum"))
                t["n"] = t["n"] / 50  # average test cells per run
                wg = f"{fmt(t['cov'].min())} (batch {t['cov'].idxmin()}, ~{t.loc[t['cov'].idxmin(), 'n']:.1f}/run)"
            else:
                t = group_table(runs, sp, m, me)
                if t["cov"].notna().any():
                    wg = f"{fmt(t['cov'].min())} ({t['cov'].idxmin()}, n={int(t.loc[t['cov'].idxmin(), 'n_test'])})"
                else:
                    wg = "n/a"
            napp = int((p.n_test - p.n_applicable).sum())
            pooled = (p.coverage * p.n_applicable).sum() / p.n_applicable.sum() if p.n_applicable.sum() else np.nan
            L.append(f"| {sp} | {m} | {me} | {fmt(pooled)} | {wg} | {fmt(p.mean_width_log10.mean())} | "
                     f"{fmt(p.median_width_cycles.mean(), 0)} | {int(p.n_infinite.sum())} | {napp} |")

    # ---- Group tables S2/S3 ----
    for sp in ("S2", "S3"):
        L.append(f"\n## {sp}: per held-out group\n")
        L.append("Coverage is the mean over 5 seeds (min-max across seeds in brackets). Per-cell: mean per-cell coverage; "
                 "cells<0.5 = cells covered in fewer than half of the seeds. p = one-sided binomial P(X <= k | n, 0.9) "
                 "with k = round(mean coverage x n).\n")
        L.append("| group | model | method | n test | n cal | coverage [min-max] | mean width log10 | median width cycles | inf | per-cell mean | cells<0.5 | p |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for m, me in METHODS:
            t = group_table(runs, sp, m, me)
            for gname, r in t.iterrows():
                cc = pcc[(pcc.split == sp) & (pcc.model == m) & (pcc.method == me)]
                cells = pc[(pc.split == sp) & (pc.instance == gname)].cell_id.unique()
                cc = cc[cc.cell_id.isin(cells)]
                if pd.isna(r["cov"]):
                    L.append(f"| {gname} | {m} | {me} | {int(r.n_test)} | {int(r.n_cal)} | n/a (batch unseen) | | | | | | |")
                    continue
                n = int(r.n_app)
                k = int(round(r["cov"] * n))
                p = binom.cdf(k, n, 0.9)
                L.append(f"| {gname} | {m} | {me} | {int(r.n_test)} | {int(r.n_cal)} | {fmt(r['cov'])} [{fmt(r.cov_min, 2)}-{fmt(r.cov_max, 2)}] | "
                         f"{fmt(r.width)} | {fmt(r.wcyc, 0)} | {int(r.n_inf)} | {fmt(cc.per_cell_coverage.mean())} | "
                         f"{int((cc.per_cell_coverage < 0.5).sum())} | {p:.3g} |")

    # ---- S1 per group ----
    L.append("\n## S1 (random split): coverage within groups of the random test set\n")
    L.append("Mean over 50 runs of within-group coverage; n = mean test cells of that group per run.\n")
    L.append("| group type | group | model | method | n/run | coverage | per-cell mean | cells<0.5 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for m, me in [("lgbm", "a_split"), ("lgbm_quantile", "b_cqr"), ("lgbm", "c_mondrian_batch")]:
        for gt in ("batch", "pcluster"):
            g = runs[(runs.split == "S1") & (runs.group_type == gt) & (runs.model == m) & (runs.method == me)]
            for gname, gg in g.groupby("group"):
                cc = pcc[(pcc.split == "S1") & (pcc.model == m) & (pcc.method == me)]
                cc = cc[(cc.batch == gname) if gt == "batch" else (cc.pcluster == int(gname.replace("cluster", "")))]
                L.append(f"| {gt} | {gname} | {m} | {me} | {gg.n_test.sum() / 50:.1f} | {fmt(gg.coverage.mean())} | "
                         f"{fmt(cc.per_cell_coverage.mean())} | {int((cc.per_cell_coverage < 0.5).sum())} |")

    open(os.path.join(res, "gate_and_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

    # ---- Figure ----
    styles = {("lgbm", "a_split"): ("#257de0", "o", "(a) split conformal, LightGBM"),
              ("lgbm_quantile", "b_cqr"): ("#f47230", "s", "(b) CQR, LightGBM quantiles"),
              ("lgbm", "c_mondrian_batch"): ("#00b894", "^", "(c) Mondrian by batch, LightGBM")}
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), sharey=True, gridspec_kw={"width_ratios": [4, 4, 5]})
    panels = [("S1", "S1 random 70/30: within-batch coverage"), ("S2", "S2 batch held out"),
              ("S3", "S3 protocol cluster held out")]
    for ax, (sp, title) in zip(axes, panels):
        if sp == "S1":
            groups = sorted(runs[(runs.split == "S1") & (runs.group_type == "batch")].group.unique())
        else:
            groups = sorted(runs[(runs.split == sp) & (runs.group_type == "heldout")].group.unique())
        for j, key in enumerate(styles):
            col, mk, lab = styles[key]
            if sp == "S1":
                g = runs[(runs.split == "S1") & (runs.group_type == "batch") & (runs.model == key[0]) & (runs.method == key[1])]
            else:
                g = runs[(runs.split == sp) & (runs.group_type == "heldout") & (runs.model == key[0]) & (runs.method == key[1])]
            for i, gname in enumerate(groups):
                v = g[g.group == gname].coverage.dropna()
                if v.empty:
                    continue
                x = i + (j - 1) * 0.22
                ax.vlines(x, v.min(), v.max(), color=col, lw=2, alpha=0.5)
                ax.plot(x, v.mean(), marker=mk, color=col, ms=8, mec="white", mew=1.5, ls="none",
                        label=lab if i == 0 else None)
        ax.axhline(0.9, color="#555555", lw=1, ls="--")
        ax.axhline(0.8, color="#999999", lw=1, ls=":")
        if sp == "S1":
            ns = [runs[(runs.split == "S1") & (runs.group_type == "batch") & (runs.group == gname) &
                       (runs.model == "lgbm") & (runs.method == "a_split")].n_test.mean() for gname in groups]
            labels = [f"{gname}\n~{n:.0f}" for gname, n in zip(groups, ns)]
        else:
            ns = [int(runs[(runs.split == sp) & (runs.group == gname)].n_test.iloc[0]) for gname in groups]
            labels = [f"{gname.replace('cluster', 'C')}\nn={n}" for gname, n in zip(groups, ns)]
        ax.set_xticks(range(len(groups)))
        ax.set_xlim(-0.6, len(groups) - 0.4)
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_title(title, fontsize=10, loc="left")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("coverage of 90% interval\n(marker = mean over seeds/repeats, bar = range)")
    axes[0].set_ylim(-0.02, 1.04)
    axes[0].text(-0.45, 0.905, "target 0.90", fontsize=8, color="#555555", va="bottom")
    axes[0].text(-0.45, 0.805, "gate 0.80", fontsize=8, color="#777777", va="bottom")
    axes[1].text(0.98, 0.02, "(c) n/a in S2: held-out batch\nnever in calibration", transform=axes[1].transAxes,
                 fontsize=7.5, ha="right", va="bottom", color="#555555")
    axes[0].set_xlabel("batch (~test cells per run)", fontsize=9)
    axes[1].set_xlabel("held-out batch (n test cells)", fontsize=9)
    axes[2].set_xlabel("held-out protocol cluster (n test cells)", fontsize=9)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(figdir, "coverage_by_group.png"), dpi=160)
    print("figure written")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
