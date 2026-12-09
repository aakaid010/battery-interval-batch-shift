"""Amendment R2: few-shot bias correction / recalibration on S2, plus GPR (secondary).

Usage: python -I src/r2.py <cells_csv> <r1_dir> <out_dir>
Writes: <out_dir>/r2_runs.csv, <out_dir>/gpr_runs.csv, <out_dir>/gpr_cells.csv
"""
import os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, RBF, WhiteKernel
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import LGB, conf_q, splits, ALPHA  # noqa: E402
from features import FEATURES  # noqa: E402

FEATS = [f for f in FEATURES if f not in ("IR2", "IR100_minus_IR2")]
KS = [1, 2, 3, 5, 8]
NDRAW = 20
SEEDS = range(5)
Z90 = 1.6448536269514722


def winkler(lo, hi, y, alpha=ALPHA):
    return (hi - lo) + (2 / alpha) * np.clip(lo - y, 0, None) + (2 / alpha) * np.clip(y - hi, 0, None)


def main(cells_csv, r1_dir, out):
    os.makedirs(out, exist_ok=True)
    df = pd.read_csv(cells_csv)
    X, y = df[FEATS].values, df["y"].values
    life = df.cycle_life.values
    r1 = pd.read_csv(os.path.join(r1_dir, "per_cell_runs.csv"))
    r1 = r1[(r1.split == "S2") & (r1.model == "lgbm") & (r1.method == "a_split")]
    batches = sorted(df.batch.unique())
    rows, t0 = [], time.time()
    max_dev = 0.0
    for split, inst, name, tr, te in splits(df):
        if split != "S2":
            continue
        bi = batches.index(name)
        lo_r, hi_r = life[tr].min(), life[tr].max()
        pool = te[(life[te] >= lo_r) & (life[te] <= hi_r)]
        for s in SEEDS:
            rng = np.random.default_rng(1000 * inst + s)
            cal = np.sort(rng.choice(tr, round(0.25 * len(tr)), replace=False))
            prop = np.setdiff1d(tr, cal)
            m = lgb.LGBMRegressor(**LGB, random_state=s).fit(X[prop], y[prop])
            src_scores = np.abs(y[cal] - m.predict(X[cal]))
            q_src = conf_q(src_scores)
            yhat = dict(zip(te, m.predict(X[te])))
            # reproduction check against R1
            ref = r1[(r1.instance == name) & (r1.seed == s)].set_index("cell_id")
            for i in te:
                r = ref.loc[df.cell_id[i]]
                max_dev = max(max_dev, abs(r.lo - (yhat[i] - q_src)), abs(r.hi - (yhat[i] + q_src)))
            if max_dev > 1e-9:
                raise SystemExit(f"base does not reproduce R1 (max deviation {max_dev}); stopping")
            for k in KS:
                for d in range(NDRAW):
                    K = np.random.default_rng(100000 + 1000 * bi + 10 * k + d).choice(pool, k, replace=False)
                    E = np.setdiff1d(pool, K)
                    pk = np.array([yhat[i] for i in K])
                    pe = np.array([yhat[i] for i in E])
                    delta = float(np.mean(y[K] - pk))
                    new_scores = np.abs(y[K] - (pk + delta))
                    q_new = conf_q(np.concatenate([src_scores, new_scores]))
                    for meth, c, q in (("none", 0.0, q_src), ("i_bias", delta, q_src), ("ii_recal", delta, q_new)):
                        lo, hi = pe + c - q, pe + c + q
                        cov = (y[E] >= lo) & (y[E] <= hi)
                        rows.append(dict(heldout=name, k=k, draw=d, seed=s, method=meth, n_pool=len(pool),
                                         n_eval=len(E), delta=delta, q=q, q_src=q_src, coverage=cov.mean(),
                                         width=float(np.mean(hi - lo)), winkler=float(np.mean(winkler(lo, hi, y[E]))),
                                         signed_err=float(np.mean(pe + c - y[E]))))
        print(f"{name} done ({time.time() - t0:.0f}s)", flush=True)
    print(f"R1 base reproduced: max |deviation| = {max_dev:.2e}", flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(out, "r2_runs.csv"), index=False)

    # ---- GPR (secondary) ----
    grows, gcells = [], []
    for split, inst, name, tr, te in splits(df):
        if split == "S3":
            continue
        lo_r, hi_r = life[tr].min(), life[tr].max()
        inr = (life[te] >= lo_r) & (life[te] <= hi_r)
        for s in SEEDS:
            sc = StandardScaler().fit(X[tr])
            kern = ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=0.1)
            gp = GaussianProcessRegressor(kernel=kern, normalize_y=True, n_restarts_optimizer=5,
                                          random_state=s).fit(sc.transform(X[tr]), y[tr])
            mu, sd = gp.predict(sc.transform(X[te]), return_std=True)
            lo, hi = mu - Z90 * sd, mu + Z90 * sd
            cov = (y[te] >= lo) & (y[te] <= hi)
            for subset, msk in (("all", np.ones(len(te), bool)), ("in_range", inr)):
                if split == "S1" and subset == "in_range":
                    continue
                if msk.sum() == 0:
                    continue
                grows.append(dict(split=split, instance=name, seed=s, subset=subset, n=int(msk.sum()),
                                  coverage=cov[msk].mean(), width=float(np.mean((hi - lo)[msk])),
                                  winkler=float(np.mean(winkler(lo, hi, y[te])[msk])),
                                  signed_err=float(np.mean((mu - y[te])[msk])), kernel=str(gp.kernel_)))
            for j, i in enumerate(te):
                gcells.append(dict(split=split, instance=name, seed=s, cell_id=df.cell_id[i], batch=df.batch[i],
                                   y=y[i], mu=mu[j], sd=sd[j], covered=bool(cov[j]), in_range=bool(inr[j])))
        print(f"GPR {split} {name} done ({time.time() - t0:.0f}s)", flush=True)
    pd.DataFrame(grows).to_csv(os.path.join(out, "gpr_runs.csv"), index=False)
    pd.DataFrame(gcells).to_csv(os.path.join(out, "gpr_cells.csv"), index=False)


if __name__ == "__main__":
    main(*sys.argv[1:4])
