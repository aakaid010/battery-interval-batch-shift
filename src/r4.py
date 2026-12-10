"""Amendment R4 (docs/amendment_r4.md): baselines (v), (vi), (vi-w) on MATR S2, and the
miss-direction diagnostic of method (a) on the confirmation sets.

Usage: python -I src/r4.py <repo_root>
Writes per-part files to results/r4/parts/ (a finished part is skipped on restart):
  runs_<batch>.csv, vdiag_<batch>.csv   Part 1, one per held-out MATR batch
  diag_<dataset>.csv                    Part 2, per-cell (a) predictions, one per confirmation dataset
"""
import json, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.special import logsumexp
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB, conf_q, splits, ALPHA  # noqa: E402
from r2 import FEATS, KS, NDRAW, SEEDS, winkler  # noqa: E402

TOL = 1e-9


def row(name, k, d, s, meth, n_pool, lo, hi, yE, centre, q):
    cov = (yE >= lo) & (yE <= hi)
    fin = np.isfinite(lo) & np.isfinite(hi)
    return dict(heldout=name, k=k, draw=d, seed=s, method=meth, n_pool=n_pool, n_eval=len(yE),
                coverage=cov.mean(), width=float(np.mean(hi - lo)), winkler=float(np.mean(winkler(lo, hi, yE))),
                signed_err=float(np.mean(centre - yE)), q=float(np.mean(q)), n_inf=int((~fin).sum()),
                n_finite=int(fin.sum()), n_finite_covered=int((cov & fin).sum()))


def weighted_q(V, lw_cal, lw_x, level=1 - ALPHA):
    """Tibshirani et al. (2019) weighted quantile; the test point's mass sits at +inf."""
    logZ = logsumexp(np.append(lw_cal, lw_x))
    order = np.argsort(V)
    cum = np.cumsum(np.exp(lw_cal[order] - logZ))
    j = np.searchsorted(cum, level, side="left")  # first index with cum >= level
    return np.inf if j >= len(V) else float(V[order][j])


def part1(root, parts):
    df = pd.read_csv(os.path.join(root, "results", "cells.csv"))
    X, y, life = df[FEATS].values, df["y"].values, df.cycle_life.values
    batches = sorted(df.batch.unique())
    r3 = pd.read_csv(os.path.join(root, "results", "r3", "r3_runs.csv"))
    key = ["heldout", "k", "draw", "seed", "method"]
    for split, inst, name, tr, te in splits(df):
        if split != "S2":
            continue
        out = os.path.join(parts, f"runs_{name}.csv")
        if os.path.exists(out):
            print(f"Part 1 {name}: already done, skipped", flush=True)
            continue
        t0 = time.time()
        bi = batches.index(name)
        pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
        # (v) classifier: source cells (0) vs all held-out-batch cells (1); features only
        Xc = np.vstack([X[tr], X[te]])
        yc = np.r_[np.zeros(len(tr)), np.ones(len(te))]
        sc = StandardScaler().fit(Xc)
        clf = LogisticRegression(max_iter=1000).fit(sc.transform(Xc), yc)
        logit = dict(zip(np.r_[tr, te], clf.decision_function(sc.transform(Xc))))  # log w = log odds
        auc = roc_auc_score(yc, clf.decision_function(sc.transform(Xc)))
        rows, vdiag = [], []
        for s in SEEDS:
            rng = np.random.default_rng(1000 * inst + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            m = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            src = np.abs(y[cal] - m.predict(X[cal]))
            q_src = conf_q(src)
            yhat = dict(zip(te, m.predict(X[te])))
            # ---- (v) weighted split conformal, k-independent, evaluated on the full pool
            lw_cal = np.array([logit[i] for i in cal])
            assert abs(weighted_q(src, np.zeros(len(cal)), 0.0) - q_src) < 1e-12  # equal weights == split conformal
            qv = np.array([weighted_q(src, lw_cal, logit[i]) for i in pool])
            pp = np.array([yhat[i] for i in pool])
            rows.append(row(name, 0, -1, s, "v_weighted", len(pool), pp - qv, pp + qv, y[pool], pp, qv))
            wn = np.exp(lw_cal - lw_cal.max())
            vdiag.append(dict(heldout=name, seed=s, auc_in_sample=auc, n_cal=len(cal),
                              ess_cal=float(wn.sum() ** 2 / (wn ** 2).sum()),
                              share_inf=float(np.mean(~np.isfinite(qv))),
                              q_v_median_finite=float(np.median(qv[np.isfinite(qv)])) if np.isfinite(qv).any() else np.inf,
                              q_src=q_src))
            for k in KS:
                for d in range(NDRAW):
                    K = np.random.default_rng(100000 + 1000 * bi + 10 * k + d).choice(pool, k, replace=False)
                    E = np.setdiff1d(pool, K)
                    yE, yK = y[E], y[K]
                    pk, pe = np.array([yhat[i] for i in K]), np.array([yhat[i] for i in E])
                    rk = yK - pk
                    delta = float(rk.mean())
                    n_ = len(pool)
                    rows.append(row(name, k, d, s, "none", n_, pe - q_src, pe + q_src, yE, pe, q_src))
                    rows.append(row(name, k, d, s, "i_bias", n_, pe + delta - q_src, pe + delta + q_src, yE,
                                    pe + delta, q_src))
                    if k >= 2:
                        loo = (rk.sum() - rk) / (k - 1)
                        q_iii = conf_q(np.concatenate([src, np.abs(rk - loo)]))
                        rows.append(row(name, k, d, s, "iii_honest", n_, pe + delta - q_iii, pe + delta + q_iii, yE,
                                        pe + delta, q_iii))
                    for meth, wK in (("vi_refit", 1.0), ("vi_refit_w5", 5.0)):
                        idx = np.r_[prop, K]
                        sw = np.r_[np.ones(len(prop)), np.full(k, wK)]
                        mr = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[idx], y[idx], sample_weight=sw)
                        qr = conf_q(np.abs(y[cal] - mr.predict(X[cal])))
                        per = mr.predict(X[E])
                        rows.append(row(name, k, d, s, meth, n_, per - qr, per + qr, yE, per, qr))
            print(f"Part 1 {name} seed {s} ({time.time() - t0:.0f}s)", flush=True)
        runs = pd.DataFrame(rows)
        # reproduction check of (a)/(i)/(iii) against R3, run by run
        ref = r3[(r3.heldout == name) & r3.method.isin(["none", "i_bias", "iii_honest"])]
        mm = runs.merge(ref[key + ["coverage", "width", "q"]], on=key, suffixes=("", "_r3"))
        dev = max((mm.coverage - mm.coverage_r3).abs().max(), (mm.width - mm.width_r3).abs().max(),
                  (mm.q - mm.q_r3).abs().max())
        print(f"Part 1 {name}: R3 rows matched {len(mm)} of {len(ref)}; max |deviation| = {dev:.2e}", flush=True)
        if len(mm) != len(ref) or dev > TOL:
            raise SystemExit(f"R4 does not reproduce R3 (a)/(i)/(iii) for {name}; stopping")
        pd.DataFrame(vdiag).to_csv(os.path.join(parts, f"vdiag_{name}.csv"), index=False)
        runs.to_csv(out, index=False)  # written last: its existence marks the part as finished


