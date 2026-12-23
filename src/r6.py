"""Amendment R6: semi-synthetic simulation of few-shot recalibration. See docs/amendment_r6.md.

Usage: python src/r6.py <repo_root>
"""
import math, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB, conf_q, splits, ALPHA  # noqa: E402
from r2 import FEATS, SEEDS  # noqa: E402

TOL = 1e-9
RATIOS = [0, 0.5, 1, 2, 3]
NOISES = ["Normal", "t3"]
NEVALS = [15, 40]
KS = [2, 3, 5, 8, 15]
NREP = 2000
MAXCAL, NHO, EVAL0 = 32, 55, 15   # held-out positions 0..k-1 labelled, 15..15+n_eval-1 evaluated
METHODS = ["a_none", "i_bias", "ii_recal", "iii_honest"]
BAND = (0.87, 0.95)


# ------------------------------------------------------------------ MATR ingredients
def matr_instances(root):
    df = pd.read_csv(os.path.join(root, "results", "cells.csv"))
    X, y, life, bat = df[FEATS].values, df["y"].values, df.cycle_life.values, df.batch.values
    ref = pd.read_csv(os.path.join(root, "results", "r1", "per_cell_runs.csv"))
    ref = ref[(ref.split == "S2") & (ref.model == "lgbm") & (ref.method == "a_split")].set_index(["instance", "seed", "cell_id"])
    inst, dev, n_chk = [], 0.0, 0
    for split, ii, name, tr, te in splits(df):
        if split != "S2":
            continue
        pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
        for s in SEEDS:
            rng = np.random.default_rng(1000 * ii + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            mdl = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            yc = mdl.predict(X[cal])
            q = conf_q(np.abs(y[cal] - yc))
            yp = mdl.predict(X[pool])
            for i, p in zip(pool, yp):
                rr = ref.loc[(name, s, df.cell_id[i])]
                dev = max(dev, abs(rr.lo - (p - q)), abs(rr.hi - (p + q)))
                n_chk += 1
            src = sorted(set(bat[cal]))
            inst.append(dict(heldout=name, seed=s, yhat_cal=yc, r_cal=y[cal] - yc,
                             g_cal=np.array([src.index(g) for g in bat[cal]]), src=src,
                             yhat_pool=yp, offset=float(np.mean(y[pool] - yp))))
    print(f"MATR: {n_chk} in-range cell-runs checked against R1 (a); max |deviation| = {dev:.2e}", flush=True)
    if dev > TOL or n_chk != 5 * (39 + 37 + 40 + 45):
        raise SystemExit("R6 does not reproduce the R1 (a) intervals; stopping")
    return inst, dev, n_chk


def scales(inst):
    ss, N, G = 0.0, 0, 0
    for d in inst:
        for g in np.unique(d["g_cal"]):
            r = d["r_cal"][d["g_cal"] == g]
            ss += float(np.sum((r - r.mean()) ** 2)); N += len(r); G += 1
    sigma = math.sqrt(ss / (N - G))
    off = pd.DataFrame([(d["heldout"], d["offset"]) for d in inst], columns=["b", "m"]).groupby("b").m.mean()
    tau = math.sqrt(float(np.mean(off.values ** 2)))
    return sigma, tau, off, N, G


# ------------------------------------------------------------------ simulation
def qrow(scores):
    """Vectorised conf_q along axis 1 (all rows have the same n)."""
    n = scores.shape[1]
    r = math.ceil((n + 1) * (1 - ALPHA))
    if r > n:
        return np.full(scores.shape[0], np.inf)
    return np.partition(scores, r - 1, axis=1)[:, r - 1]


def draws(j, inst):
    rng = np.random.default_rng(20261224 + j)
    who = rng.integers(0, len(inst), NREP)
    z_off = rng.standard_normal((NREP, 4))
    if NOISES[j] == "Normal":
        z_cal = rng.standard_normal((NREP, MAXCAL)); z_ho = rng.standard_normal((NREP, NHO))
    else:
        z_cal = rng.standard_t(3, (NREP, MAXCAL)) / math.sqrt(3); z_ho = rng.standard_t(3, (NREP, NHO)) / math.sqrt(3)
    u_idx = rng.random((NREP, NHO))
    return who, z_off, z_cal, z_ho, u_idx


def winkler(lo, hi, y):
    return (hi - lo) + (2 / ALPHA) * (lo - y) * (y < lo) + (2 / ALPHA) * (y - hi) * (y > hi)


def simulate(inst, sigma, dr, tau, k, n_eval, src_offsets=True, keep=False, check=False):
    who, z_off, z_cal, z_ho, u_idx = dr
    cov = {m: np.empty(NREP) for m in METHODS}; wid = {m: np.empty(NREP) for m in METHODS}
    wink = {m: np.empty(NREP) for m in METHODS}
    extra = dict(honest=[], test=[], alg_dev=0.0, q_order_viol=0, conf_q_dev=0.0)
    E = slice(EVAL0, EVAL0 + n_eval)
    for i, d in enumerate(inst):
        R = np.where(who == i)[0]
        if len(R) == 0:
            continue
        nc = len(d["yhat_cal"])
        b_src = tau * z_off[R, :3] if src_offsets else np.zeros((len(R), 3))
        y_cal = d["yhat_cal"][None, :] + b_src[:, d["g_cal"]] + sigma * z_cal[R, :nc]
        s_cal = np.abs(y_cal - d["yhat_cal"][None, :])
        yh = d["yhat_pool"][np.floor(u_idx[R] * len(d["yhat_pool"])).astype(int)]
        y = yh + tau * z_off[R, 3:4] + sigma * z_ho[R]
        r = y - yh
        rK = r[:, :k]
        delta = rK.mean(axis=1)
        ins = np.abs(rK - delta[:, None])
        d_loo = (rK.sum(axis=1)[:, None] - rK) / (k - 1)
        hon_signed = rK - d_loo
        hon = np.abs(hon_signed)
        q_src = qrow(s_cal)
        q_ii = qrow(np.hstack([s_cal, ins]))
        q_iii = qrow(np.hstack([s_cal, hon]))
        extra["alg_dev"] = max(extra["alg_dev"], float(np.max(np.abs(hon - ins * k / (k - 1)))))
        extra["q_order_viol"] += int(np.sum(q_iii < q_ii))
        if check:
            for t in range(min(5, len(R))):
                for qa, sc in ((q_src[t], s_cal[t]), (q_ii[t], np.r_[s_cal[t], ins[t]]), (q_iii[t], np.r_[s_cal[t], hon[t]])):
                    extra["conf_q_dev"] = max(extra["conf_q_dev"], abs(qa - conf_q(sc)))
        yE, yhE = y[:, E], yh[:, E]
        for m, c, q in (("a_none", np.zeros(len(R)), q_src), ("i_bias", delta, q_src),
                        ("ii_recal", delta, q_ii), ("iii_honest", delta, q_iii)):
            lo = yhE + c[:, None] - q[:, None]; hi = yhE + c[:, None] + q[:, None]
            cov[m][R] = np.mean((yE >= lo) & (yE <= hi), axis=1)
            wid[m][R] = 2 * q
            wink[m][R] = winkler(lo, hi, yE).mean(axis=1)
        if keep:
            extra["honest"].append(hon_signed.ravel()); extra["test"].append((r[:, E] - delta[:, None]).ravel())
    return cov, wid, wink, extra


def summarise(rows, key, cov, wid, wink):
    for m in METHODS:
        rows.append(dict(**key, method=m, mean_cov=float(cov[m].mean()), p10_cov=float(np.percentile(cov[m], 10)),
                         mean_width=float(wid[m].mean()), mean_winkler=float(wink[m].mean())))


# ------------------------------------------------------------------ main
def main(root):
    t0 = time.time()
    out = os.path.join(root, "results", "r6"); os.makedirs(out, exist_ok=True)
    inst, dev, n_chk = matr_instances(root)
    sigma, tau_m, off, N, G = scales(inst)
    print(f"sigma = {sigma:.4f} (N = {N}, G = {G}); tau_MATR = {tau_m:.4f}; tau_MATR/sigma = {tau_m / sigma:.3f}", flush=True)
    print("offsets m_b:", {b: round(v, 4) for b, v in off.items()}, flush=True)

    rows, prop, checks = [], [], dict(alg_dev=0.0, q_order_viol=0, conf_q_dev=0.0)
    for j, noise in enumerate(NOISES):
        dr = draws(j, inst)
        for variant, so in (("main", True), ("src_offsets_0", False)):
            for ratio in RATIOS:
                for n_eval in NEVALS:
                    for k in KS:
                        keep = variant == "main" and ratio == 1 and n_eval == 40
                        cov, wid, wink, ex = simulate(inst, sigma, dr, ratio * sigma, k, n_eval, so, keep=keep,
                                                      check=(n_eval == 40))
                        checks["alg_dev"] = max(checks["alg_dev"], ex["alg_dev"])
                        checks["q_order_viol"] += ex["q_order_viol"]
                        checks["conf_q_dev"] = max(checks["conf_q_dev"], ex["conf_q_dev"])
                        summarise(rows, dict(variant=variant, noise=noise, tau_sigma=ratio, n_eval=n_eval, k=k), cov, wid, wink)
                        if keep:
                            h = np.concatenate(ex["honest"]); t = np.concatenate(ex["test"])
                            # independent pairs: first honest score of replicate r vs first test score of replicate r+1
                            hh = np.concatenate([a.reshape(-1, k)[:, 0] for a in ex["honest"]])
                            tt = np.concatenate([a.reshape(-1, n_eval)[:, 0] for a in ex["test"]])
                            tt = np.roll(tt, 1)
                            prop.append(dict(noise=noise, k=k, var_ratio=float(h.var() / t.var()),
                                             var_ratio_theory=k * k / (k * k - 1),
                                             q90_ratio=float(np.quantile(np.abs(h), 0.9) / np.quantile(np.abs(t), 0.9)),
                                             q90_ratio_normal_theory=math.sqrt(k * k / (k * k - 1)),
                                             p_honest_gt_test=float(np.mean(np.abs(hh) > np.abs(tt))),
                                             n_honest=len(h), n_test=len(t)))
        print(f"{noise} done ({time.time() - t0:.1f} s)", flush=True)
    print(f"checks: max |conf_q vectorised - evaluate.conf_q| = {checks['conf_q_dev']:.2e}; "
          f"max |honest - k/(k-1)*in-sample| = {checks['alg_dev']:.2e}; replicates with q_iii < q_ii = {checks['q_order_viol']}", flush=True)
    if checks["conf_q_dev"] > 1e-12:
        raise SystemExit("vectorised conf_q does not match evaluate.conf_q; stopping")

    S = pd.DataFrame(rows); S.to_csv(os.path.join(out, "r6_summary.csv"), index=False)
    P = pd.DataFrame(prop); P.to_csv(os.path.join(out, "r6_property.csv"), index=False)

    # ---------------- gate
    M = S[S.variant == "main"].pivot_table(index=["noise", "tau_sigma", "n_eval", "k"], columns="method", values="mean_cov").reset_index()
    gs = M[(M.tau_sigma <= 2) & (M.k >= 5)].copy()
    gs["in_band"] = (gs.iii_honest >= BAND[0]) & (gs.iii_honest <= BAND[1])
    gs["ge_i"] = gs.iii_honest >= gs.i_bias
    gs["ge_ii"] = gs.iii_honest >= gs.ii_recal
    gs["ok"] = gs.in_band & gs.ge_i & gs.ge_ii
    assert len(gs) == 48, len(gs)
    verdict = "PASS" if gs.ok.all() else "FAIL"
    print(f"GATE: {verdict} ({int(gs.ok.sum())} of 48 gate scenarios satisfy both conditions; "
          f"in band {int(gs.in_band.sum())}, >= (i) {int(gs.ge_i.sum())}, >= (ii) {int(gs.ge_ii.sum())})", flush=True)

    figure(S, out, tau_m / sigma)
    report(out, S, P, M, gs, verdict, sigma, tau_m, off, N, G, dev, n_chk, checks, time.time() - t0)
    print(f"total {time.time() - t0:.1f} s", flush=True)


def figure(S, out, matr_ratio):
    d = S[(S.variant == "main") & (S.method == "iii_honest")]
    fig, axes = plt.subplots(1, 5, figsize=(12, 3.0), sharey=True)
    styles = {("Normal", 40): ("#2a6fbb", "-", "o"), ("Normal", 15): ("#2a6fbb", "--", "o"),
              ("t3", 40): ("#c0392b", "-", "s"), ("t3", 15): ("#c0392b", "--", "s")}
    for ax, ratio in zip(axes, RATIOS):
        ax.axhspan(*BAND, color="#2ca02c", alpha=0.12, lw=0)
        ax.axhline(0.90, color="0.5", lw=0.7, ls=":")
        for (noise, ne), (col, ls, mk) in styles.items():
            x = d[(d.tau_sigma == ratio) & (d.noise == noise) & (d.n_eval == ne)].sort_values("k")
            ax.plot(x.k, x.mean_cov, color=col, ls=ls, marker=mk, ms=3.5, lw=1.1, label=f"{noise}, n_eval = {ne}")
        ax.set_xscale("log"); ax.set_xticks(KS); ax.set_xticklabels(KS); ax.minorticks_off()
        ax.set_title(f"τ/σ = {ratio:g}", fontsize=9)
        ax.set_xlabel("k (labelled cells)", fontsize=8)
        ax.tick_params(labelsize=8)
    axes[0].set_ylabel("(iii) mean coverage", fontsize=8)
    axes[0].legend(frameon=False, fontsize=7, loc="lower left")
    lo = min(0.80, float(d.mean_cov.min()) - 0.01); hi = max(1.0, float(d.mean_cov.max()) + 0.005)
    axes[0].set_ylim(lo, hi)
    fig.suptitle(f"R6: honest recalibration (iii), shaded band 0.87–0.95 (MATR τ/σ ≈ {matr_ratio:.2f})", fontsize=9)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_r6_iii_coverage_vs_k.{ext}"), dpi=200)
    plt.close(fig)


def f3(x):
    return f"{x:.3f}"


def report(out, S, P, M, gs, verdict, sigma, tau_m, off, N, G, dev, n_chk, checks, secs):
    L = []
    A = L.append
    A("# R6 report: semi-synthetic simulation of few-shot recalibration\n")
    A("Protocol: docs/amendment_r6.md (committed before any R6 code). No earlier method, result or verdict changes.\n")
    A("## Fixed MATR ingredients\n")
    A(f"* Reproduction: {n_chk} in-range cell-runs of the 20 refitted R1 models match results/r1/per_cell_runs.csv "
      f"(S2, lgbm, a_split); max |deviation| = {dev:.2e}.")
    A(f"* sigma (pooled within-batch centred calibration residual SD) = **{sigma:.4f}** log10 (N = {N} cell-instance pairs, G = {G} groups).")
    A("* Observed R1 in-range offsets m_b (mean over seeds): " + ", ".join(f"{b} {v:+.4f}" for b, v in off.items()) + ".")
    A(f"* tau_MATR (RMS of m_b) = **{tau_m:.4f}** log10; **tau_MATR/sigma = {tau_m / sigma:.2f}**.")
    A(f"* Checks: vectorised conf_q vs evaluate.conf_q max |diff| = {checks['conf_q_dev']:.1e}; "
      f"honest = k/(k-1) x in-sample score, max |diff| = {checks['alg_dev']:.1e}; replicates with q_iii < q_ii: {checks['q_order_viol']}.")
    A(f"* Run time: {secs:.0f} s.\n")

    A(f"## Gate: **{verdict}**\n")
    A("Gate scenarios: tau/sigma <= 2, Normal or t3, k >= 5, n_eval 15 and 40 (48 scenarios, source offsets on). "
      "Condition 1: (iii) mean coverage in [0.87, 0.95]. Condition 2: (iii) >= (i) and >= (ii).\n")
    A(f"* Condition 1 holds in {int(gs.in_band.sum())} of 48; (iii) >= (i) in {int(gs.ge_i.sum())} of 48; "
      f"(iii) >= (ii) in {int(gs.ge_ii.sum())} of 48; all conditions in {int(gs.ok.sum())} of 48.")
    bad = gs[~gs.ok]
    if len(bad):
        A("\nGate scenarios that break a condition:\n")
        A("| noise | tau/sigma | n_eval | k | (i) | (ii) | (iii) | broken |")
        A("|---|---|---|---|---|---|---|---|")
        for r in bad.itertuples():
            br = [n for n, f in (("band", r.in_band), (">= (i)", r.ge_i), (">= (ii)", r.ge_ii)) if not f]
            A(f"| {r.noise} | {r.tau_sigma:g} | {r.n_eval} | {r.k} | {f3(r.i_bias)} | {f3(r.ii_recal)} | {f3(r.iii_honest)} | {', '.join(br)} |")
    A("")
    out_band = M[(M.iii_honest < BAND[0]) | (M.iii_honest > BAND[1])]
    A("## Where (iii) leaves the 0.87–0.95 band (full grid, source offsets on)\n")
    if len(out_band):
        A("| noise | tau/sigma | n_eval | k | (iii) mean coverage | side | in gate set |")
        A("|---|---|---|---|---|---|---|")
        for r in out_band.itertuples():
            ing = "yes" if (r.tau_sigma <= 2 and r.k >= 5) else "no"
            A(f"| {r.noise} | {r.tau_sigma:g} | {r.n_eval} | {r.k} | {f3(r.iii_honest)} | {'below' if r.iii_honest < BAND[0] else 'above'} | {ing} |")
    else:
        A("None.")
    A("")

    A("## Mean coverage by method (source offsets on, n_eval = 40)\n")
    W = S[(S.variant == "main") & (S.n_eval == 40)]
    for noise in NOISES:
        A(f"**{noise} noise.** Coverage of (a), (i), (ii), (iii); 10th percentile and mean width and Winkler score of (iii).\n")
        A("| tau/sigma | k | (a) | (i) | (ii) | (iii) | (iii) p10 | (iii) width | (iii) Winkler | (i) width |")
        A("|---|---|---|---|---|---|---|---|---|---|")
        for ratio in RATIOS:
            for k in KS:
                x = W[(W.noise == noise) & (W.tau_sigma == ratio) & (W.k == k)].set_index("method")
                A(f"| {ratio:g} | {k} | {f3(x.mean_cov.a_none)} | {f3(x.mean_cov.i_bias)} | {f3(x.mean_cov.ii_recal)} | "
                  f"{f3(x.mean_cov.iii_honest)} | {f3(x.p10_cov.iii_honest)} | {f3(x.mean_width.iii_honest)} | "
                  f"{f3(x.mean_winkler.iii_honest)} | {f3(x.mean_width.i_bias)} |")
        A("")
    A("n_eval = 15 gives the same mean coverage up to simulation noise (same draws) and a wider spread; all values are in r6_summary.csv.\n")

    A("## Property check: honest leave-one-out scores vs test-cell scores (tau/sigma = 1, n_eval = 40)\n")
    A("| noise | k | var ratio | theory k²/(k²−1) | q90 ratio of abs scores | Normal theory sqrt | P(abs honest > abs test) |")
    A("|---|---|---|---|---|---|---|")
    for r in P.itertuples():
        A(f"| {r.noise} | {r.k} | {f3(r.var_ratio)} | {f3(r.var_ratio_theory)} | {f3(r.q90_ratio)} | {f3(r.q90_ratio_normal_theory)} | {f3(r.p_honest_gt_test)} |")
    A("")

    A("## Secondary (not gate): source offsets set to 0\n")
    A("Only the held-out batch has an offset. (i)–(iii) then do not depend on tau (delta cancels it); shown at tau/sigma = 1, n_eval = 40.\n")
    Z = S[(S.variant == "src_offsets_0") & (S.n_eval == 40) & (S.tau_sigma == 1)]
    A("| noise | k | (a) | (i) | (ii) | (iii) | (iii) p10 | (iii) width |")
    A("|---|---|---|---|---|---|---|---|")
    for noise in NOISES:
        for k in KS:
            x = Z[(Z.noise == noise) & (Z.k == k)].set_index("method")
            A(f"| {noise} | {k} | {f3(x.mean_cov.a_none)} | {f3(x.mean_cov.i_bias)} | {f3(x.mean_cov.ii_recal)} | "
              f"{f3(x.mean_cov.iii_honest)} | {f3(x.p10_cov.iii_honest)} | {f3(x.mean_width.iii_honest)} |")
    Zg = S[(S.variant == "src_offsets_0") & (S.tau_sigma <= 2) & (S.k >= 5)].pivot_table(
        index=["noise", "tau_sigma", "n_eval", "k"], columns="method", values="mean_cov")
    ok = ((Zg.iii_honest >= BAND[0]) & (Zg.iii_honest <= BAND[1]) & (Zg.iii_honest >= Zg.i_bias) & (Zg.iii_honest >= Zg.ii_recal))
    A(f"\nFor information only: the gate conditions applied to this variant would hold in {int(ok.sum())} of {len(ok)} scenarios "
      f"((iii) range {f3(Zg.iii_honest.min())}–{f3(Zg.iii_honest.max())}). This does not change the verdict.\n")
    open(os.path.join(out, "r6_report.md"), "w", encoding="utf-8").write("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
