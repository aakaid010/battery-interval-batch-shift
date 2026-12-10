"""Amendment R5 (post hoc, analyses only): see docs/amendment_r5.md.

Part A  coverage of (a) predicted from the batch offset (MATR S2 in-range, R1 setup; Tongji)
Part B  power of a binomial coverage test against evaluation-group size
Part C  feasibility of Farasis PC-b1/PC-b2 from the saved file tree (no download)

Usage: python src/r5.py <repo_root>
"""
import json, os, re, shutil, sys
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.stats import binom
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB, conf_q, splits, ALPHA  # noqa: E402
from r2 import FEATS, SEEDS  # noqa: E402

TOL = 1e-9


def predict_cov(r_cal, src_group, m, q):
    """Share of centred calibration residuals, shifted by m, that fall within +-q."""
    c = r_cal.copy()
    for g in np.unique(src_group):
        c[src_group == g] -= r_cal[src_group == g].mean()
    return float(np.mean(np.abs(c + m) <= q))


# ------------------------------------------------------------------ Part A
def part_a(root, out):
    recs = []
    # MATR, R1 setup
    df = pd.read_csv(os.path.join(root, "results", "cells.csv"))
    X, y, life, bat = df[FEATS].values, df["y"].values, df.cycle_life.values, df.batch.values
    ref = pd.read_csv(os.path.join(root, "results", "r1", "per_cell_runs.csv"))
    ref = ref[(ref.split == "S2") & (ref.model == "lgbm") & (ref.method == "a_split")].set_index(["instance", "seed", "cell_id"])
    dev, n_chk = 0.0, 0
    for split, inst, name, tr, te in splits(df):
        if split != "S2":
            continue
        pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
        for s in SEEDS:
            rng = np.random.default_rng(1000 * inst + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            mdl = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            r_cal = y[cal] - mdl.predict(X[cal])
            q = conf_q(np.abs(r_cal))
            yp = mdl.predict(X[pool])
            for i, p in zip(pool, yp):
                rr = ref.loc[(name, s, df.cell_id[i])]
                dev = max(dev, abs(rr.lo - (p - q)), abs(rr.hi - (p + q)))
                n_chk += 1
            r_pool = y[pool] - yp
            m = float(r_pool.mean())
            recs.append(dict(dataset="MATR", group=name, seed=s, n_eval=len(pool), n_cal=len(cal), q_src=q,
                             offset=m, min_src_cal=int(pd.Series(bat[cal]).value_counts().min()),
                             predicted=predict_cov(r_cal, bat[cal], m, q),
                             observed=float(np.mean(np.abs(r_pool) <= q))))
    n_ref_inrange = None
    print(f"Part A MATR: {n_chk} in-range cell-runs checked against R1; max |deviation| = {dev:.2e}", flush=True)
    if dev > TOL or n_chk != 5 * (39 + 37 + 40 + 45):
        raise SystemExit("R5 does not reproduce the R1 (a) intervals; stopping")

    # Tongji, confirmatory setup
    d = os.path.join(root, "results", "conf", "Tongji")
    cf = pd.read_csv(os.path.join(d, "cells.csv"))
    feats = json.load(open(os.path.join(d, "features.json")))["features"]
    X, y, life, grp = cf[feats].values, cf.y.values, cf.cycle_life.values, cf.group.values
    diag = pd.read_csv(os.path.join(root, "results", "r4", "parts", "diag_Tongji.csv")).set_index(["group", "seed", "cell_id"])
    held = sorted(g for g, n in cf.group.value_counts().items() if n >= 8)
    dev, n_chk = 0.0, 0
    for g_i, g in enumerate(held):
        te, tr = np.where(grp == g)[0], np.where(grp != g)[0]
        pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
        for s in SEEDS:
            rng = np.random.default_rng(1000 * (100 + g_i) + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            mdl = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            r_cal = y[cal] - mdl.predict(X[cal])
            q = conf_q(np.abs(r_cal))
            assert np.isfinite(q), (g, s)
            yp = mdl.predict(X[pool])
            for i, p in zip(pool, yp):
                rr = diag.loc[(g, s, cf.cell_id[i])]
                dev = max(dev, abs(rr.yhat - p), abs(rr.q_src - q))
                n_chk += 1
            r_pool = y[pool] - yp
            m = float(r_pool.mean())
            recs.append(dict(dataset="Tongji", group=g, seed=s, n_eval=len(pool), n_cal=len(cal), q_src=q,
                             offset=m, min_src_cal=int(pd.Series(grp[cal]).value_counts().min()),
                             predicted=predict_cov(r_cal, grp[cal], m, q),
                             observed=float(np.mean(np.abs(r_pool) <= q))))
    n_diag = len(diag)
    print(f"Part A Tongji: {n_chk} of {n_diag} cell-runs checked against R4 Part 2; max |deviation| = {dev:.2e}", flush=True)
    if dev > TOL or n_chk != n_diag:
        raise SystemExit("R5 does not reproduce the confirmatory Tongji (a) runs; stopping")

    a = pd.DataFrame(recs)
    a["abs_diff"] = (a.predicted - a.observed).abs()
    a.to_csv(os.path.join(out, "r5_partA_offset_coverage.csv"), index=False)
    s = a.groupby(["dataset", "group"], sort=False).agg(n_eval=("n_eval", "first"), n_cal=("n_cal", "first"),
                                                         offset=("offset", "mean"), predicted=("predicted", "mean"),
                                                         observed=("observed", "mean"),
                                                         max_abs_diff_seed=("abs_diff", "max"),
                                                         min_src_cal=("min_src_cal", "min")).reset_index()
    s["abs_diff"] = (s.predicted - s.observed).abs()
    s.to_csv(os.path.join(out, "r5_partA_summary.csv"), index=False)

    fig, ax = plt.subplots(figsize=(4.6, 4.4))
    ax.plot([0, 1], [0, 1], color="0.5", lw=0.8, ls="--", zorder=0)
    ax.axhline(0.9, color="0.85", lw=0.8, zorder=0)
    for ds, col, mk in (("MATR", "#2a6fbb", "o"), ("Tongji", "#00a383", "s")):
        sa, ss = a[a.dataset == ds], s[s.dataset == ds]
        ax.scatter(sa.predicted, sa.observed, s=14, color=col, alpha=0.35, marker=mk, lw=0)
        ax.scatter(ss.predicted, ss.observed, s=46, color=col, marker=mk, edgecolor="k", lw=0.6, label=ds)
        for r in ss.itertuples():
            ax.annotate(r.group, (r.predicted, r.observed), xytext=(5, -3), textcoords="offset points", fontsize=7)
    ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02)
    ax.set_xlabel("Coverage predicted from the offset")
    ax.set_ylabel("Observed coverage of (a)")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_r5_offset_coverage.{ext}"), dpi=200)
    plt.close(fig)
    return a, s


# ------------------------------------------------------------------ Part B
REF_POINTS = [("MATR b1", 34), ("MATR b2", 32), ("MATR b3", 35), ("MATR b4", 40),
              ("SNL 25C", 19), ("SNL 35C", 8), ("Tongji1", 24), ("Tongji2", 30), ("Tongji3", 4),
              ("ZN package1", 45), ("ZN package2", 7), ("ZN package3", 5), ("MICH (max)", 15)]


def part_b(root, out):
    # minimum calibration size for a finite 90% quantile
    n_min_cal = next(n for n in range(1, 100) if np.isfinite(conf_q(np.arange(n, dtype=float), ALPHA)))
    assert n_min_cal == 9, n_min_cal
    # reference sizes from committed results
    r3 = pd.read_csv(os.path.join(root, "results", "r3", "r3_summary.csv"))
    got = dict(zip("MATR " + r3[(r3.method == "i_bias") & (r3.k == 5)].heldout,
                   r3[(r3.method == "i_bias") & (r3.k == 5)].n_eval))
    for ds, pre in (("SNL", "SNL "), ("Tongji", ""), ("ZN-coin", "ZN ")):
        sm = pd.read_csv(os.path.join(root, "results", "conf", ds, "summary.csv"))
        sm = sm[(sm.method == "a_none") & (sm.k == 5)]
        got.update(dict(zip(pre + sm.group, sm.n_eval)))
    for lab, n in REF_POINTS:
        if lab != "MICH (max)":
            assert got[lab] == n, (lab, got[lab], n)

    rng = np.random.default_rng(20261211)
    rows = []
    for n in range(5, 61):
        x90 = rng.binomial(n, 0.90, 10000) / n
        x75 = rng.binomial(n, 0.75, 10000) / n
        # exact: P(X/n < 0.80) and P(X/n >= 0.85), with a small tolerance for float thresholds
        c_fail = int(np.ceil(0.80 * n - 1e-9)) - 1   # largest count with X/n < 0.80
        c_pass = int(np.ceil(0.85 * n - 1e-9))       # smallest count with X/n >= 0.85
        rows.append(dict(n_eval=n, group_size_k5=n + 5,
                         false_fail_sim=float(np.mean(x90 < 0.80 - 1e-12)),
                         false_pass_sim=float(np.mean(x75 >= 0.85 - 1e-12)),
                         false_fail_exact=float(binom.cdf(c_fail, n, 0.90)),
                         false_pass_exact=float(binom.sf(c_pass - 1, n, 0.75))))
    b = pd.DataFrame(rows)
    assert (b.false_fail_sim - b.false_fail_exact).abs().max() < 0.02
    assert (b.false_pass_sim - b.false_pass_exact).abs().max() < 0.02
    ok = (b.false_fail_sim < 0.10) & (b.false_pass_sim < 0.10)
    b["both_below_0.10"] = ok
    b.to_csv(os.path.join(out, "r5_partB_power.csv"), index=False)
    first = int(b.n_eval[ok].min()) if ok.any() else None
    stay = None
    for n in b.n_eval:
        if ok[b.n_eval >= n].all():
            stay = int(n); break

    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    ax.plot(b.n_eval, b.false_fail_sim, color="#c0392b", lw=1.4, label="false failure: true 0.90, observed < 0.80")
    ax.plot(b.n_eval, b.false_pass_sim, color="#2a6fbb", lw=1.4, label="false pass: true 0.75, observed ≥ 0.85")
    ax.axhline(0.10, color="0.4", lw=0.8, ls="--")
    if stay:
        ax.axvline(stay, color="0.4", lw=0.8, ls=":")
    groups = {"MATR": [p for p in REF_POINTS if p[0].startswith("MATR")],
              "C1": [p for p in REF_POINTS if not p[0].startswith(("MATR", "MICH"))],
              "MICH": [p for p in REF_POINTS if p[0].startswith("MICH")]}
    for (gname, pts), col, yv in zip(groups.items(), ("#2a6fbb", "#00a383", "#e08e0b"), (-0.05, -0.09, -0.13)):
        xs = [p[1] for p in pts]
        ax.scatter(xs, [yv] * len(xs), color=col, s=22, marker="|", lw=2, clip_on=False)
        ax.text(61.5, yv, gname, va="center", fontsize=7, color=col)
    ax.set_xlim(3.5, 61); ax.set_ylim(-0.15, 0.75); ax.set_yticks(np.arange(0, 0.75, 0.1))
    ax.set_xlabel("Evaluation cells in the held-out group (k = 5 labelled cells removed)")
    ax.set_ylabel("Probability")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_r5_power.{ext}"), dpi=200)
    plt.close(fig)
    return b, first, stay, n_min_cal


# ------------------------------------------------------------------ Part C
SPEEDS = {"ZN-coin (data/conf/extract.log)": 0.50, "Tongji (data/conf/extract.log)": 0.83,
          "MATR (data/extract.log)": 1.32}


def part_c(root, out):
    t = json.load(open(os.path.join(root, "data", "raw_meta_c2", "farasis_tree.json"), encoding="utf-8"))
    rows = []
    for e in t:
        m = re.match(r"Farasis_(P[A-D])(?:-(b\d))?_(.+)\.pkl$", e["path"])
        if not m:
            continue
        typ, batch = m.group(1), m.group(2)
        if typ == "PC" and batch in ("b1", "b2"):
            rows.append(dict(file=e["path"], cell_type=typ, batch=batch, size_bytes=int(e["size"]),
                             rpt_only=("_MP_" in e["path"] or "_Driving_" in e["path"])))
    c = pd.DataFrame(rows).sort_values(["batch", "file"])
    assert (c.batch == "b1").sum() == 57 and (c.batch == "b2").sum() == 22, c.batch.value_counts()
    c["size_GB"] = c.size_bytes / 1e9
    c.to_csv(os.path.join(out, "r5_partC_farasis_files.csv"), index=False)
    free = shutil.disk_usage(os.path.abspath(root)).free
    return c, free


# ------------------------------------------------------------------ report
def report(out, a, s, b, first, stay, n_min_cal, c, free):
    L = ["# R5 report (post hoc, analyses only)", "",
         "Protocol: docs/amendment_r5.md (committed before this run). No earlier method, result or",
         "verdict changes. No gate; nothing downloaded.", "",
         "## Part A: coverage of (a) predicted from the offset", "",
         "Reproduction: MATR intervals match results/r1/per_cell_runs.csv and Tongji predictions match",
         "results/r4/parts/diag_Tongji.csv within 1e-9 (script stops otherwise).", "",
         "| dataset | group | n eval | n cal | mean offset (y − ŷ) | predicted | observed | abs. diff | max abs. diff over seeds |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in s.itertuples():
        L.append(f"| {r.dataset} | {r.group} | {r.n_eval} | {r.n_cal} | {r.offset:+.3f} | {r.predicted:.3f} | "
                 f"{r.observed:.3f} | {r.abs_diff:.3f} | {r.max_abs_diff_seed:.3f} |")
    for ds in ("MATR", "Tongji"):
        aa, ss = a[a.dataset == ds], s[s.dataset == ds]
        L.append("")
        L.append(f"{ds}: per batch/group, mean |diff| {ss.abs_diff.mean():.3f}, max {ss.abs_diff.max():.3f}; "
                 f"per seed ({len(aa)} runs), mean |diff| {aa.abs_diff.mean():.3f}, max {aa.abs_diff.max():.3f}; "
                 f"correlation predicted vs observed over seeds r = {np.corrcoef(aa.predicted, aa.observed)[0, 1]:.3f}.")
    L.append("")
    L.append("Smallest number of calibration cells from one source batch/group (over seeds): " +
             ", ".join(f"{r.group} {r.min_src_cal}" for r in s.itertuples()) + ". Centring a source group with")
    L.append("1-3 calibration cells on its own mean pulls its residuals to zero and narrows the assumed")
    L.append("within-group spread, which pushes predicted coverage up. This affects Tongji1 and Tongji2 (Tongji3 as")
    L.append("a source group). It is a property of the declared method; nothing was changed.")
    L += ["", "Per-seed values: r5_partA_offset_coverage.csv. Figure: fig_r5_offset_coverage.pdf.",
          "Caveat (from the amendment): the offset is measured on the same cells whose coverage is observed, so",
          "this is a decomposition, not an out-of-sample prediction.", "",
          "## Part B: power of a coverage test against group size", "",
          f"Binomial model, 10,000 replicates per point, seed 20261211; exact binomial values agree with the",
          f"simulation within {max((b.false_fail_sim - b.false_fail_exact).abs().max(), (b.false_pass_sim - b.false_pass_exact).abs().max()):.3f}.", "",
          f"* Minimum calibration-set size for a finite 90% conformal quantile: **{n_min_cal}**.",
          f"* Smallest n (evaluation cells) with both error rates below 0.10: **{first}** (group of {first + 5} in-range cells at k = 5)." if first else "* No n <= 60 has both error rates below 0.10.",
          f"* Smallest n from which both stay below 0.10 up to n = 60: **{stay}** (group of {stay + 5} at k = 5)." if stay else "* The rates do not stay below 0.10 up to n = 60.",
          "", "| point | n eval (k = 5) | false failure | false pass |", "|---|---|---|---|"]
    bi = b.set_index("n_eval")
    for lab, n in REF_POINTS:
        if n in bi.index:
            L.append(f"| {lab} | {n} | {bi.loc[n, 'false_fail_sim']:.3f} | {bi.loc[n, 'false_pass_sim']:.3f} |")
        else:
            L.append(f"| {lab} | {n} | (n < 5, not simulated) | |")
    L += ["", "MICH: groups of 20 cells, so at most 15 evaluation cells at k = 5 (upper bound).",
          "Caveat: the binomial model ignores calibration-draw variation and the dependence between",
          "seeds and draws on the same cells; real error rates are higher, so these are lower bounds.",
          "Full table: r5_partB_power.csv. Figure: fig_r5_power.pdf.", "",
          "## Part C: Farasis PC cells, batches b1 and b2 (feasibility only; nothing downloaded)", ""]
    for bt in ("b1", "b2"):
        cc = c[c.batch == bt]
        L.append(f"* PC-{bt}: {len(cc)} files, total {cc.size_GB.sum():.1f} GB; per file min {cc.size_GB.min():.2f}, "
                 f"median {cc.size_GB.median():.2f}, max {cc.size_GB.max():.2f} GB; "
                 f"{int(cc.rpt_only.sum())} MP/Driving file(s) (RPT data only).")
    tot = c.size_bytes.sum()
    tot_cyc = c[~c.rpt_only].size_bytes.sum()
    L.append(f"* Total PC-b1 + PC-b2: {len(c)} files, **{tot / 1e9:.1f} GB** "
             f"({tot_cyc / 1e9:.1f} GB for the {int((~c.rpt_only).sum())} cells with cycling data).")
    L.append(f"* Free disk space on C: now: **{free / 1e9:.1f} GB**. The download {'fits' if tot < free else 'does NOT fit'}"
             f" ({tot / free:.0%} of free space).")
    L.append("* Estimated download time for all PC-b1 + PC-b2 files, at earlier observed speeds:")
    for k_, v in SPEEDS.items():
        L.append(f"  * {v:.2f} MB/s ({k_}): {tot / (v * 1e6) / 3600:.1f} h ({tot / (v * 1e6) / 86400:.1f} days)")
    L += ["* Reading cycles 1–100 without downloading whole files: **not established**.",
          "  * Each cell is one Python pickle of a whole BatteryML-style dict (`cell_id`, `cycle_data`, ...),",
          "    not a zip of per-cycle members as for MATR. Python's unpickler needs the full stream,",
          "    so the standard reader requires the whole file.",
          "  * `cycle_data` is a list of per-cycle dicts with 1-s resolution arrays. If cycles are stored in order,",
          "    cycles 1–100 sit in a prefix of the byte stream. A partial download (HTTP range) plus a",
          "    custom truncated-stream parser could recover them, but this is untested: neither",
          "    range support on these xet-backed files nor the in-file cycle order has been checked,",
          "    since that needs requests to the data files.",
          "* Reading the cycle-life label without the cell files: **partly**.",
          "  * The repo has `Farasis_labels.json` (9,785 bytes), with author labels keyed by file name.",
          "  * The README describes the labels as 90%-SOH labels in equivalent full cycles (EFC). That is",
          "    not the 80%-of-nominal cycle-count label used in this study.",
          "  * Our own label needs the capacity of every cycle up to end of life, which means the whole file.",
          "  * The labels file was not opened.",
          "", "Stopped here, as instructed; nothing was downloaded."]
    open(os.path.join(out, "r5_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    root = sys.argv[1]
    out = os.path.join(root, "results", "r5")
    os.makedirs(out, exist_ok=True)
    b, first, stay, n_min_cal = part_b(root, out)
    c, free = part_c(root, out)
    a, s = part_a(root, out)
    report(out, a, s, b, first, stay, n_min_cal, c, free)
    print(open(os.path.join(out, "r5_report.md"), encoding="utf-8").read())