def part2(root, parts):
    for ds in ("SNL", "Tongji", "ZN-coin"):
        out = os.path.join(parts, f"diag_{ds}.csv")
        if os.path.exists(out):
            print(f"Part 2 {ds}: already done, skipped", flush=True)
            continue
        d = os.path.join(root, "results", "conf", ds)
        df = pd.read_csv(os.path.join(d, "cells.csv"))
        feats = json.load(open(os.path.join(d, "features.json")))["features"]
        X, y, life, grp = df[feats].values, df.y.values, df.cycle_life.values, df.group.values
        stored = pd.read_csv(os.path.join(d, "runs.csv"))
        stored = stored[stored.method == "a_none"]
        counts = df.group.value_counts()
        held = sorted(g for g, n in counts.items() if n >= 8)
        recs, n_checked, dev = [], 0, 0.0
        for g_i, g in enumerate(held):
            te, tr = np.where(grp == g)[0], np.where(grp != g)[0]
            pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
            for s in SEEDS:
                rng = np.random.default_rng(1000 * (100 + g_i) + s)
                cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
                prop = np.setdiff1d(tr, cal)
                m = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
                q_src = conf_q(np.abs(y[cal] - m.predict(X[cal])))
                yhat = dict(zip(pool, m.predict(X[pool])))
                st = stored[(stored.group == g) & (stored.seed == s)]
                for r in st.itertuples():
                    K = np.random.default_rng(100000 + 1000 * g_i + 10 * r.k + r.draw).choice(pool, r.k, replace=False)
                    E = np.setdiff1d(pool, K)
                    se = float(np.mean([yhat[i] - y[i] for i in E]))
                    dq = 0.0 if (np.isinf(q_src) and np.isinf(r.q_src)) else abs(q_src - r.q_src)
                    dev = max(dev, abs(se - r.signed_err), dq)
                    n_checked += 1
                for i in pool:
                    lo, hi = yhat[i] - q_src, yhat[i] + q_src
                    recs.append(dict(dataset=ds, group=g, seed=s, cell_id=df.cell_id[i], y=y[i], yhat=yhat[i],
                                     err=yhat[i] - y[i], q_src=q_src, n_cal=len(cal), lo=lo, hi=hi,
                                     miss_above=bool(y[i] > hi), miss_below=bool(y[i] < lo)))
        print(f"Part 2 {ds}: a_none rows checked {n_checked} of {len(stored)}; max |deviation| = {dev:.2e}", flush=True)
        if n_checked != len(stored) or dev > TOL:
            raise SystemExit(f"R4 does not reproduce the confirmatory (a) runs for {ds}; stopping")
        pd.DataFrame(recs).to_csv(out, index=False)


if __name__ == "__main__":
    root = sys.argv[1]
    parts = os.path.join(root, "results", "r4", "parts")
    os.makedirs(parts, exist_ok=True)
    part2(root, parts)  # fast; then the long Part 1
    part1(root, parts)
