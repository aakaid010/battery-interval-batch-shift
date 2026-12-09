"""Amendment R3: honest recalibration (iii) and batch-effect conformal (iv) on S2.

Usage: python -I src/r3.py <cells_csv> <r2_dir> <out_dir>
Writes: <out_dir>/r3_runs.csv, <out_dir>/r3_iv_params.csv
"""
import os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB, conf_q, splits  # noqa: E402
from r2 import FEATS, KS, NDRAW, SEEDS, Z90, winkler  # noqa: E402


def interval_rows(name, k, d, s, meth, pe, yE, c, half, n_pool, extra=None):
    lo, hi = pe + c - half, pe + c + half
    cov = (yE >= lo) & (yE <= hi)
    return dict(heldout=name, k=k, draw=d, seed=s, method=meth, n_pool=n_pool, n_eval=len(yE),
                coverage=cov.mean(), width=float(np.mean(hi - lo)),
                winkler=float(np.mean(winkler(lo, hi, yE))), signed_err=float(np.mean(pe + c - yE)),
                **(extra or {}))


def main(cells_csv, r2_dir, out):
    os.makedirs(out, exist_ok=True)
    df = pd.read_csv(cells_csv)
    X, y, life, batch = df[FEATS].values, df["y"].values, df.cycle_life.values, df.batch.values
    batches = sorted(df.batch.unique())
    rows, params, t0 = [], [], time.time()
    for split, inst, name, tr, te in splits(df):
        if split != "S2":
            continue
        bi = batches.index(name)
        pool = te[(life[te] >= life[tr].min()) & (life[te] <= life[tr].max())]
        for s in SEEDS:
            # base for (0)-(iii): identical to R2
            rng = np.random.default_rng(1000 * inst + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            m = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            src = np.abs(y[cal] - m.predict(X[cal]))
            q_src = conf_q(src)
            yhat = dict(zip(te, m.predict(X[te])))
            # (iv): leave-one-source-batch-out residuals, within-batch centring
            e_all = []
            for c in sorted(set(batch[tr])):
                tr_c, ho_c = tr[batch[tr] != c], tr[batch[tr] == c]
                mc = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[tr_c], y[tr_c])
                r = y[ho_c] - mc.predict(X[ho_c])
                e_all.append(r - r.mean())
            e = np.concatenate(e_all)
            q_w = conf_q(np.abs(e))
            sigma_w = float(np.sqrt(np.sum(e ** 2) / (len(e) - len(e_all))))
            m_all = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[tr], y[tr])
            yhat4 = dict(zip(te, m_all.predict(X[te])))
            params.append(dict(heldout=name, seed=s, n_source=len(e), q_w=q_w, sigma_w=sigma_w, q_src=q_src))
            for k in KS:
                for d in range(NDRAW):
                    K = np.random.default_rng(100000 + 1000 * bi + 10 * k + d).choice(pool, k, replace=False)
                    E = np.setdiff1d(pool, K)
                    yE, yK = y[E], y[K]
                    pk, pe = np.array([yhat[i] for i in K]), np.array([yhat[i] for i in E])
                    rk = yK - pk
                    delta = float(rk.mean())
                    q_ii = conf_q(np.concatenate([src, np.abs(rk - delta)]))
                    np_ = len(pool)
                    rows.append(interval_rows(name, k, d, s, "none", pe, yE, 0.0, q_src, np_, dict(q=q_src)))
                    rows.append(interval_rows(name, k, d, s, "i_bias", pe, yE, delta, q_src, np_, dict(q=q_src)))
                    rows.append(interval_rows(name, k, d, s, "ii_recal", pe, yE, delta, q_ii, np_, dict(q=q_ii)))
                    if k >= 2:
                        loo = (rk.sum() - rk) / (k - 1)  # bias from the other k-1 cells
                        honest = np.abs(rk - loo)
                        q_iii = conf_q(np.concatenate([src, honest]))
                        rows.append(interval_rows(name, k, d, s, "iii_honest", pe, yE, delta, q_iii, np_,
                                                  dict(q=q_iii)))
                    pk4, pe4 = np.array([yhat4[i] for i in K]), np.array([yhat4[i] for i in E])
                    b_hat = float(np.mean(yK - pk4))
                    half4 = q_w + Z90 * sigma_w / np.sqrt(k)
                    rows.append(interval_rows(name, k, d, s, "iv_batch", pe4, yE, b_hat, half4, np_,
                                              dict(q=half4, q_w=q_w, sigma_w=sigma_w)))
                    rows.append(interval_rows(name, k, d, s, "none_iv_model", pe4, yE, 0.0, q_w, np_, dict(q=q_w)))
        print(f"{name} done ({time.time() - t0:.0f}s)", flush=True)
    runs = pd.DataFrame(rows)
    # reproduction check of (0), (i), (ii) against R2
    r2 = pd.read_csv(os.path.join(r2_dir, "r2_runs.csv"))
    key = ["heldout", "k", "draw", "seed", "method"]
    mm = runs.merge(r2[key + ["coverage", "width", "q"]], on=key, suffixes=("", "_r2"))
    dev = max(np.abs(mm.coverage - mm.coverage_r2).max(), np.abs(mm.width - mm.width_r2).max(),
              np.abs(mm.q - mm.q_r2).max())
    print(f"R2 rows matched: {len(mm)} of {len(r2)}; max |deviation| = {dev:.2e}", flush=True)
    if len(mm) != len(r2) or dev > 1e-9:
        raise SystemExit("R3 does not reproduce R2 methods (0)/(i)/(ii); stopping")
    runs.to_csv(os.path.join(out, "r3_runs.csv"), index=False)
    pd.DataFrame(params).to_csv(os.path.join(out, "r3_iv_params.csv"), index=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])
