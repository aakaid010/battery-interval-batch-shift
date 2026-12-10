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

## Investigator decision (2026-12-11, second): selection rule not relaxed
Recorded after the "not run" decision above and before any download. **The C2 selection rule is NOT
relaxed.** Reason (investigator): no BatteryLife dataset has 3 natural groups of 20 or more cells within the
size cap. The best, MICH (2 groups of 20), would leave about 15 training and 15 evaluation cells per fold,
which is too few for a meaningful coverage test. Relaxing the rule after seeing the inventory would weaken
the test. **C2 stays not run.** Nothing was downloaded and no result was changed.

## Final Step 1 inventory (2026-12-11)
This is the final Step 1 inventory. It supersedes the table under "Inventory" above as the reference
inventory, but that table is left unchanged. Sources are the same as above: metadata, READMEs and the zip
member file-name index (`data/raw_meta/zip_listings.txt`, plus the Farasis Hugging Face file tree). No file
was downloaded or opened to build it. Excluded as already used: MATR, SNL, Tongji, ZN-coin.

| dataset | chemistry / format | cells | download (GB) | every grouping variable: group sizes | best under rule (3 groups ≥ 20, ≤ 4 GB) |
|---|---|---|---|---|---|
| MICH | NMC111/graphite pouch, 2.36 Ah | 40 | 0.120 | temperature: 25C 21 / 45C 19 · formation: BL 20 / MC 20 · temperature × formation: 25C-BL 11 / 25C-MC 10 / 45C-MC 10 / 45C-BL 9 · protocol: 1-1C 40 | 2 groups ≥ 20 (formation) → no |
| Farasis (v12, Hugging Face only) | NMC811/graphite (PA, PB, PC) and NMC9/Si-C (PD), pouch | 123 | 120.8 | batch token: b1 73 / b2 31 / none (PD) 11 · cell type: PC 79 / PA 19 / PB 14 / PD 11 · type × batch: PC-b1 57 / PC-b2 22 / PD 11 / PB-b1 10 / PA-b3 8 / PA-b1 6 / PA-b2 5 / PB-b2 4 · protocol token: CCCV 86 / none 30 / MP 5 / Driving 2 | 2 groups ≥ 20; over 4 GB → no |
| XJTU (v12) | NMC532 18650, 2 Ah | 55 | 1.452 | protocol "batch": 2 15 / 1 8 / 3 8 / 4 8 / 5 8 / 6 8 · temperature: room temperature 55 | 0 groups ≥ 20 → no |
| SDU | NMC/graphite 18650, 2.4 Ah | 86 | 2.014 | protocol: 16 charge/discharge protocols, sizes unknown · formation: several protocols, sizes unknown · temperature: 25C 86. Per-cell assignment is not in BatteryLife metadata; file names are `SDU_Battery_<n>` | cannot be determined from BatteryLife metadata |
| Stanford | NMC523/graphite 18650, 0.24 Ah | 41 | 1.353 | formation protocols: sizes unknown · protocol: 1 cycling protocol, 41 · temperature: 30C 41 | 41 cells cannot form 3 × 20 → no |
| Stanford_2 | NMC523/graphite 18650, 0.24 Ah | 181 | 6.534 | release: 2 releases, per-cell assignment unknown (38 of Stanford's 41 file names also appear in Stanford_2) · formation protocols: sizes unknown · temperature: 30C 181 | at most 2 release groups; over 4 GB → no |
| HUST | LFP/graphite 18650, 1.1 Ah | 77 | 1.393 | protocol: 77 protocols × 1 cell · filename index (meaning undocumented): 1, 3, 4, 7, 8, 9, 10 have 8 each; 2, 5, 6 have 7 each · temperature: 30C 77 | 0 groups ≥ 20 → no |
| RWTH | NMC/carbon 18650, 3 Ah | 48 | 1.059 | none: 1 protocol, 25C, 48 cells | 1 group → no |
| CALCE | LCO/graphite prismatic, 1.1 Ah | 13 | 0.089 | cell type: CX2 7 / CS2 6 | no |
| HNEI | LCO+NMC/graphite 18650, 2.8 Ah | 14 | 0.043 | none: 25C, 0.5-1.5C, 14 cells | no |
| ISU-ILCC | NMC/graphite Li-polymer, 0.25 Ah | 240 | 10.064 | protocol: 202 protocols (README) · filename protocol group G*: 61 groups, 57 of 4 cells and 4 of 3 · temperature: 30C 240 | 0 groups ≥ 20; over 4 GB → no |
| NA-ion | Na-ion 18650, 1.0 Ah | 64 | 0.289 | temperature: 25C 61 / 30C 3 · current: 6C 17 / 3C 9 / others ≤ 5 · filename prefix (undocumented): 270040-1 to -6 and -8 have 8 each / 270040-7 3 / others 5 | 1 group ≥ 20 → no |
| CALB | Li-ion, industrial | 27 | 0.013 | temperature: 35C 14 / 0C 8 / 45C 3 / 25C 2 | no |
| MICH_EXP | NMC111 pouch, 5 Ah | 18 | 0.068 | temperature: 25C 6 / −5C 6 / 45C 6 · protocol (SOC window × rate): 6 protocols × 3 | no |
| UL_PUR | NCA 18650, 3.4 Ah | 10 | 0.006 | test-condition token: NA 4 / EX 3 / OV 3 · N-index: N20 4 / N10 3 / N15 3 · temperature: 23C 10 | no |

"Undocumented" means the file names carry an index whose meaning is not documented. As in C1, such indices
are not treated as usable groupings.

### Counts added beyond the earlier inventory table
These counts come from the same local file-name index and metadata. No new source was used.
* **MICH**: the temperature × formation cross-tab (11/10/10/9) and the protocol (1-1C, all 40).
* **MICH_EXP**: exact temperature groups (25C 6 / −5C 6 / 45C 6), replacing "at most 6 per group". Also
  the protocol grouping: 6 SOC-window × rate protocols of 3 cells each.
* **HUST**: exact filename-index sizes (seven indices of 8, three of 7), replacing "7-8 each".
* **ISU-ILCC**: exact filename-group sizes (61 groups: 57 of 4 and 4 of 3), replacing "about 4".
* **NA-ion**: exact filename-prefix sizes (seven of 8, one of 3, 5 others), replacing "8 each".
* **Farasis**: the full type × batch breakdown (PD 11, PB-b1 10, PA-b3 8, PA-b1 6, PA-b2 5, PB-b2 4),
  replacing "others ≤ 11".
* **UL_PUR**: the test-condition token (NA/EX/OV 4/3/3) and the N-index (N20/N10/N15 4/3/3), replacing
  "none".
* **Single-condition and temperature entries**, previously given only in the chemistry column or not at
  all: XJTU (room temperature, 55), SDU (25C 86), Stanford (1 cycling protocol, 30C 41), Stanford_2
  (30C 181), HUST (30C 77), ISU-ILCC (30C 240) and UL_PUR (23C 10).
* **Stanford_2**: the overlap with Stanford (38 of 41 Stanford file names also appear in Stanford_2).
* **Nominal capacities** in the chemistry column, from the READMEs.

None of these changes the qualification outcome: no dataset qualifies.
