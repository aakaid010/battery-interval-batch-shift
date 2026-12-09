"""Build the per-cell table (labels, features, groups) from data/cells/*.npz.

Usage: python -I src/features.py <cells_dir> <labels_json> <out_dir>
Writes: <out_dir>/cells.csv, dropped_cells.csv, data_summary.md, feature_availability.csv
"""
import glob, json, os, sys
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

EOL_TOL_AH = 0.005
WINDOWS = [(0, 20), (20, 40), (40, 60), (60, 80)]
DATES = {"b1": "2017-05-12", "b2": "2017-06-30", "b3": "2018-04-12", "b4": "2019-01-24"}


def protocol_vector(stages):
    """SOC-weighted mean C-rate in each window. Returns (vector, mapped_ok, string)."""
    starts = [s.get("start_soc") for s in stages]
    rates = [s.get("rate_in_C") for s in stages]
    if all(v is not None for v in starts) and max(starts) <= 1:  # b4 stores fractions, b1-b3 percent
        starts = [100 * v for v in starts]
    starts = [round(v, 6) if v is not None else None for v in starts]
    desc = "-".join(f"{r}C@{s:g}" for r, s in zip(rates, starts))
    ok = all(v is not None for v in starts + rates) and starts[0] == 0 and all(
        np.diff(starts) >= 0) and max(starts) <= 80 and max(starts) > 1
    if ok:
        bounds = [(starts[i], starts[i + 1] if i + 1 < len(starts) else 80.0) for i in range(len(stages))]
    else:
        k = len(stages)
        bounds = [(80 * i / k, 80 * (i + 1) / k) for i in range(k)]
    vec = []
    for lo, hi in WINDOWS:
        w = np.array([max(0.0, min(hi, b1) - max(lo, b0)) for b0, b1 in bounds])
        vec.append(float(np.dot(w, rates) / w.sum()))
    return vec, ok, desc


def cycle_life(cyc, qd, nominal):
    # Deviation 1 (see docs/protocol.md): <= 80% of nominal + 0.005 Ah tolerance
    below = np.where(qd <= 0.8 * nominal + EOL_TOL_AH)[0]
    return int(cyc[below[0]]) if below.size else None


def features(z):
    e_cyc, qdlin = z["e_cyc"], z["qdlin"]
    cyc, qd = z["cyc"], z["qd"]
    idx = {int(c): i for i, c in enumerate(e_cyc)}
    qmap = {int(c): q for c, q in zip(cyc, qd)}
    f, avail = {}, {}
    have = all(c in idx for c in (10, 100)) and np.isfinite(qdlin[idx[10]]).all() and np.isfinite(qdlin[idx[100]]).all()
    avail["dQ_curve"] = bool(have)
    if have:
        dq = qdlin[idx[100]].astype(float) - qdlin[idx[10]].astype(float)
        with np.errstate(divide="ignore"):
            f["log_var_dQ"] = np.log10(np.var(dq))
            f["log_abs_min_dQ"] = np.log10(np.abs(np.min(dq)))
    else:
        f["log_var_dQ"] = f["log_abs_min_dQ"] = np.nan
    for c in (2, 10, 100):
        f[f"Q{c}"] = qmap.get(c, np.nan)
    early = (cyc >= 2) & (cyc <= 100)
    f["Qmax_minus_Q2"] = np.nanmax(qd[early]) - f["Q2"]
    m = (cyc >= 91) & (cyc <= 100)
    if m.sum() >= 2:
        f["slope_91_100"], f["intercept_91_100"] = np.polyfit(cyc[m], qd[m], 1)
    else:
        f["slope_91_100"] = f["intercept_91_100"] = np.nan
    e2 = (e_cyc >= 2) & (e_cyc <= 6)
    f["chg_time_2_6"] = np.nanmean(z["chg_t"][e2]) if e2.any() else np.nan
    e = (e_cyc >= 2) & (e_cyc <= 100)
    avail["temperature"] = bool(np.isfinite(z["tmean"][e]).any())
    f["T_max"] = np.nanmax(z["tmax"][e]) if avail["temperature"] else np.nan
    f["T_mean"] = np.nanmean(z["tmean"][e]) if avail["temperature"] else np.nan
    f["T_min"] = np.nanmin(z["tmin"][e]) if avail["temperature"] else np.nan
    ir = {int(c): v for c, v in zip(e_cyc, z["ir"])}
    avail["internal_resistance"] = bool(np.isfinite(ir.get(2, np.nan)) and np.isfinite(ir.get(100, np.nan)))
    f["IR2"] = ir.get(2, np.nan)
    f["IR100_minus_IR2"] = ir.get(100, np.nan) - ir.get(2, np.nan)
    avail["charge_time"] = bool(np.isfinite(f["chg_time_2_6"]))
    f = {k: (float(v) if np.isfinite(v) else np.nan) for k, v in f.items()}
    return f, avail


