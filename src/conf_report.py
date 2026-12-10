"""Confirmatory gate, overall verdict, tables and figure.

Usage: python src/conf_report.py <conf_results_dir> <fig_dir> <dataset> [<dataset> ...]
Writes: <dir>/<ds>/summary.csv, <dir>/confirmatory_report.md, <fig_dir>/coverage_vs_k.png
"""
import json, os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

M = ["a_none", "i_bias", "iii_honest", "iv_batch"]
LAB = {"a_none": "(a) no correction", "i_bias": "(i) bias correction", "iii_honest": "(iii) honest recal. [primary]",
       "iv_batch": "(iv) batch-effect conformal"}
STY = {"a_none": ("#257de0", "o"), "i_bias": ("#f47230", "s"), "iii_honest": ("#00b894", "^"), "iv_batch": ("#f2a600", "D")}


def f3(x):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.3f}"


def gate(runs):
    r5 = runs[runs.k == 5]
    groups = sorted(r5.group.unique())
    out = dict(groups=groups, n_groups=len(groups))
    if len(groups) < 2:
        out.update(c1=False, c2=False, c3=False, gate=False, a_fails=False, reason="< 2 groups evaluable at k = 5")
        return out
    cov = r5[r5.method == "iii_honest"].groupby("group").coverage.mean()
    acov = r5[r5.method == "a_none"].groupby("group").coverage.mean()
    out["iii_cov"], out["a_cov"] = cov.to_dict(), acov.to_dict()
    out["mean_cov"], out["min_cov"] = cov.mean(), cov.min()
    out["c1"] = 0.85 <= out["mean_cov"] <= 0.95
    out["c2"] = out["min_cov"] >= 0.80
    piv = r5[r5.method.isin(["a_none", "iii_honest"])].pivot_table(index=["group", "seed", "draw"], columns="method",
                                                                    values="width")
    fin = piv[np.isfinite(piv.a_none) & np.isfinite(piv.iii_honest)]
    out["n_inf_a"] = int((~r5[r5.method == "a_none"].finite).sum())
    out["n_inf_iii"] = int((~r5[r5.method == "iii_honest"].finite).sum())
    out["n_runs_group"] = int(len(piv) / len(groups))
    if fin.index.get_level_values(0).nunique() < len(groups):
        out.update(width_iii=np.nan, width_a=np.nan, ratio=np.nan, c3=False)
    else:
        w = fin.groupby(level=0).mean()
        out["width_iii"], out["width_a"] = w.iii_honest.mean(), w.a_none.mean()
        out["ratio"] = out["width_iii"] / out["width_a"]
        out["c3"] = out["ratio"] <= 1.3
        out["n_finite_runs"] = int(len(fin))
    out["gate"] = out["c1"] and out["c2"] and out["c3"]
    out["a_fails"] = bool((acov < 0.80).any())
    return out


