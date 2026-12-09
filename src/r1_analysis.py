"""Amendment R1 analysis: in-range vs out-of-range S2 coverage, bias, R1 gate, pilot comparison.

Usage: python src/r1_analysis.py <cells_csv> <r1_results_dir> <pilot_results_dir> <r1_fig_dir>
Writes: <r1_results_dir>/r1_inrange.csv, <r1_results_dir>/r1_report.md, <r1_fig_dir>/inrange_coverage.png
"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METHODS = [("lgbm", "a_split", "(a) split conformal, LightGBM"),
           ("enet", "a_split", "(a) split conformal, elastic net"),
           ("lgbm_quantile", "b_cqr", "(b) CQR, LightGBM quantiles")]


def f3(x):
    return "n/a" if pd.isna(x) else f"{x:.3f}"


def main(cells_csv, r1, pilot, figdir):
    os.makedirs(figdir, exist_ok=True)
    cells = pd.read_csv(cells_csv)
    pc = pd.read_csv(os.path.join(r1, "per_cell_runs.csv"))
    runs = pd.read_csv(os.path.join(r1, "pilot_runs.csv"))
    prun = pd.read_csv(os.path.join(pilot, "pilot_runs.csv"))

    # in-range flag for S2: training cells = all cells outside the held-out batch
    rng = {b: (cells[cells.batch != b].cycle_life.min(), cells[cells.batch != b].cycle_life.max())
           for b in sorted(cells.batch.unique())}
    life = cells.set_index("cell_id").cycle_life
    s2 = pc[(pc.split == "S2") & pc.applicable].copy()
    s2["cycle_life"] = s2.cell_id.map(life)
    s2["train_min"] = s2.instance.map(lambda b: rng[b][0])
    s2["train_max"] = s2.instance.map(lambda b: rng[b][1])
    s2["in_range"] = (s2.cycle_life >= s2.train_min) & (s2.cycle_life <= s2.train_max)
    s2["err"] = (s2.lo + s2.hi) / 2 - s2.y  # > 0: life over-predicted
    s2["above"] = s2.y > s2.hi
    s2["below"] = s2.y < s2.lo

    rows = []
    for m, me, _ in METHODS:
        for b in sorted(rng):
            g = s2[(s2.model == m) & (s2.method == me) & (s2.instance == b)]
            for subset, gg in (("all", g), ("in_range", g[g.in_range]), ("out_of_range", g[~g.in_range])):
                n_cells = gg.cell_id.nunique()
                miss = gg[~gg.covered]
                rows.append(dict(model=m, method=me, heldout_batch=b, subset=subset,
                                 train_life_min=rng[b][0], train_life_max=rng[b][1],
                                 n_cells=n_cells, n_cell_runs=len(gg),
                                 coverage=gg.covered.mean() if len(gg) else np.nan,
                                 seed_min=gg.groupby("seed").covered.mean().min() if len(gg) else np.nan,
                                 seed_max=gg.groupby("seed").covered.mean().max() if len(gg) else np.nan,
                                 mean_signed_err_log10=gg.err.mean() if len(gg) else np.nan,
                                 share_miss_true_above=miss.above.mean() if len(miss) else np.nan,
                                 share_miss_true_below=miss.below.mean() if len(miss) else np.nan,
                                 mean_half_width_log10=((gg.hi - gg.lo) / 2).mean() if len(gg) else np.nan))
    t = pd.DataFrame(rows)
    t.to_csv(os.path.join(r1, "r1_inrange.csv"), index=False)

    # ---- gate ----
    s1 = runs[(runs.split == "S1") & (runs.group_type == "pooled") & (runs.model == "lgbm") & (runs.method == "a_split")]
    s1_mean = s1.coverage.mean()
    c1 = 0.87 <= s1_mean <= 0.93
    gi = t[(t.model == "lgbm") & (t.method == "a_split") & (t.subset == "in_range")]
    elig = gi[gi.n_cells >= 15]
    hits = elig[elig.coverage < 0.80]
    c2 = len(hits) > 0
    L = ["# Amendment R1 results (pre-registered in docs/amendment_r1.md)\n",
         "R1: IR2 and IR100_minus_IR2 dropped for all cells (12 features). "
         "R2: S2 coverage also on held-out cells whose cycle life lies in the training range.\n",
         "## R1 gate (method (a) split conformal, LightGBM)\n",
         "| criterion | threshold | observed | met |", "|---|---|---|---|",
         f"| 1. S1 mean pooled coverage under R1 ({len(s1)} runs) | 0.87-0.93 | **{s1_mean:.3f}** "
         f"(sd {s1.coverage.std():.3f}, range {s1.coverage.min():.3f}-{s1.coverage.max():.3f}) | {'yes' if c1 else 'no'} |"]
    for _, r in gi.iterrows():
        ok = r.n_cells >= 15 and r.coverage < 0.80
        L.append(f"| 2. S2 held-out {r.heldout_batch}: in-range coverage (in-range n / batch n) | < 0.80 with n >= 15 | "
                 f"**{f3(r.coverage)}** (n = {r.n_cells} / {int(t[(t.model == 'lgbm') & (t.method == 'a_split') & (t.subset == 'all') & (t.heldout_batch == r.heldout_batch)].n_cells.iloc[0])}; "
                 f"training range {r.train_life_min}-{r.train_life_max} cycles) | {'yes' if ok else 'no'} |")
    L.append(f"\nCriterion 2 needs at least one 'yes' row: {len(hits)} batch(es) qualify"
             f"{' (' + ', '.join(hits.heldout_batch) + ')' if len(hits) else ''}.")
    verdict = "PASS" if (c1 and c2) else "FAIL"
    L.append(f"\n### **R1 GATE: {verdict}**\n")
    L.append("PASS = the batch-shift failure is not just label extrapolation or the b4 data bug; "
             "FAIL = it mostly was.\n")

    # ---- secondary: in-range vs out-of-range, bias ----
    L.append("## Secondary: S2 coverage by subset and bias (mean over 5 seeds)\n")
    L.append("Signed error = interval midpoint - true log10 life (> 0 = life over-predicted). "
             "'miss above/below' = share of misses with the true value above/below the interval.\n")
    L.append("| method | held-out | subset | n cells | coverage [seed min-max] | signed error log10 | miss above / below | half-width log10 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for m, me, lab in METHODS:
        for _, r in t[(t.model == m) & (t.method == me)].iterrows():
            if r.n_cells == 0:
                L.append(f"| {lab} | {r.heldout_batch} | {r.subset} | 0 | n/a | | | |")
                continue
            L.append(f"| {lab} | {r.heldout_batch} | {r.subset} | {r.n_cells} | {f3(r.coverage)} [{f3(r.seed_min)}-{f3(r.seed_max)}] | "
                     f"{r.mean_signed_err_log10:+.3f} | {f3(r.share_miss_true_above)} / {f3(r.share_miss_true_below)} | "
                     f"{f3(r.mean_half_width_log10)} |")

    # ---- comparison with pilot ----
    L.append("\n## Secondary: R1 (no IR features) vs pilot, all subsets\n")
    L.append("Coverage is cell-weighted over runs (same definition as the pilot report); n = test cells per run.\n")
    L.append("| split | method | group | n | pilot coverage | R1 coverage | pilot width log10 | R1 width log10 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for sp in ("S1", "S2", "S3"):
        for m, me, lab in METHODS + [("lgbm", "c_mondrian_batch", "(c) Mondrian, LightGBM")]:
            gt = ["pooled"] + (["batch"] if sp == "S1" else ["heldout"])
            for g_t in gt:
                a = prun[(prun.split == sp) & (prun.group_type == g_t) & (prun.model == m) & (prun.method == me)]
                b = runs[(runs.split == sp) & (runs.group_type == g_t) & (runs.model == m) & (runs.method == me)]
                for grp in sorted(b.group.unique()):
                    aa, bb = a[a.group == grp], b[b.group == grp]
                    if bb.coverage.isna().all():
                        continue
                    n = bb.n_test.mean()

                    def cov(d):  # cell-weighted, as in the pilot report
                        d = d[d.n_applicable > 0]
                        return (d.coverage * d.n_applicable).sum() / d.n_applicable.sum() if len(d) else np.nan
                    L.append(f"| {sp} | {lab} | {g_t}:{grp} | {n:.1f} | {f3(cov(aa))} | {f3(cov(bb))} | "
                             f"{f3(aa.mean_width_log10.mean())} | {f3(bb.mean_width_log10.mean())} |")
    open(os.path.join(r1, "r1_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))

    # ---- figure: S2 coverage by subset ----
    subs = [("all", "#257de0", "o", "all held-out cells"),
            ("in_range", "#f47230", "s", "in-range (life within training range)"),
            ("out_of_range", "#00b894", "^", "out-of-range")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), sharey=True)
    for ax, (m, me, lab) in zip(axes, METHODS):
        batches = sorted(rng)
        for j, (sub, col, mk, sl) in enumerate(subs):
            for i, b in enumerate(batches):
                r = t[(t.model == m) & (t.method == me) & (t.heldout_batch == b) & (t.subset == sub)].iloc[0]
                if r.n_cells == 0:
                    continue
                x = i + (j - 1) * 0.24
                ax.vlines(x, r.seed_min, r.seed_max, color=col, lw=2, alpha=0.5)
                ax.plot(x, r.coverage, marker=mk, color=col, ms=8, mec="white", mew=1.5, ls="none",
                        label=sl if i == 0 else None)
                ax.text(x, -0.07, f"{r.n_cells}", ha="center", fontsize=7, color="#555555")
        ax.axhline(0.9, color="#555555", lw=1, ls="--")
        ax.axhline(0.8, color="#999999", lw=1, ls=":")
        ax.set_xticks(range(len(batches)))
        ax.set_xticklabels([f"{b} held out" for b in batches], fontsize=9)
        ax.set_xlim(-0.6, len(batches) - 0.4)
        ax.set_title(lab, fontsize=10, loc="left")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylim(-0.12, 1.04)
    axes[0].set_ylabel("S2 coverage of 90% interval, R1 features\n(marker = pooled over seeds, bar = seed range)")
    axes[0].text(-0.55, 0.905, "target 0.90", fontsize=8, color="#555555", va="bottom")
    axes[0].text(-0.55, 0.805, "gate 0.80", fontsize=8, color="#777777", va="bottom")
    axes[0].text(-0.55, -0.11, "n cells:", fontsize=7, color="#555555")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(figdir, "inrange_coverage.png"), dpi=160)
    print("figure written")


if __name__ == "__main__":
    main(*sys.argv[1:5])
