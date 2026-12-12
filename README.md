# Conformal intervals for battery cycle-life prediction under batch shift

Code, pre-registered protocols and results for the paper

> **Conformal intervals for battery cycle-life prediction fail under batch shift: a pre-registered study of few-shot recalibration**
> Kazi Ahsan Ahmed Akaid (CUET). Manuscript in preparation; compiled draft in [`paper/main.pdf`](paper/main.pdf).

## What the study is

Conformal prediction intervals are used to say how far an early-life cycle-life prediction can be trusted. Their coverage guarantee assumes that new cells resemble the calibration cells, but the intervals are usually validated on random cell splits. This study tests that assumption under **batch shift**.

**Development: MATR** (169 LFP/graphite cells, four collection batches).
- Split-conformal 90% intervals reach their nominal coverage on random splits (0.896–0.903).
- They fail on every held-out batch: in-range coverage is 0.146–0.620.
- The cause is a batch-specific offset of the predictions, not intervals that are too narrow.
- Recalibrating with five labelled cells from the new batch raises mean coverage to 0.887. Refitting the model on the same cells reaches only 0.821, and weighted conformal prediction gives infinite intervals for most cells.

**Confirmation: SNL, Tongji and ZN-coin.** The pre-registered test on these three datasets did not succeed. Its criteria were met in one of the three.

**Further datasets:** none of 15 further public datasets has enough cells per group for a second test.

