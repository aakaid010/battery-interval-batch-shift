"""Run all splits x seeds x models x interval methods; write per-cell and per-group results.

Usage: python -I src/evaluate.py <results_dir>   (reads <results_dir>/cells.csv)
Writes: <results_dir>/per_cell_runs.csv, <results_dir>/pilot_runs.csv
"""
import math, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.linear_model import ElasticNetCV
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import FEATURES  # noqa: E402

ALPHA = 0.10
SEEDS = range(5)
LGB = dict(n_estimators=300, learning_rate=0.05, num_leaves=15, bagging_fraction=0.8, bagging_freq=1,
           feature_fraction=0.8, min_data_in_leaf=5, verbosity=-1)


def conf_q(scores, alpha=ALPHA):
    n = len(scores)
    k = math.ceil((n + 1) * (1 - alpha))
    return np.inf if k > n else float(np.sort(scores)[k - 1])


def splits(df):
    n = len(df)
    for r in range(10):
        perm = np.random.default_rng(r).permutation(n)
        nt = round(0.3 * n)
        yield "S1", r, f"rep{r}", np.sort(perm[nt:]), np.sort(perm[:nt])
    for k, b in enumerate(sorted(df.batch.unique())):
        m = (df.batch == b).values
        yield "S2", 100 + k, b, np.where(~m)[0], np.where(m)[0]
    for k, c in enumerate(sorted(df.pcluster.unique())):
        m = (df.pcluster == c).values
        yield "S3", 200 + k, f"cluster{c}", np.where(~m)[0], np.where(m)[0]


def fit_models(X, y, seed):
    enet = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                         ElasticNetCV(l1_ratio=[.1, .5, .7, .9, .95, .99, 1],
                                      cv=KFold(5, shuffle=True, random_state=seed), max_iter=50000))
    enet.fit(X, y)
    point = lgb.LGBMRegressor(**LGB, random_state=seed).fit(X, y)
    qlo = lgb.LGBMRegressor(**LGB, objective="quantile", alpha=0.05, random_state=seed).fit(X, y)
    qhi = lgb.LGBMRegressor(**LGB, objective="quantile", alpha=0.95, random_state=seed).fit(X, y)
    return {"enet": enet, "lgbm": point}, (qlo, qhi)


def main(res_dir, cells_csv=None, features=None):
    """cells_csv defaults to <res_dir>/cells.csv; features defaults to the pilot FEATURES."""
    os.makedirs(res_dir, exist_ok=True)
    features = list(FEATURES if features is None else features)
    print("features:", features, flush=True)
    df = pd.read_csv(cells_csv or os.path.join(res_dir, "cells.csv"))
    X = df[features].values
    y = df["y"].values
    recs = []
    t0 = time.time()
    for split, inst, name, tr, te in splits(df):
        for s in SEEDS:
            rng = np.random.default_rng(1000 * inst + s)
            ncal = round(0.25 * len(tr))
            cal = np.sort(rng.choice(tr, ncal, replace=False))
            prop = np.setdiff1d(tr, cal)
            pts, (qlo, qhi) = fit_models(X[prop], y[prop], s)
            out = []  # (model, method, lo, hi, applicable)
            for mname, m in pts.items():
                pc, pt = m.predict(X[cal]), m.predict(X[te])
                rc = np.abs(y[cal] - pc)
                q = conf_q(rc)
                out.append((mname, "a_split", pt - q, pt + q, np.ones(len(te), bool), len(cal)))
                lo, hi, app = np.full(len(te), np.nan), np.full(len(te), np.nan), np.zeros(len(te), bool)
                cb = df.batch.values[cal]
                for j, b in enumerate(df.batch.values[te]):
                    sel = cb == b
                    if sel.any():
                        qb = conf_q(rc[sel])
                        lo[j], hi[j], app[j] = pt[j] - qb, pt[j] + qb, True
                out.append((mname, "c_mondrian_batch", lo, hi, app, len(cal)))
            lc, hc = qlo.predict(X[cal]), qhi.predict(X[cal])
            q = conf_q(np.maximum(lc - y[cal], y[cal] - hc))
            out.append(("lgbm_quantile", "b_cqr", qlo.predict(X[te]) - q, qhi.predict(X[te]) + q,
                        np.ones(len(te), bool), len(cal)))
            for mname, meth, lo, hi, app, nc in out:
                for j, i in enumerate(te):
                    recs.append(dict(split=split, instance=name, seed=s, model=mname, method=meth,
                                     cell_id=df.cell_id[i], batch=df.batch[i], pcluster=int(df.pcluster[i]),
                                     y=y[i], lo=lo[j], hi=hi[j], applicable=bool(app[j]),
                                     covered=bool(app[j] and lo[j] <= y[i] <= hi[j]),
                                     n_train_proper=len(prop), n_cal=nc))
        print(f"{split} {name} done ({time.time() - t0:.0f}s)", flush=True)
    pc = pd.DataFrame(recs)
    pc["width_log10"] = pc.hi - pc.lo
    pc["width_cycles"] = 10 ** pc.hi - 10 ** pc.lo
    pc.to_csv(os.path.join(res_dir, "per_cell_runs.csv"), index=False)

    # per-group aggregates
    rows = []
    keys = ["split", "instance", "seed", "model", "method"]
    for k, g in pc.groupby(keys):
        base = dict(zip(keys, k))
        groups = [("pooled", "all", g)]
        if base["split"] == "S1":
            groups += [("batch", b, gg) for b, gg in g.groupby("batch")]
            groups += [("pcluster", f"cluster{c}", gg) for c, gg in g.groupby("pcluster")]
        else:
            groups += [("heldout", base["instance"], g)]
        for gt, gname, gg in groups:
            a = gg[gg.applicable]
            fin = np.isfinite(a.width_log10)
            rows.append(dict(**base, group_type=gt, group=gname, n_test=len(gg), n_applicable=len(a),
                             coverage=a.covered.mean() if len(a) else np.nan,
                             mean_width_log10=a.width_log10[fin].mean() if fin.any() else np.nan,
                             median_width_cycles=a.width_cycles[fin].median() if fin.any() else np.nan,
                             n_infinite=int((~fin).sum()), n_cal=int(gg.n_cal.iloc[0]),
                             n_train_proper=int(gg.n_train_proper.iloc[0])))
    pd.DataFrame(rows).to_csv(os.path.join(res_dir, "pilot_runs.csv"), index=False)
    print("wrote", len(rows), "group rows;", len(pc), "cell rows")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("res_dir")
    ap.add_argument("--cells", default=None, help="cells.csv path (default <res_dir>/cells.csv)")
    ap.add_argument("--drop-ir", action="store_true", help="R1: drop IR2 and IR100_minus_IR2")
    a = ap.parse_args()
    feats = [f for f in FEATURES if not (a.drop_ir and f in ("IR2", "IR100_minus_IR2"))]
    main(a.res_dir, a.cells, feats)
