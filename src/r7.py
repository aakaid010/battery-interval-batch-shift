"""Amendment R7: is the (iii) over (i) gain a scale-shift effect? See docs/amendment_r7.md.

Part A  real-data spread diagnostic (MATR S2 R1 setup; Tongji), descriptive
Part B  R6 simulation extended with batch-specific spread sigma_g = sigma * exp(s * z_g)

Usage: python src/r7.py <repo_root>
"""
import json, math, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.stats import spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB, conf_q, splits  # noqa: E402
from r2 import FEATS, SEEDS  # noqa: E402
from r6 import matr_instances, scales, qrow, draws, winkler, METHODS, NREP, EVAL0  # noqa: E402

TOL = 1e-9
S_VALS = [0, 0.25, 0.5]
RATIOS = [0, 1, 2]
NOISES = ["Normal", "t3"]
KS = [3, 5, 8, 15]
N_EVAL = 40
TOL1, BAND3 = 0.03, (0.85, 0.95)


# ------------------------------------------------------------------ Part A
def pooled_sd(r, g):
    ss, N, G = 0.0, 0, 0
    for u in np.unique(g):
        x = r[g == u]; ss += float(np.sum((x - x.mean()) ** 2)); N += len(x); G += 1
    return math.sqrt(ss / (N - G))


