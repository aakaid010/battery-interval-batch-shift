# Data version check (SNL, Tongji)

No analysis and no model runs. Everything below comes from files already downloaded into
`data/` (untracked except `data/conf/groups.csv` and `data/raw_meta/zip_listings.txt`), read
with counting scripts only. The BatteryLife paper itself was not downloaded. Its counts
(SNL 50, Tongji 108) are taken from the PI's question and were not checked against the paper.

## 1. Data version used

| item | source | identifier recorded locally |
|---|---|---|
| Cell pickles (MATR, SNL, Tongji, ZN-coin) | Zenodo record **19688272** (`src/extract.py`, `src/extract_conf.py`) | record id only |
| `Life labels.zip`, `READMEs.zip` | same Zenodo record 19688272 (downloaded with curl) | zip member timestamps: folders 2026-02-24; label JSONs 2026-04-16 |
| Dataset card `README.md` | Hugging Face `Battery-Life/BatteryLife_Processed` (only this file; the data files there are gated) | revision `154a4026cd188960b9bfc029a9e28ad3f1091910` (`.cache/huggingface/download/README.md.metadata`) |
| BatteryLife code and docs | GitHub `Ruifeng-Tan/BatteryLife`, partial clone in `data/repo_src/BatteryLife` | commit `3b17bb53202e10711deae0448c91f84144bb3dd9` (2026-08-17) |

**The version number of Zenodo record 19688272 is not recorded in any downloaded file.**
What the files do show:
* The repo README (commit above) gives 19688272 as the Zenodo download for the processed data.
* The dataset card lists releases v10 (2026-02-24), v11 (2026-04-22) and v12 (2026-07-03).
* `assets/Version12_Update_Details.md` says v12 changes XJTU only (now in a separate record,
  21149533) and adds a dataset, Farasis, that is on Hugging Face only. The v11 and v12
  update notes do not mention SNL or Tongji.

## 2. SNL

Total in `SNL.zip`: **61 cells** (61 `.pkl` files, all loaded).
Counts by temperature group (from the file name, `data/conf/groups.csv`) and by
`cathode_material` (from each cell's pickle metadata):

| temperature | LFP | NCA | NMC | total |
|---|---|---|---|---|
| 15C | 1 | 4 | 4 | 9 |
| 25C | 11 | 12 | 11 | 34 |
| 35C | 6 | 6 | 6 | 18 |
| **total** | **18** | **22** | **21** | **61** |

Nominal capacity in the metadata: LFP 1.1 Ah; NCA 3.2 Ah (15C cells 2.88 Ah);
NMC 3.0 Ah (15C cells 2.7 Ah). Anode: graphite for all.

## 3. Tongji

Total in `Tongji.zip`: **130 cells**.

| series | cathode_material (metadata) | anode (metadata) | nominal (Ah) | cells | by file-name temperature (CY25 / CY35 / CY45) |
|---|---|---|---|---|---|
| Tongji1 | Li0.86Ni0.86Co0.11Al0.03 O2 (NCA) | Graphite/Si | 3.5 | 66 | 35 / 3 / 28 |
| Tongji2 | Li0.84(Ni0.83Co0.11Mn 0.07)O2 (NCM) | Graphite/Si | 3.5 | 55 | 23 / 4 / 28 |
| Tongji3 | 42 wt.% NCM + 58 wt.% NCA | Graphite | 2.5 | 9 | 9 / 0 / 0 |

## 4. Why our counts differ (61 vs 50, 130 vs 108)

Our counts are the number of cell files in each Zenodo zip. The BatteryLife metadata counts
fewer cells:

| dataset | cells in zip (ours) | dataset README says | entries in `<dataset>_labels.json` | BatteryLife paper (per PI) |
|---|---|---|---|---|
| SNL | 61 | 52 | 52 | 50 |
| Tongji | 130 | 108 | 108 | 108 |

**Tongji (130 vs 108): explained by the metadata.** The label file has 108 entries, and all
108 match a zip cell. The label keys spell cells `-#n` where the zip spells them `--n`.
The other **22 zip cells have no BatteryLife label**: Tongji1 5 (CY25-05 #8, #9;
CY35-05 #3; CY45-05 #3, #4) and Tongji2 17 (CY25-05 #1, 3, 4, 6, 7, 11, 14, 18–23;
CY45-05 #3–6). Labelled cells per series: Tongji1 61, Tongji2 38, Tongji3 9 (= 108).
So BatteryLife's 108 is the labelled subset; the zip also ships 22 unlabelled cells.
All 22 are in our `results/conf/Tongji/dropped_cells.csv` as "never reaches 80.45% of
nominal", so none of them entered our evaluation. The metadata does not say why BatteryLife left the 22 unlabelled.

**SNL (61 vs 52): explained by the metadata. (52 vs 50): not explained.** The label file has
52 entries, all of them zip cells. The other **9 zip cells have no label, and all 9 are LFP**:
15C 0.5-2C_b; 25C 0.5-0.5C_a, 0.5-1C_a/b/c/d, 0.5-2C_a/b; 35C 0.5-1C_a. Labelled cells by
temperature × cathode: 15C NCA 4, NMC 4; 25C LFP 4, NCA 12, NMC 11; 35C LFP 5, NCA 6, NMC 6.
Eight of the 9 unlabelled cells are in our `results/conf/SNL/dropped_cells.csv` ("never
reaches 80.45% of nominal"). The ninth, 25C 0.5-1C_b, stayed in our evaluation (our label
2622 cycles). One labelled cell, 35C 0.5-1C_c (BatteryLife label 3308), was dropped by our
rule for the same reason.
None of the downloaded files accounts for the difference between the README/label count
(52) and the paper's 50.

### Side observation (diagnostic only, no result affected)
Because of the `--n` vs `-#n` spelling, our `src/conf_features.py` matched no Tongji label:
the `batterylife_label` column in `results/conf/Tongji/cells.csv` is empty, and the
agreement line in `results/conf/Tongji/data_summary.md` reads "0/0". That label column feeds
only that diagnostic line, not the cycle-life labels used in evaluation. Nothing was changed.