def main(root, figdir, *datasets):
    os.makedirs(figdir, exist_ok=True)
    L = ["# Confirmatory test (frozen protocol: docs/protocol_confirmatory.md)\n",
         "MATR was the development dataset. Datasets and groups were fixed from metadata only "
         "(docs/inventory_confirmatory.md). Means over 5 seeds x 20 draws = 100 runs per (group, k, method). "
         "Small groups give noisy coverage: with n evaluation cells, one cell moves coverage by 1/n.\n"]
    results = {}
    for ds in datasets:
        d = os.path.join(root, ds)
        runs = pd.read_csv(os.path.join(d, "runs.csv")) if os.path.getsize(os.path.join(d, "runs.csv")) > 5 else pd.DataFrame()
        folds = pd.read_csv(os.path.join(d, "folds.csv")) if os.path.getsize(os.path.join(d, "folds.csv")) > 5 else pd.DataFrame()
        cells = pd.read_csv(os.path.join(d, "cells.csv"))
        feats = json.load(open(os.path.join(d, "features.json")))
        L.append(f"## {ds}\n")
        L.append(f"Kept cells {len(cells)}; features ({len(feats['features'])}): {', '.join(feats['features'])}. "
                 + " ".join(feats["notes"]))
        L.append("\nGroups: " + ", ".join(f"{g} {n}" for g, n in cells.group.value_counts().sort_index().items())
                 + " (kept cells).\n")
        if runs.empty:
            L.append("**Not evaluable** (fewer than 2 groups with >= 8 kept cells). Gate: FAIL.\n")
            results[ds] = dict(gate=False, a_fails=False)
            continue
        L.append("| held-out group | n group | training range (cycles) | in-range pool n | out-of-range n | n eval at k=5 |")
        L.append("|---|---|---|---|---|---|")
        for _, f in folds.iterrows():
            ne = runs[(runs.group == f.group) & (runs.k == 5)].n_eval
            L.append(f"| {f.group} | {f.n_group} | {f.train_life_min}-{f.train_life_max} | {f.n_pool} | {f.n_out_of_range} | "
                     f"{int(ne.iloc[0]) if len(ne) else 'n/a (pool < 8)'} |")
        summ = (runs.groupby(["method", "group", "k"])
                .agg(n_eval=("n_eval", "first"), coverage=("coverage", "mean"),
                     p10=("coverage", lambda s: s.quantile(0.1)), p90=("coverage", lambda s: s.quantile(0.9)),
                     width=("width", lambda s: s[np.isfinite(s)].mean()), winkler=("winkler", lambda s: s[np.isfinite(s)].mean()),
                     n_inf=("finite", lambda s: int((~s).sum())), signed_err=("signed_err", "mean"))
                .reset_index())
        summ.to_csv(os.path.join(d, "summary.csv"), index=False)
        G = gate(runs)
        results[ds] = dict(G, summ=summ)
        L.append(f"\n### Gate, {ds} (method (iii), k = 5)\n")
        L.append("| criterion | threshold | observed | met |")
        L.append("|---|---|---|---|")
        if G["n_groups"] < 2:
            L.append(f"| groups evaluable at k = 5 | >= 2 | {G['n_groups']} | no |")
        else:
            gc = ", ".join(f"{g} {G['iii_cov'][g]:.3f}" for g in G["groups"])
            L.append(f"| 1. mean in-range coverage over {G['n_groups']} groups | 0.85-0.95 | **{G['mean_cov']:.3f}** ({gc}) | {'yes' if G['c1'] else 'no'} |")
            L.append(f"| 2. every group | >= 0.80 | min **{G['min_cov']:.3f}** | {'yes' if G['c2'] else 'no'} |")
            L.append(f"| 3. width (iii) / width (a) | <= 1.3 | **{f3(G['ratio'])}** ({f3(G['width_iii'])} / {f3(G['width_a'])}; "
                     f"infinite intervals: (a) {G['n_inf_a']}, (iii) {G['n_inf_iii']} of {G['n_groups'] * 100} runs) | {'yes' if G['c3'] else 'no'} |")
            ac = ", ".join(f"{g} {G['a_cov'][g]:.3f}" for g in G["groups"])
            L.append(f"| (a) fails: some group < 0.80 | required for overall | ({ac}) | {'yes' if G['a_fails'] else 'no'} |")
        L.append(f"\n**{ds} gate: {'PASS' if G['gate'] else 'FAIL'}**; (a) fails: {'yes' if G['a_fails'] else 'no'}\n")
        for col, title in (("coverage", "Coverage [10th-90th pct]"), ("width", "Mean width (log10, finite intervals)"),
                           ("winkler", "Mean Winkler score (log10, finite intervals)")):
            L.append(f"\n#### {ds}: {title} vs k\n")
            L.append("| method | group | n eval (k=2/3/5/8) | k=2 | k=3 | k=5 | k=8 |")
            L.append("|---|---|---|---|---|---|---|")
            for m in M:
                for g in sorted(summ.group.unique()):
                    s = summ[(summ.method == m) & (summ.group == g)].set_index("k")
                    ne = "/".join(str(int(s.loc[k, "n_eval"])) if k in s.index else "-" for k in (2, 3, 5, 8))
                    vals = []
                    for k in (2, 3, 5, 8):
                        if k not in s.index:
                            vals.append("n/a")
                        elif col == "coverage":
                            vals.append(f"{s.loc[k, 'coverage']:.3f} [{s.loc[k, 'p10']:.2f}-{s.loc[k, 'p90']:.2f}]"
                                        + (f" ({int(s.loc[k, 'n_inf'])} inf)" if s.loc[k, "n_inf"] else ""))
                        else:
                            vals.append(f3(s.loc[k, col]))
                    L.append(f"| {LAB[m]} | {g} | {ne} | " + " | ".join(vals) + " |")

    passed = [ds for ds in datasets if results[ds]["gate"] and results[ds]["a_fails"]]
    L.insert(2, "## Overall verdict\n")
    tbl = ["| dataset | gate (iii, k=5) | (a) fails | counts toward PASS |", "|---|---|---|---|"]
    for ds in datasets:
        r = results[ds]
        tbl.append(f"| {ds} | {'PASS' if r['gate'] else 'FAIL'} | {'yes' if r['a_fails'] else 'no'} | {'yes' if ds in passed else 'no'} |")
    verdict = "PASS" if len(passed) >= 2 else "FAIL"
    tbl.append(f"\n### **OVERALL: {verdict}** ({len(passed)} of {len(datasets)} datasets satisfy gate + (a) failure; 2 needed)\n")
    for i, t in enumerate(tbl):
        L.insert(3 + i, t)
    open(os.path.join(root, "confirmatory_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))

    # figure: rows = datasets, cols = groups
    ncol = max(len(results[ds].get("groups", [])) for ds in datasets) or 1
    fig, axes = plt.subplots(len(datasets), ncol, figsize=(4.2 * ncol, 3.2 * len(datasets)), sharey=True, squeeze=False)
    for i, ds in enumerate(datasets):
        summ = results[ds].get("summ")
        gs = sorted(summ.group.unique()) if summ is not None else []
        for j in range(ncol):
            ax = axes[i][j]
            if j >= len(gs):
                ax.axis("off")
                continue
            g = gs[j]
            for jj, m in enumerate(M):
                col, mk = STY[m]
                s = summ[(summ.method == m) & (summ.group == g)].sort_values("k")
                x = np.array([[2, 3, 5, 8].index(k) for k in s.k]) + (jj - 1.5) * 0.09
                ax.vlines(x, s.p10, s.p90, color=col, lw=1.8, alpha=0.4)
                ax.plot(x, s.coverage, color=col, lw=1.8, marker=mk, ms=6, mec="white", mew=1,
                        label=LAB[m] if (i == 0 and j == 0) else None)
            ax.axhline(0.9, color="#555555", lw=1, ls="--")
            ax.axhline(0.8, color="#999999", lw=1, ls=":")
            n5 = summ[(summ.group == g) & (summ.k == 5)].n_eval
            ax.set_title(f"{ds} - {g} held out (n eval k=5: {int(n5.iloc[0]) if len(n5) else 'n/a'})", fontsize=9, loc="left")
            ax.set_xticks(range(4)); ax.set_xticklabels(["2", "3", "5", "8"])
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            ax.grid(axis="y", color="#eeeeee", lw=0.8); ax.set_axisbelow(True)
            if i == len(datasets) - 1:
                ax.set_xlabel("k labelled cells from the held-out group", fontsize=9)
        axes[i][0].set_ylabel("in-range coverage", fontsize=9)
    axes[0][0].set_ylim(0, 1.03)
    h, l = axes[0][0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.005))
    fig.text(0.01, 0.995, "Dashed 0.90 target, dotted 0.80 floor; bars = 10th-90th pct of 100 runs. "
             "Coverage 1.0 with infinite intervals (no finite conformal quantile: calibration n < 9) is shown as 1.0; "
             "see the report tables for counts.", ha="left", va="top", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.05, 1, 0.975))
    fig.savefig(os.path.join(figdir, "coverage_vs_k.png"), dpi=150)
    print("figure written")


if __name__ == "__main__":
    main(*sys.argv[1:])