def part_a(root):
    recs = []
    df = pd.read_csv(os.path.join(root, "results", "cells.csv"))
    X, y, life, bat = df[FEATS].values, df["y"].values, df.cycle_life.values, df.batch.values
    ref = pd.read_csv(os.path.join(root, "results", "r1", "per_cell_runs.csv"))
    ref = ref[(ref.split == "S2") & (ref.model == "lgbm") & (ref.method == "a_split")].set_index(["instance", "seed", "cell_id"])
    dev, n_chk = 0.0, 0
    for split, ii, name, tr, te in splits(df):
        if split != "S2":
            continue
        pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
        for s in SEEDS:
            rng = np.random.default_rng(1000 * ii + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            mdl = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            r_cal = y[cal] - mdl.predict(X[cal]); q = conf_q(np.abs(r_cal))
            yp = mdl.predict(X[pool])
            for i, p in zip(pool, yp):
                rr = ref.loc[(name, s, df.cell_id[i])]
                dev = max(dev, abs(rr.lo - (p - q)), abs(rr.hi - (p + q))); n_chk += 1
            r_pool = y[pool] - yp
            recs.append(dict(dataset="MATR", group=name, seed=s, n_pool=len(pool), offset=float(r_pool.mean()),
                             sd_heldout=float(np.std(r_pool, ddof=1)), sd_source=pooled_sd(r_cal, bat[cal])))
    print(f"Part A MATR: {n_chk} in-range cell-runs checked against R1; max |deviation| = {dev:.2e}", flush=True)
    if dev > TOL or n_chk != 5 * (39 + 37 + 40 + 45):
        raise SystemExit("R7 does not reproduce the R1 (a) intervals; stopping")
    chk = [("MATR", dev, n_chk)]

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
            r_cal = y[cal] - mdl.predict(X[cal]); q = conf_q(np.abs(r_cal))
            assert np.isfinite(q), (g, s)
            yp = mdl.predict(X[pool])
            for i, p in zip(pool, yp):
                rr = diag.loc[(g, s, cf.cell_id[i])]
                dev = max(dev, abs(rr.yhat - p), abs(rr.q_src - q)); n_chk += 1
            r_pool = y[pool] - yp
            recs.append(dict(dataset="Tongji", group=g, seed=s, n_pool=len(pool), offset=float(r_pool.mean()),
                             sd_heldout=float(np.std(r_pool, ddof=1)), sd_source=pooled_sd(r_cal, grp[cal])))
    print(f"Part A Tongji: {n_chk} of {len(diag)} cell-runs checked against R4 Part 2; max |deviation| = {dev:.2e}", flush=True)
    if dev > TOL or n_chk != len(diag):
        raise SystemExit("R7 does not reproduce the confirmatory Tongji (a) runs; stopping")
    chk.append(("Tongji", dev, n_chk))

    A = pd.DataFrame(recs); A["ratio"] = A.sd_heldout / A.sd_source
    S = A.groupby(["dataset", "group"], sort=False).agg(n_pool=("n_pool", "first"), offset=("offset", "mean"),
                                                         sd_heldout=("sd_heldout", "mean"), sd_source=("sd_source", "mean"),
                                                         ratio=("ratio", "mean"), ratio_min=("ratio", "min"),
                                                         ratio_max=("ratio", "max")).reset_index()
    r3 = pd.read_csv(os.path.join(root, "results", "r3", "r3_summary.csv"))
    r3 = r3[r3.k == 5].pivot(index="heldout", columns="method", values=["coverage", "cov_p10", "n_eval"])
    tj = pd.read_csv(os.path.join(root, "results", "conf", "Tongji", "summary.csv"))
    tj = tj[tj.k == 5].pivot(index="group", columns="method", values=["coverage", "p10", "n_eval"])
    cols = {"n_eval_k5": [], "cov_i": [], "cov_iii": [], "p10_i": [], "p10_iii": []}
    for r in S.itertuples():
        if r.dataset == "MATR":
            t, pc = r3.loc[r.group], "cov_p10"
        else:
            t, pc = tj.loc[r.group], "p10"
        cols["n_eval_k5"].append(int(t["n_eval", "i_bias"])); cols["cov_i"].append(t["coverage", "i_bias"])
        cols["cov_iii"].append(t["coverage", "iii_honest"]); cols["p10_i"].append(t[pc, "i_bias"]); cols["p10_iii"].append(t[pc, "iii_honest"])
    for c, v in cols.items():
        S[c] = v
    S["gain_mean"] = S.cov_iii - S.cov_i
    S["gain_p10"] = S.p10_iii - S.p10_i
    cor = []
    for ds in ("MATR", "Tongji"):
        x = S[S.dataset == ds]
        for target in ("cov_i", "gain_mean", "gain_p10"):
            rho = spearmanr(x.ratio, x[target]).statistic
            cor.append(dict(dataset=ds, n=len(x), with_=target, spearman=float(rho)))
    return A, S, pd.DataFrame(cor), chk


# ------------------------------------------------------------------ Part B
def simulate_s(inst, sigma, dr, z_sc, s, tau, k, n_eval, src_offsets):
    who, z_off, z_cal, z_ho, u_idx = dr
    cov = {m: np.empty(NREP) for m in METHODS}; wid = {m: np.empty(NREP) for m in METHODS}
    wink = {m: np.empty(NREP) for m in METHODS}
    E = slice(EVAL0, EVAL0 + n_eval)
    for i, d in enumerate(inst):
        R = np.where(who == i)[0]
        if len(R) == 0:
            continue
        nc = len(d["yhat_cal"])
        sg = sigma * np.exp(s * z_sc[R])                       # (nR, 4): 3 source batches + held-out
        b_src = tau * z_off[R, :3] if src_offsets else np.zeros((len(R), 3))
        y_cal = d["yhat_cal"][None, :] + b_src[:, d["g_cal"]] + sg[:, d["g_cal"]] * z_cal[R, :nc]
        s_cal = np.abs(y_cal - d["yhat_cal"][None, :])
        yh = d["yhat_pool"][np.floor(u_idx[R] * len(d["yhat_pool"])).astype(int)]
        y = yh + tau * z_off[R, 3:4] + sg[:, 3:4] * z_ho[R]
        r = y - yh
        rK = r[:, :k]
        delta = rK.mean(axis=1)
        ins = np.abs(rK - delta[:, None])
        hon = np.abs(rK - (rK.sum(axis=1)[:, None] - rK) / (k - 1))
        q_src = qrow(s_cal); q_ii = qrow(np.hstack([s_cal, ins])); q_iii = qrow(np.hstack([s_cal, hon]))
        yE, yhE = y[:, E], yh[:, E]
        for m, c, q in (("a_none", np.zeros(len(R)), q_src), ("i_bias", delta, q_src),
                        ("ii_recal", delta, q_ii), ("iii_honest", delta, q_iii)):
            lo = yhE + c[:, None] - q[:, None]; hi = yhE + c[:, None] + q[:, None]
            cov[m][R] = np.mean((yE >= lo) & (yE <= hi), axis=1)
            wid[m][R] = 2 * q
            wink[m][R] = winkler(lo, hi, yE).mean(axis=1)
    return cov, wid, wink


def part_b(root, out):
    inst, dev, n_chk = matr_instances(root)
    sigma, tau_m, *_ = scales(inst)
    print(f"Part B: sigma = {sigma:.4f}", flush=True)
    rows = []
    for j, noise in enumerate(NOISES):
        dr = draws(j, inst)
        z_sc = np.random.default_rng(20261234 + j).standard_normal((NREP, 4))
        for variant, so in (("primary", False), ("secondary", True)):
            for s in S_VALS:
                for ratio in RATIOS:
                    for k in KS:
                        cov, wid, wink = simulate_s(inst, sigma, dr, z_sc, s, ratio * sigma, k, N_EVAL, so)
                        for m in METHODS:
                            rows.append(dict(variant=variant, noise=noise, s=s, tau_sigma=ratio, n_eval=N_EVAL, k=k, method=m,
                                             mean_cov=float(cov[m].mean()), p10_cov=float(np.percentile(cov[m], 10)),
                                             mean_width=float(wid[m].mean()), mean_winkler=float(wink[m].mean())))
    B = pd.DataFrame(rows)
    # reproduction of R6 at s = 0
    r6 = pd.read_csv(os.path.join(root, "results", "r6", "r6_summary.csv"))
    worst = 0.0
    for variant, r6v in (("primary", "src_offsets_0"), ("secondary", "main")):
        a = B[(B.variant == variant) & (B.s == 0)].set_index(["noise", "tau_sigma", "k", "method"])
        b = r6[(r6.variant == r6v) & (r6.n_eval == N_EVAL) & r6.tau_sigma.isin(RATIOS) & r6.k.isin(KS)].set_index(["noise", "tau_sigma", "k", "method"])
        assert len(a) == len(b) == 2 * 3 * 4 * 4, (len(a), len(b))
        b = b.loc[a.index]
        for c in ("mean_cov", "p10_cov", "mean_width", "mean_winkler"):
            worst = max(worst, float((a[c] - b[c]).abs().max()))
    print(f"Part B: s = 0 reproduces R6 (src_offsets_0 and main); max |difference| = {worst:.1e}", flush=True)
    if worst > 1e-12:
        raise SystemExit("R7 s = 0 does not reproduce R6; stopping")
    return B, sigma, worst, dev, n_chk


def gate(B):
    P = B[B.variant == "primary"].pivot_table(index=["noise", "s", "tau_sigma", "k"], columns="method",
                                               values=["mean_cov", "p10_cov"]).reset_index()
    P.columns = ["_".join(c).strip("_") for c in P.columns]
    checks = []
    for r in P[(P.s == 0) & (P.k >= 5)].itertuples():
        g = r.mean_cov_iii_honest - r.mean_cov_i_bias
        checks.append(dict(condition=1, noise=r.noise, tau_sigma=r.tau_sigma, k=r.k, value=g,
                           detail=f"(iii) - (i) = {g:+.4f}", ok=abs(g) <= TOL1))
    for noise in NOISES:
        for ratio in RATIOS:
            for k in (5, 8):
                G = []
                for s in S_VALS:
                    x = P[(P.noise == noise) & (P.tau_sigma == ratio) & (P.k == k) & (P.s == s)].iloc[0]
                    G.append(x.p10_cov_iii_honest - x.p10_cov_i_bias)
                ok = (G[0] <= G[1] <= G[2]) and (G[2] > G[0])
                checks.append(dict(condition=2, noise=noise, tau_sigma=ratio, k=k, value=G[2] - G[0],
                                   detail="G(0), G(0.25), G(0.5) = " + ", ".join(f"{v:+.4f}" for v in G), ok=ok))
    for r in P[(P.s == 0.5) & (P.k >= 5)].itertuples():
        v = r.mean_cov_iii_honest
        checks.append(dict(condition=3, noise=r.noise, tau_sigma=r.tau_sigma, k=r.k, value=v,
                           detail=f"(iii) = {v:.4f}", ok=BAND3[0] <= v <= BAND3[1]))
    C = pd.DataFrame(checks)
    assert list(C.condition.value_counts().sort_index()) == [18, 12, 18]
    return C, ("PASS" if C.ok.all() else "FAIL")


# ------------------------------------------------------------------ outputs
def figure(B, out):
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.0), sharey=True)
    for ax, k in zip(axes, KS):
        ax.axhline(0, color="0.6", lw=0.7)
        for noise, col, mk in (("Normal", "#2a6fbb", "o"), ("t3", "#c0392b", "s")):
            for variant, ls, ratios in (("primary", "-", [1]), ("secondary", "--", RATIOS)):
                for ratio in ratios:
                    x = B[(B.variant == variant) & (B.noise == noise) & (B.k == k) & (B.tau_sigma == ratio)]
                    x = x.pivot(index="s", columns="method", values="p10_cov")
                    lab = f"{noise}, primary (any τ/σ)" if variant == "primary" else (f"{noise}, secondary, τ/σ = 0–2" if ratio == 0 else None)
                    ax.plot(x.index, x.iii_honest - x.i_bias, color=col, ls=ls, marker=mk if variant == "primary" else None,
                            ms=4, lw=1.4 if variant == "primary" else 0.8, alpha=1 if variant == "primary" else 0.6, label=lab)
        ax.set_title(f"k = {k}", fontsize=9); ax.set_xticks(S_VALS)
        ax.set_xlabel("s (spread variability)", fontsize=8); ax.tick_params(labelsize=8)
    axes[0].set_ylabel("p10 coverage: (iii) − (i)", fontsize=8)
    axes[0].legend(frameon=False, fontsize=6.5, loc="upper left")
    fig.suptitle("R7: gain of honest recalibration (iii) over bias correction (i) in 10th-percentile coverage (n_eval = 40)", fontsize=9)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_r7_p10_gain_vs_s.{ext}"), dpi=200)
    plt.close(fig)


