"""Post-hoc diagnostic for R4 method (v) (NOT pre-registered; added 2026-12-11 on request):
how separable is each held-out MATR batch from the source batches?

Uses the same classifier as (v) in src/r4.py (StandardScaler + LogisticRegression(max_iter=1000),
features only, class 0 = all source cells, class 1 = all held-out-batch cells), but scores it out of
fold: 5-fold stratified CV, scaler fit inside each fold, repeated with shuffle seeds 0-4.
Joins the share of infinite (v) intervals and the Kish ESS from results/r4/.

Usage: python -I src/r4_v_separability.py <repo_root>
Writes: results/r4/r4_v_separability.csv
"""
import os, sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r2 import FEATS  # noqa: E402


def main(root):
    df = pd.read_csv(os.path.join(root, "results", "cells.csv"))
    r4 = os.path.join(root, "results", "r4")
    summ = pd.read_csv(os.path.join(r4, "r4_summary.csv"))
    vd = pd.read_csv(os.path.join(r4, "r4_v_diag.csv"))
    rows = []
    for b in sorted(df.batch.unique()):
        X = df[FEATS].values
        yc = (df.batch == b).astype(int).values  # 1 = held-out batch b, 0 = the three source batches
        aucs = []
        for cv_seed in range(5):
            cv = StratifiedKFold(5, shuffle=True, random_state=cv_seed)
            pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            s = cross_val_predict(pipe, X, yc, cv=cv, method="decision_function")
            aucs.append(roc_auc_score(yc, s))
        v = summ[(summ.method == "v_weighted")].set_index("heldout").loc[b]
        d = vd[vd.heldout == b]
        rows.append(dict(heldout=b, n_target=int(yc.sum()), n_source=int((1 - yc).sum()),
                         share_infinite=v.n_inf / v.n_cells,
                         auc_cv_mean=float(np.mean(aucs)), auc_cv_min=float(np.min(aucs)),
                         auc_cv_max=float(np.max(aucs)), auc_in_sample=float(d.auc_in_sample.iloc[0]),
                         ess_mean=float(d.ess_cal.mean()), ess_min=float(d.ess_cal.min()),
                         ess_max=float(d.ess_cal.max()), n_cal=int(d.n_cal.iloc[0])))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(r4, "r4_v_separability.csv"), index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