All data come from the processed release of [BatteryLife](https://github.com/Ruifeng-Tan/BatteryLife) (Tan et al., 2025).

## Pre-registration logic

Every round followed the same order:
1. Write its protocol or amendment, with the gate (pass/fail criterion), in `docs/`.
2. Commit it.
3. Only then write or run the evaluation.

Any change after evaluation is a separately committed, labelled addendum. MATR was declared development data after R3. The confirmation datasets were chosen from metadata alone, and their protocol was frozen before any of their cell data were downloaded. The git history is the record: `git log --reverse` shows the order.

| Round | What it tested | Protocol / amendment | Protocol commit | First result commit | Verdict |
|---|---|---|---|---|---|
| Pilot | Per-batch coverage of split-conformal intervals on MATR | `docs/protocol.md` | `c241c3f` (SOC note `0b622e7`; Deviation 1, EOL tolerance, `b63cbde` + `ef516a4`, all before evaluation) | `56fad59` | PASS (failure exists) |
| R1 | Robustness: IR features dropped; in-range evaluation | `docs/amendment_r1.md` | `95b7a4f` | `ff87408` | PASS |
| R2 | Few-shot bias correction / recalibration; GPR | `docs/amendment_r2.md` | `df107e0` | `4d00475` | PASS at k = 3 (by 0.004; judged not trusted) |
| R3 | Honest recalibration (iii); batch-effect conformal (iv) | `docs/amendment_r3.md` | `a0fac1d` | `ec5f319` | PASS **voided** by addendum `2963e25` (gate had no upper bound) |
| C1 | Confirmatory test on SNL, Tongji, ZN-coin | `docs/protocol_confirmatory.md` (inventory `docs/inventory_confirmatory.md`, `c257025`) | `400677d` | `73cdf55` | FAIL (criteria met on Tongji only) |
| R4 | Baselines on the R3 draws: weighted conformal (v), refit (vi), (vi-w); miss-direction diagnostic | `docs/amendment_r4.md` | `db1bd8a` | `5024e16` | Holds under the pre-registered rule (see `results/r4/r4_report.md`) |
| C2 | Second confirmatory test | `docs/protocol_confirmatory_c2.md` | `c9eabbc` | — (not run) | Not run: no dataset met the selection rule (`be0de54`) |
| R5 | Post-hoc analyses: offset-explained coverage, power of a coverage test, Farasis feasibility | `docs/amendment_r5.md` | `025d3bc` | `c263c8e` | No gate (post hoc) |

Each `results/` report names the protocol commit it was run under. `docs/results_summary.md` summarises all rounds.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Protocol, amendments, addenda, dataset inventories, data version check, results summary |
| `src/` | Extraction, features, evaluation and report code for every round |
| `results/` | Per-round outputs: run-level CSVs, summaries, reports, logs |
| `figures/` | Round figures (pilot, R1–R3, confirmatory) |
| `paper/` | Drafts (`draft/*.md`), exhibit and LaTeX build scripts, Overleaf project (`overleaf/`, `overleaf.zip`), compiled `main.pdf` |
| `data/` | **Not committed** except three metadata files: `data/conf/groups.csv` (cell-to-group assignment, an input to C1), `data/raw_meta/zip_listings.txt` (zip contents) and `data/conf/extract.log` (download log, read by R5) |

## Data

The raw and processed battery data are **not** in this repository. Download them from BatteryLife.

- **Source:** BatteryLife processed data, **Zenodo record [19688272](https://zenodo.org/records/19688272)**. Files used:
  - `MATR.zip` (169 cells);
  - `SNL.zip` (61), `Tongji.zip` (130) and `ZN-coin.zip` (140);
  - `Life labels.zip` (the `<dataset>_labels.json` files).
- **Version:** the Zenodo version number was not recorded in any downloaded file; see `docs/data_version_check.md`. The data were downloaded on 2026-12-09/10. At that time the BatteryLife dataset card listed releases v10 (2026-02-24), v11 (2026-04-22) and v12 (2026-07-03). The v11 and v12 notes do not mention MATR, SNL, Tongji or ZN-coin. The label JSONs carry zip timestamps of 2026-04-16. The BatteryLife code was at commit `3b17bb5`.
- **Licence:** BatteryLife releases the processed data under the MIT licence.

The extractors stream one cell at a time from the Zenodo zip with HTTP range requests (`src/remotezip.py`), so a full zip is never stored. Pickles are loaded with a restricted unpickler (`src/safeload.py`), and only a compact per-cell summary (`.npz`) is written. Download `Life labels.zip` from the same record by hand and unzip it to `data/raw_meta/ex/Life labels/`.

## Rerunning the rounds

**Requirements:**
- Python 3.13 with numpy 2.4, pandas 3.0, scikit-learn 1.6, lightgbm 4.7, scipy 1.17 and matplotlib 3.11 (the versions used);
- for the paper: a TeX distribution with `latexmk`.

**Platform:** the extractors' memory logging uses the Windows API (`ctypes.wintypes`), so as written they run on Windows.

**Where to run:** run every command from the repository root. The scripts check that they reproduce earlier rounds where stated, and stop otherwise.

```sh
# Data: MATR cells -> data/cells/*.npz  (about 4.2 GB streamed)
python -I src/extract.py data/cells

# Pilot (protocol c241c3f)
python -I src/features.py data/cells "data/raw_meta/ex/Life labels/MATR_labels.json" results
python -I src/evaluate.py results
python -I src/report.py results figures

# R1 (95b7a4f): IR features dropped; in-range analysis
python -I src/evaluate.py results/r1 --cells results/cells.csv --drop-ir
python src/r1_analysis.py results/cells.csv results/r1 results figures/r1

# R2 (df107e0)
python -I src/r2.py results/cells.csv results/r1 results/r2
python src/r2_report.py results/r2 figures/r2 results/r1

# R3 (a0fac1d)
python -I src/r3.py results/cells.csv results/r2 results/r3
python src/r3_report.py results/r3 figures/r3

# C1 confirmatory test (400677d): for DS in SNL Tongji ZN-coin
python -I src/extract_conf.py DS DS.zip data/conf/groups.csv data/conf/cells/DS
python -I src/conf_features.py DS data/conf/cells/DS data/conf/groups.csv "data/raw_meta/ex/Life labels/DS_labels.json" results/conf/DS
python -I src/conf_eval.py results/conf/DS
python src/conf_report.py results/conf figures/conf SNL Tongji ZN-coin

# R4 (db1bd8a)
python -I src/r4.py .
python -I src/r4_report.py .
python -I src/r4_v_separability.py .

# R5 (025d3bc): post hoc; needs data/cells and data/raw_meta_c2/farasis_tree.json
python src/r5.py .
```

**Notes on the commands:**
- **Labels file name:** `Life labels.zip` unpacks into a folder whose name contains a space, hence the quotes.
- **R5 Part C** reads the saved Farasis file tree from Hugging Face (`Battery-Life/BatteryLife_Processed`), which is not committed. See `docs/amendment_r5.md` for how it was obtained. Parts A and B do not need it.
- **Fixed seeds:** results are deterministic given the seeds stated in each protocol.

**Paper:**

```sh
python paper/make_exhibits.py
python paper/build_tex.py            # set PYTHONIOENCODING=utf-8 on Windows consoles
cd paper/overleaf && latexmk -pdf main.tex
```

## Licence and citation

- **Code and text:** MIT licence (see `LICENSE`).
- **Citation:** see `CITATION.cff`.
- **Data:** the BatteryLife data are covered by their own licence and citation requirements (Tan et al., 2025, KDD; doi:10.1145/3711896.3737372).