def f3(x):
    return f"{x:.3f}"


def report(out, A, S, COR, chkA, B, sigma, worst, C, verdict, secs):
    L = []; W = L.append
    W("# R7 report: is the (iii) over (i) gain a scale-shift effect?\n")
    W("Protocol: docs/amendment_r7.md (designed after R6; committed before any R7 code). No earlier result or verdict changes.\n")
    W("## Part A: real-data spread diagnostic (descriptive, no gate)\n")
    for ds, dev, n in chkA:
        W(f"* {ds}: {n} cell-runs reproduced (max |deviation| {dev:.1e}).")
    W("\nSpread ratio = SD of held-out in-range residuals after removing the batch offset / pooled within-batch SD of the "
      "source calibration residuals; mean over seeds 0–4 (min–max over seeds). Coverages at k = 5 from R3 (MATR) and the "
      "confirmatory run (Tongji).\n")
    W("| group | n in-range | offset | held-out SD | source SD | ratio (min–max) | n_eval k=5 | (i) cov | (iii) cov | gain mean | (i) p10 | (iii) p10 | gain p10 |")
    W("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in S.itertuples():
        W(f"| {r.group} | {r.n_pool} | {r.offset:+.3f} | {r.sd_heldout:.4f} | {r.sd_source:.4f} | {r.ratio:.2f} ({r.ratio_min:.2f}–{r.ratio_max:.2f}) | "
          f"{r.n_eval_k5} | {f3(r.cov_i)} | {f3(r.cov_iii)} | {r.gain_mean:+.3f} | {f3(r.p10_i)} | {f3(r.p10_iii)} | {r.gain_p10:+.3f} |")
    W("\nSpearman rank correlation of the spread ratio with each quantity (descriptive; n = 4 and n = 3):\n")
    W("| dataset | n | (i) coverage | gain in mean coverage | gain in p10 coverage |")
    W("|---|---|---|---|---|")
    for ds in ("MATR", "Tongji"):
        x = COR[COR.dataset == ds].set_index("with_").spearman
        W(f"| {ds} | {int(COR[COR.dataset == ds].n.iloc[0])} | {x.cov_i:+.2f} | {x.gain_mean:+.2f} | {x.gain_p10:+.2f} |")
    W("")
    W("## Part B: simulation with batch-specific spread\n")
    W(f"sigma = {sigma:.4f}; s = 0 reproduces R6 (primary = R6 src_offsets_0, secondary = R6 main), max |difference| {worst:.1e}.\n")
    W(f"## Gate (primary variant): **{verdict}**\n")
    for c, txt in ((1, "s = 0, k ≥ 5: |(iii) − (i)| mean coverage ≤ 0.03"),
                   (2, "k = 5, 8: G(0) ≤ G(0.25) ≤ G(0.5) and G(0.5) > G(0), G = p10 gain of (iii) over (i)"),
                   (3, "s = 0.5, k ≥ 5: (iii) mean coverage in [0.85, 0.95]")):
        x = C[C.condition == c]
        W(f"* Condition {c} ({txt}): {int(x.ok.sum())} of {len(x)} checks hold.")
    W("\n| condition | noise | tau/sigma | k | value | holds |")
    W("|---|---|---|---|---|---|")
    for r in C.itertuples():
        W(f"| {r.condition} | {r.noise} | {r.tau_sigma:g} | {r.k} | {r.detail} | {'yes' if r.ok else '**no**'} |")
    W("\nIn the primary variant (i)–(iii) do not depend on tau/sigma (delta cancels the only offset), so the three tau rows of "
      "each check are identical.\n")
    for variant in ("primary", "secondary"):
        W(f"## {variant.capitalize()} variant: coverage by method (n_eval = 40)\n")
        V = B[B.variant == variant]
        ratios = [1] if variant == "primary" else RATIOS
        if variant == "primary":
            W("(i)–(iii) are identical for every tau/sigma; (a) shown at tau/sigma = 1.\n")
        W("| noise | s | tau/sigma | k | (a) | (i) | (ii) | (iii) | (i) p10 | (iii) p10 | p10 gain | (i) width | (iii) width | (iii) Winkler |")
        W("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for noise in NOISES:
            for s in S_VALS:
                for ratio in ratios:
                    for k in KS:
                        x = V[(V.noise == noise) & (V.s == s) & (V.tau_sigma == ratio) & (V.k == k)].set_index("method")
                        W(f"| {noise} | {s:g} | {ratio:g} | {k} | {f3(x.mean_cov.a_none)} | {f3(x.mean_cov.i_bias)} | "
                          f"{f3(x.mean_cov.ii_recal)} | {f3(x.mean_cov.iii_honest)} | {f3(x.p10_cov.i_bias)} | {f3(x.p10_cov.iii_honest)} | "
                          f"{x.p10_cov.iii_honest - x.p10_cov.i_bias:+.3f} | {f3(x.mean_width.i_bias)} | {f3(x.mean_width.iii_honest)} | "
                          f"{f3(x.mean_winkler.iii_honest)} |")
        W("")
    W(f"Run time: {secs:.0f} s.\n")
    open(os.path.join(out, "r7_report.md"), "w", encoding="utf-8").write("\n".join(L))


def main(root):
    t0 = time.time()
    out = os.path.join(root, "results", "r7"); os.makedirs(out, exist_ok=True)
    A, S, COR, chkA = part_a(root)
    A.to_csv(os.path.join(out, "r7_partA.csv"), index=False)
    S.to_csv(os.path.join(out, "r7_partA_summary.csv"), index=False)
    COR.rename(columns={"with_": "with"}).to_csv(os.path.join(out, "r7_partA_spearman.csv"), index=False)
    print(S[["group", "ratio", "cov_i", "gain_mean", "gain_p10"]].round(3).to_string(index=False), flush=True)
    B, sigma, worst, *_ = part_b(root, out)
    B.to_csv(os.path.join(out, "r7_summary.csv"), index=False)
    C, verdict = gate(B)
    C.to_csv(os.path.join(out, "r7_gate.csv"), index=False)
    print(f"GATE: {verdict}; condition 1 {int(C[C.condition == 1].ok.sum())}/18, condition 2 {int(C[C.condition == 2].ok.sum())}/12, "
          f"condition 3 {int(C[C.condition == 3].ok.sum())}/18", flush=True)
    figure(B, out)
    report(out, A, S, COR, chkA, B, sigma, worst, C, verdict, time.time() - t0)
    print(f"total {time.time() - t0:.1f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
