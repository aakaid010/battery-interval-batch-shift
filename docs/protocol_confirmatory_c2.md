# Second confirmatory test (C2): dataset inventory and selection (Step 1)

Status (2026-12-11): **C2 NOT RUN. Step 1 found no dataset that qualifies under the investigator's selection rule.**
Steps 2-3 (full protocol, download, run) were not carried out; see "Investigator decision" below.
No cell data, cycle-life values or capacity curves of any candidate dataset were opened. C1 is unchanged.

## Sources (metadata and documentation only)
* Zenodo `BatteryLife_Processed`: C1 used record 19688272 (v11, 2026-04-22). The latest version is
  **record 21149533 (v12, 2026-07-03)**. Compared by file size and md5: v12 differs only in
  `READMEs.zip`, `Life labels.zip` and `XJTU.zip` (0.397 -> 1.452 GB). All other zips are identical.
* v12 `READMEs.zip` (md5 d6768d8a185cdf60c11bff4a4be0f9e3). Only `XJTU_README.md` changed relative to the
  READMEs used for C1.
* BatteryLife repo notes `assets/Version11_Update_Details.md` and `assets/Version12_Update_Details.md`.
  v12 completes XJTU and adds a new dataset, **Farasis**, released only on Hugging Face
  (`Battery-Life/BatteryLife_Farasis`). Its dataset card and file tree (names and sizes) were read.
* Zip member file names (index only), from C1's listing `data/raw_meta/zip_listings.txt`. These are valid
  for v12 because the zips are byte-identical, except XJTU, whose v12 README gives the group sizes.
* `Life labels.zip` was **not** opened (it contains cycle-life values).

Local copies: `data/raw_meta_c2/` (not version-controlled, like `data/raw_meta/`).

## Selection rule (fixed by the investigator; applied as written)
A dataset qualifies if it has **at least 3 groups with at least 20 cells each under one grouping
variable**. Preference: batch/release, then temperature, then cell type, then protocol; prefer a single
chemistry; at most 2 datasets; total download at most 4 GB. Excluded as already used: MATR, SNL,
Tongji, ZN-coin.

## Inventory: every BatteryLife dataset not yet used

| dataset | cells | chemistry / format | natural grouping variables (cells per group) | download (GB) | 3 groups of >= 20 under one variable? |
|---|---|---|---|---|---|
| CALB | 27 | Li-ion, industrial | temperature 0/25/35/45 °C: 8/2/14/3 | 0.013 | no |
| CALCE | 13 | LCO/graphite prismatic | cell type CS2/CX2: 6/7 | 0.089 | no |
| HNEI | 14 | LCO+NMC/graphite 18650 | none (one condition) | 0.043 | no |
| HUST | 77 | LFP/graphite 18650, 30 °C | protocol: 77 protocols, 1 cell each; filename index 1-10 (meaning undocumented): 7-8 each | 1.393 | no |
| ISU_ILCC | 240 | NMC/graphite Li-polymer, 30 °C | protocol: 202 protocols (README); filename protocol groups of about 4 | 10.064 | no (and > 4 GB) |
| MICH | 40 | NMC111/graphite pouch | temperature 25/45 °C: 21/19; formation BL/MC: 20/20 | 0.120 | no (2 groups) |
| MICH_EXP | 18 | NMC111 pouch | temperature -5 to 45 °C: at most 6 per group | 0.068 | no |
| NA-ion | 64 | Na-ion 18650 | temperature 25/30 °C: 61/3; current 6C 17, 3C 9, others <= 5; filename prefix (undocumented): 8 each | 0.289 | no |
| RWTH | 48 | NMC/carbon 18650 | none (one protocol, 25 °C) | 1.059 | no |
| SDU | 86 | NMC/graphite 18650, 25 °C | protocol: 16 charge/discharge protocols plus formation protocols (README); **per-cell assignment is not in BatteryLife metadata or file names** (`SDU_Battery_<n>`) | 2.014 | **cannot be determined from BatteryLife metadata** (86 cells / 16 protocols = 5.4 on average) |
| Stanford | 41 | NMC523/graphite 18650, 30 °C | formation protocols; per-cell assignment not in metadata | 1.353 | no (41 cells cannot form 3 x 20) |
| Stanford_2 | 181 | NMC523/graphite 18650, 30 °C | release: 2 releases (Zenodo news, v6); formation protocols; per-cell assignment of neither is in metadata or file names | 6.534 | no (at most 2 release groups; > 4 GB) |
| UL_PUR | 10 | NCA 18650 | none | 0.006 | no |
| XJTU (v12) | 55 | NMC532 18650, room temperature | protocol "batch" 1-6: 8/15/8/8/8/8 (README v12) | 1.452 | no |
| Farasis (v12, Hugging Face only) | 123 | pouch; NMC811/graphite (PA, PB, PC), NMC9/Si-C (PD) | batch token b1/b2/none: 73/31/11 (none = PD); cell type PA/PB/PC/PD: 19/14/79/11; type x batch: PC-b1 57, PC-b2 22, others <= 11; protocol token CCCV/MP/Driving/none: 86/5/2/30 | 120.8 | no (and > 4 GB) |

## Choice
**None.** No unused BatteryLife dataset has three groups of at least 20 cells under one grouping variable
that can be identified from metadata. Notes:
* MICH has 2 groups of at least 20 cells (formation 20/20, temperature 21/19), and Farasis has 2 (batch
  b1 73 and b2 31, or PC-b1 57 and PC-b2 22). Both fall one group short.
* SDU is the only dataset where the rule cannot be evaluated from BatteryLife metadata: its 16 protocols'
  cell counts may appear in the original source (Zenodo 14859405), which is outside BatteryLife's
  documentation and was not consulted.
* Under the overall rule as written ("C2 passes if every informative dataset passes and at least one
  dataset is informative"), selecting no dataset means C2 cannot pass. The rules do not say whether C2
  should then be recorded as "not run" or "not informative". This is left to the investigator.

## Investigator decision (2026-12-11)
Asked how to proceed when no dataset qualifies, the investigator chose: **record C2 as not run.** No data
were downloaded, no protocol beyond this inventory was written, and no evaluation was performed. The
selection rule was not changed. C1 and all earlier results stand as reported.
