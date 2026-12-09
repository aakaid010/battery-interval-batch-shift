"""Confirmatory labels + features per dataset, exactly as docs/protocol_confirmatory.md.

Usage: python -I src/conf_features.py <dataset> <cells_dir> <groups_csv> <labels_json> <out_dir>
Writes: <out_dir>/cells.csv, dropped_cells.csv, data_summary.md
"""
import csv, glob, json, os, sys
import numpy as np
import pandas as pd

EOL_FRAC = 0.8 * 0.885 / 0.880          # 80.45% of nominal (MATR Deviation 1, relative)
FEATS_ALL = ["log_var_dQ", "log_abs_min_dQ", "Q2", "Q10", "Q100", "Qmax_minus_Q2", "slope_91_100",
             "intercept_91_100", "chg_time_2_6", "T_max", "T_mean", "T_min"]


def features(z):
    e_cyc, qdlin, cyc, qd = z["e_cyc"], z["qdlin"], z["cyc"], z["qd"]
    idx = {int(c): i for i, c in enumerate(e_cyc)}
    qmap = {int(c): q for c, q in zip(cyc, qd)}
    f = {}
    have_dq = 10 in idx and 100 in idx and np.isfinite(qdlin[idx[10]]).all() and np.isfinite(qdlin[idx[100]]).all()
    if have_dq:
        dq = qdlin[idx[100]].astype(float) - qdlin[idx[10]].astype(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            f["log_var_dQ"] = np.log10(np.var(dq))
            f["log_abs_min_dQ"] = np.log10(np.abs(np.min(dq)))
    else:
        f["log_var_dQ"] = f["log_abs_min_dQ"] = np.nan
    for c in (2, 10, 100):
        f[f"Q{c}"] = qmap.get(c, np.nan)
    early = (cyc >= 2) & (cyc <= 100)
    f["Qmax_minus_Q2"] = np.nanmax(qd[early]) - f["Q2"] if early.any() else np.nan
    m = (cyc >= 91) & (cyc <= 100) & np.isfinite(qd)
    if m.sum() >= 2:
        f["slope_91_100"], f["intercept_91_100"] = np.polyfit(cyc[m], qd[m], 1)
    else:
        f["slope_91_100"] = f["intercept_91_100"] = np.nan
    e2 = (e_cyc >= 2) & (e_cyc <= 6)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            f["chg_time_2_6"] = np.nanmean(z["chg_t"][e2]) if e2.any() else np.nan
            e = (e_cyc >= 2) & (e_cyc <= 100)
            f["T_max"] = np.nanmax(z["tmax"][e]) if np.isfinite(z["tmax"][e]).any() else np.nan
            f["T_mean"] = np.nanmean(z["tmean"][e]) if np.isfinite(z["tmean"][e]).any() else np.nan
            f["T_min"] = np.nanmin(z["tmin"][e]) if np.isfinite(z["tmin"][e]).any() else np.nan
    f = {k: (float(v) if np.isfinite(v) else np.nan) for k, v in f.items()}
    return f, bool(have_dq)


def main(dataset, cells_dir, groups_csv, labels_json, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    groups = {r["cell_id"]: r["group"] for r in csv.DictReader(open(groups_csv)) if r["dataset"] == dataset}
    labels = json.load(open(labels_json))
    fails = {}
    fp = os.path.join(cells_dir, "_load_failures.csv")
    if os.path.exists(fp):
        for line in open(fp):
            cid, msg = line.rstrip("\n").split(",", 1)
            fails[cid] = msg
    rows, dropped = [], []
    for cid, msg in fails.items():
        dropped.append(dict(cell_id=cid, group=groups.get(cid), reason=f"load failure: {msg}"))
    for p in sorted(glob.glob(os.path.join(cells_dir, "*.npz"))):
        z = np.load(p)
        meta = json.loads(str(z["meta"]))
        cid = os.path.basename(p)[:-4]
        base = dict(cell_id=cid, group=groups[cid], n_cycles=len(z["cyc"]),
                    last_cycle=int(z["cyc"][-1]) if len(z["cyc"]) else None,
                    batterylife_label=labels.get(cid + ".pkl"))
        nominal = meta.get("nominal_capacity_in_Ah")
        try:
            nominal = float(nominal)
        except (TypeError, ValueError):
            nominal = np.nan
        base["nominal_Ah"] = nominal
        if not np.isfinite(nominal) or nominal <= 0:
            dropped.append({**base, "reason": f"nominal capacity missing/invalid ({meta.get('nominal_capacity_in_Ah')})"})
            continue
        thr = EOL_FRAC * nominal
        cyc, qd = z["cyc"], z["qd"]
        below = np.where(qd <= thr)[0]
        cl = int(cyc[below[0]]) if below.size else None
        isolated = None
        if below.size:
            nxt = qd[below[0] + 1: below[0] + 6]
            isolated = bool(nxt.size and np.nanmedian(nxt) > thr)
        base.update(cycle_life=cl, eol_threshold_Ah=thr, isolated_crossing=isolated)
        ecyc = set(int(x) for x in z["e_cyc"])
        missing = [c for c in (2, 10, 100) if c not in ecyc]
        reason = None
        if cl is None:
            reason = "never reaches 80.45% of nominal"
        elif cl <= 100:
            reason = f"cycle life {cl} <= 100"
        elif missing:
            reason = f"missing cycles {missing}"
        if reason:
            dropped.append({**base, "reason": reason})
            continue
        f, have_dq = features(z)
        rows.append({**base, **f, "has_dQ": have_dq, "y": np.log10(cl)})
    df = pd.DataFrame(rows)
    dd = pd.DataFrame(dropped)
    # dataset-level feature rules
    used = list(FEATS_ALL)
    notes = []
    if len(df) and df.has_dQ.mean() < 0.9:
        used = [f for f in used if f not in ("log_var_dQ", "log_abs_min_dQ")]
        notes.append(f"dQ features dropped: Qdlin usable in {int(df.has_dQ.sum())}/{len(df)} kept cells (< 90%)")
    for f in list(used):
        if df[f].isna().all():
            used.remove(f)
            notes.append(f"{f} dropped: NaN for every kept cell")
    df.to_csv(os.path.join(out_dir, "cells.csv"), index=False)
    dd.to_csv(os.path.join(out_dir, "dropped_cells.csv"), index=False)
    json.dump({"features": used, "notes": notes}, open(os.path.join(out_dir, "features.json"), "w"), indent=1)

    L = [f"# {dataset}: data summary (confirmatory)\n",
         f"* Cells in zip: {len(df) + len(dd)}; kept: {len(df)}; dropped: {len(dd)}",
         f"* Features used ({len(used)}): {', '.join(used)}"]
    L += [f"* {n}" for n in notes]
    if len(df):
        L.append(f"* Cycle life (kept): min {df.cycle_life.min()}, median {df.cycle_life.median():.0f}, max {df.cycle_life.max()}")
        lab = df.dropna(subset=["batterylife_label"])
        L.append(f"* Agreement with BatteryLife labels: {int((lab.cycle_life == lab.batterylife_label).sum())}/{len(lab)} identical; "
                 f"median diff {np.median(lab.cycle_life - lab.batterylife_label):.0f}, "
                 f"max abs diff {np.abs(lab.cycle_life - lab.batterylife_label).max():.0f} cycles (diagnostic only)")
        L.append(f"* Isolated EOL crossings (next-5-cycle median above threshold): {int(df.isolated_crossing.sum())}/{len(df)} kept cells (diagnostic only)")
        L.append(f"* Nominal capacity (Ah): {sorted(df.nominal_Ah.round(4).unique().tolist())[:10]}"
                 f"{' ...' if df.nominal_Ah.nunique() > 10 else ''}")
    L.append("\n| group | cells | kept | dropped | cycle life min | median | max |")
    L.append("|---|---|---|---|---|---|---|")
    for g in sorted(set(groups.values())):
        k = df[df.group == g] if len(df) else df
        n_d = int((dd.group == g).sum()) if len(dd) else 0
        if len(k):
            L.append(f"| {g} | {len(k) + n_d} | {len(k)} | {n_d} | {k.cycle_life.min()} | {k.cycle_life.median():.0f} | {k.cycle_life.max()} |")
        else:
            L.append(f"| {g} | {n_d} | 0 | {n_d} | | | |")
    if len(dd):
        L.append("\nDrop reasons: " + ", ".join(f"{r}: {c}" for r, c in dd.reason.str.replace(r"\d+", "#", regex=True).value_counts().items()))
    open(os.path.join(out_dir, "data_summary.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:6])