def main(cells_dir, labels_json, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    labels = json.load(open(labels_json))
    rows, dropped, avail_rows = [], [], []
    for p in sorted(glob.glob(os.path.join(cells_dir, "*.npz"))):
        z = np.load(p)
        meta = json.loads(str(z["meta"]))
        cid = meta["cell_id"]
        batch = cid.split("_")[1].split("c")[0]
        nominal = float(meta["nominal_capacity_in_Ah"])
        cl = cycle_life(z["cyc"], z["qd"], nominal)
        vec, ok, desc = protocol_vector(meta["charge_protocol"])
        bl_label = labels.get(cid + ".pkl")
        base = dict(cell_id=cid, batch=batch, protocol=desc, protocol_mapped=ok,
                    cr_0_20=vec[0], cr_20_40=vec[1], cr_40_60=vec[2], cr_60_80=vec[3],
                    n_cycles=len(z["cyc"]), last_cycle=int(z["cyc"][-1]),
                    cycle_life=cl, batterylife_label=bl_label)
        missing = [c for c in (2, 10, 100) if c not in set(int(x) for x in z["e_cyc"])]
        reason = None
        if cl is None:
            reason = "never reaches 80% of nominal (+0.005 Ah tolerance)"
        elif cl <= 100:
            reason = f"cycle life {cl} <= 100"
        elif missing:
            reason = f"missing cycles {missing}"
        if reason:
            dropped.append({**base, "reason": reason})
            continue
        f, avail = features(z)
        avail_rows.append({"cell_id": cid, **avail})
        rows.append({**base, **f, "y": np.log10(cl)})
    df = pd.DataFrame(rows)
    # protocol clusters on unique protocol vectors
    cr = ["cr_0_20", "cr_20_40", "cr_40_60", "cr_60_80"]
    allp = pd.concat([df[["protocol"] + cr], pd.DataFrame(dropped)[["protocol"] + cr] if dropped else None])
    uniq = allp.drop_duplicates("protocol").sort_values("protocol").reset_index(drop=True)
    km = KMeans(n_clusters=5, random_state=0, n_init=10).fit(uniq[cr].values)
    uniq["pcluster"] = km.labels_
    df = df.merge(uniq[["protocol", "pcluster"]], on="protocol", how="left")
    df.to_csv(os.path.join(out_dir, "cells.csv"), index=False)
    pd.DataFrame(dropped).to_csv(os.path.join(out_dir, "dropped_cells.csv"), index=False)
    av = pd.DataFrame(avail_rows)
    av.to_csv(os.path.join(out_dir, "feature_availability.csv"), index=False)

    # summary
    L = []
    L.append("# Data summary (MATR, BatteryLife processed)\n")
    L.append(f"* Cells downloaded: {len(df) + len(dropped)}; kept: {len(df)}; dropped: {len(dropped)}")
    L.append(f"* Unique charging protocols (all cells): {len(uniq)}; among kept cells: {df['protocol'].nunique()}")
    L.append(f"* Protocols whose stage list could not be mapped by the start_soc rule: "
             f"{int((~uniq['protocol'].isin(df.loc[df.protocol_mapped, 'protocol'])).sum())} (see cells.csv `protocol_mapped`)")
    L.append(f"* Cycle life (kept): min {df.cycle_life.min()}, median {df.cycle_life.median():.0f}, max {df.cycle_life.max()}")
    agree = (df.cycle_life == df.batterylife_label)
    L.append(f"* Agreement with BatteryLife MATR_labels.json: {int(agree.sum())}/{len(df)} identical; "
             f"max abs diff {int((df.cycle_life - df.batterylife_label).abs().max())}")
    L.append("\n## Per batch\n")
    L.append("| batch | date (from publications) | kept cells | dropped | protocols | cycle life min | median | max |")
    L.append("|---|---|---|---|---|---|---|---|")
    dd = pd.DataFrame(dropped) if dropped else pd.DataFrame(columns=["batch"])
    for b, g in df.groupby("batch"):
        L.append(f"| {b} | {DATES.get(b, '?')} | {len(g)} | {int((dd.batch == b).sum())} | {g.protocol.nunique()} | "
                 f"{g.cycle_life.min()} | {g.cycle_life.median():.0f} | {g.cycle_life.max()} |")
    L.append("\n## Protocol clusters (k-means on unique protocol vectors, k=5, seed 0)\n")
    L.append("| cluster | unique protocols | kept cells | batches | centroid C-rate (0-20,20-40,40-60,60-80% SOC) | cycle life median |")
    L.append("|---|---|---|---|---|---|")
    for c, g in df.groupby("pcluster"):
        L.append(f"| {c} | {(uniq.pcluster == c).sum()} | {len(g)} | {dict(g.batch.value_counts().sort_index())} | "
                 f"{np.round(km.cluster_centers_[c], 2).tolist()} | {g.cycle_life.median():.0f} |")
    L.append("\n## Feature availability (kept cells)\n")
    for k in av.columns[1:]:
        L.append(f"* {k}: {int(av[k].sum())}/{len(av)}")
    nanc = df[[c for c in df.columns if c in FEATURES]].isna().sum()
    L.append("\nNaN counts per feature: " + ", ".join(f"{k}={v}" for k, v in nanc.items()))
    L.append("\n## Dropped cells\n")
    for d in dropped:
        L.append(f"* {d['cell_id']}: {d['reason']} (last cycle {d['last_cycle']}, BatteryLife label {d['batterylife_label']})")
    open(os.path.join(out_dir, "data_summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


FEATURES = ["log_var_dQ", "log_abs_min_dQ", "Q2", "Q10", "Q100", "Qmax_minus_Q2", "slope_91_100",
            "intercept_91_100", "chg_time_2_6", "T_max", "T_mean", "T_min", "IR2", "IR100_minus_IR2"]

if __name__ == "__main__":
    main(*sys.argv[1:4])
