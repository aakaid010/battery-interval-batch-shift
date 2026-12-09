"""Confirmatory evaluation per dataset (docs/protocol_confirmatory.md).

Usage: python -I src/conf_eval.py <dataset_results_dir>
Reads cells.csv + features.json there; writes runs.csv and folds.csv there.
"""
import json, math, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB  # noqa: E402  (same hyperparameters)

ALPHA, Z90 = 0.10, 1.6448536269514722
KS, NDRAW, SEEDS = [2, 3, 5, 8], 20, range(5)


def conf_q(scores):
    n = len(scores)
    k = math.ceil((n + 1) * (1 - ALPHA))
    return np.inf if k > n else float(np.sort(scores)[k - 1])


def winkler(lo, hi, y):
    return (hi - lo) + (2 / ALPHA) * np.clip(lo - y, 0, None) + (2 / ALPHA) * np.clip(y - hi, 0, None)


def fit(X, y, s):
    return lgb.LGBMRegressor(**LGB, random_state=s).fit(X, y)


def main(d):
    df = pd.read_csv(os.path.join(d, "cells.csv"))
    feats = json.load(open(os.path.join(d, "features.json")))["features"]
    X, y, life, grp = df[feats].values, df.y.values, df.cycle_life.values, df.group.values
    counts = df.group.value_counts()
    held = sorted(g for g, n in counts.items() if n >= 8)
    folds = []
    rows, t0 = [], time.time()
    if len(held) < 2:
        print(f"NOT EVALUABLE: {len(held)} group(s) with >= 8 kept cells", flush=True)
    for g_i, g in enumerate(held if len(held) >= 2 else []):
        te = np.where(grp == g)[0]
        tr = np.where(grp != g)[0]
        lo_r, hi_r = life[tr].min(), life[tr].max()
        pool = te[(life[te] >= lo_r) & (life[te] <= hi_r)]
        folds.append(dict(group=g, n_group=len(te), n_train=len(tr), train_life_min=lo_r, train_life_max=hi_r,
                          n_pool=len(pool), n_out_of_range=len(te) - len(pool),
                          source_groups=",".join(sorted(set(grp[tr])))))
        for s in SEEDS:
            rng = np.random.default_rng(1000 * (100 + g_i) + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            m = fit(X[prop], y[prop], s)
            src = np.abs(y[cal] - m.predict(X[cal]))
            q_src = conf_q(src)
            yhat = dict(zip(te, m.predict(X[te])))
            # (iv): leave-one-source-group-out residuals, centred within each source group
            e_all = []
            for c in sorted(set(grp[tr])):
                ho = tr[grp[tr] == c]
                if len(ho) < 2:
                    continue
                trc = tr[grp[tr] != c]
                r = y[ho] - fit(X[trc], y[trc], s).predict(X[ho])
                e_all.append(r - r.mean())
            e = np.concatenate(e_all)
            q_w = conf_q(np.abs(e))
            sigma_w = float(np.sqrt(np.sum(e ** 2) / (len(e) - len(e_all))))
            yhat4 = dict(zip(te, fit(X[tr], y[tr], s).predict(X[te])))
            for k in KS:
                if len(pool) < k + 3:
                    continue
                for dr in range(NDRAW):
                    K = np.random.default_rng(100000 + 1000 * g_i + 10 * k + dr).choice(pool, k, replace=False)
                    E = np.setdiff1d(pool, K)
                    yE, yK = y[E], y[K]
                    pk, pe = np.array([yhat[i] for i in K]), np.array([yhat[i] for i in E])
                    rk = yK - pk
                    delta = float(rk.mean())
                    loo = (rk.sum() - rk) / (k - 1)
                    q_iii = conf_q(np.concatenate([src, np.abs(rk - loo)]))
                    pk4, pe4 = np.array([yhat4[i] for i in K]), np.array([yhat4[i] for i in E])
                    b_hat = float(np.mean(yK - pk4))
                    half4 = q_w + Z90 * sigma_w / np.sqrt(k)
                    for meth, p, c, h in (("a_none", pe, 0.0, q_src), ("i_bias", pe, delta, q_src),
                                          ("iii_honest", pe, delta, q_iii), ("iv_batch", pe4, b_hat, half4)):
                        lo, hi = p + c - h, p + c + h
                        cov = (yE >= lo) & (yE <= hi)
                        rows.append(dict(group=g, k=k, draw=dr, seed=s, method=meth, n_pool=len(pool), n_eval=len(E),
                                         coverage=cov.mean(), width=float(np.mean(hi - lo)),
                                         winkler=float(np.mean(winkler(lo, hi, yE))),
                                         signed_err=float(np.mean(p + c - yE)), half=h, finite=bool(np.isfinite(h)),
                                         n_cal=len(cal), q_src=q_src, q_w=q_w, sigma_w=sigma_w))
        print(f"{os.path.basename(d)} {g} done ({time.time() - t0:.0f}s)", flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(d, "runs.csv"), index=False)
    pd.DataFrame(folds).to_csv(os.path.join(d, "folds.csv"), index=False)


if __name__ == "__main__":
    main(sys.argv[1])
