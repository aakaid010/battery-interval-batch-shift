# Confirmatory dataset inventory (metadata only)

Built **only** from BatteryLife metadata and documentation: the per-dataset READMEs
(Zenodo `READMEs.zip`), the BatteryLife repo docs (`assets/Further_details_of_data_statistics.md`,
`assets/Further_details_of_processed_charge_and_discharge_capacity_data.md`), the Zenodo
record's file sizes, and the **file names** inside each zip (read from the zip index by HTTP
range request; no cell data fetched). No cycle-life labels (`Life labels`) and no capacity
curves of any non-MATR dataset were opened. Raw listing: `data/raw_meta/zip_listings.txt`.

## Eligibility rule (fixed by the PI)
A dataset qualifies if it has **>= 3 groups with >= 8 cells each** under one natural
grouping. If both batch/lab and temperature groupings exist, batch/lab is used.

Further rules, fixed here before any download (my choices; the PI's rule did not cover them):
* **Priority** among groupings, in the order the PI listed them: (1) test batch / lab,
  (2) temperature, (3) cell type (chemistry, format/package, cell series), (4) cycling
  (charge/discharge) protocol. The highest-priority grouping that satisfies the >= 3 x >= 8
  rule is used.
* A grouping counts only if its **meaning is documented** (README, repo docs, or an
  explicit filename field such as `25C`, `LFP`, `Batch-3`). Undocumented filename indices
  (HUST `1-..10-`, NA-ion `270040-1..-8`) are listed but not used.
* A single grouping is used; crossed groupings (e.g. formation x temperature) are not.
* Groups with < 8 cells are never held out but stay in training.

## Inventory (all BatteryLife datasets except MATR)

| dataset | cells in zip (README) | chemistry / format | natural groupings found (cells per group) | zip size (GB) | qualifies |
|---|---|---|---|---|---|
| CALB | 27 (27) | Li-ion, industrial; discharge-first | temperature 0/25/35/45 °C: 8/2/14/3 | 0.013 | no (2 groups >= 8) |
| CALCE | 13 (13) | LCO/graphite prismatic, 1.1 Ah | cell type CS2/CX2: 6/7 | 0.089 | no |
| HNEI | 14 (14) | LCO+NMC/graphite 18650, 2.8 Ah | none (one condition) | 0.043 | no |
| HUST | 77 (77) | LFP/graphite 18650, 1.1 Ah, 30 °C | 77 protocols (1 cell each); undocumented filename index 1-10: 7-8 cells each | 1.393 | no (index meaning undocumented) |
| ISU_ILCC | 240 (240) | NMC/graphite Li-polymer, 0.25 Ah, 30 °C | 61 protocol groups G1..G9x of ~4 cells | 10.064 | no |
| MICH | 40 (40) | NMC111/graphite pouch, 2.36 Ah | temperature 25/45 °C: 21/19; formation BL/MC: 20/20 | 0.120 | no (2 groups) |
| MICH_EXP | 18 (12) | NMC111 pouch, 5 Ah | temperature: -5 °C..45 °C, at most 6 per group | 0.068 | no |
| NA-ion | 64 (31; README table lists 69 files) | Na-ion 18650, 1.0 Ah | temperature 25/30 °C: 61/3; current: 6C 17, 3C 9, others <= 5; undocumented prefix 270040-1..8: 8 each (one 3) | 0.289 | no |
| RWTH | 48 (48) | NMC/carbon 18650, 3 Ah; discharge-first | none (one protocol, 25 °C) | 1.059 | no |
| SDU | 86 (86) | NMC/graphite 18650, 2.4 Ah | 16 protocols, formation protocols; per-cell assignment not in metadata | 2.014 | undetermined -> no |
| **SNL** | 61 (52) | LFP / NCA / NMC 18650, 1.1/3.2/3.0 Ah | **temperature 15/25/35 °C: 9/34/18**; chemistry 18/22/21; discharge rate 8/28/17/8 | **0.115** | **yes (temperature)** |
| Stanford | 41 (41) | NMC523/graphite, 0.24 Ah | formation protocols; per-cell assignment not in metadata | 1.353 | undetermined -> no |
| Stanford_2 | 181 (181) | NMC523/graphite, 0.24 Ah | as Stanford | 6.534 | undetermined -> no |
| **Tongji** | 130 (108) | NCA / NCM / NCM+NCA 18650, 3.5/2.5 Ah | temperature 25/35/45 °C: 67/7/56 (2 groups >= 8); **cell series Tongji1/2/3: 66/55/9** (= the three chemistries in the repo docs) | **1.440** | **yes (cell type)** |
| UL_PUR | 10 (10) | NCA 18650, 3.4 Ah | none | 0.006 | no |
| XJTU | 23 (23) | NMC532 18650, 2 Ah | condition 2C/3C: 8/15 | 0.397 | no |
| **ZN-coin** | 140 (100) | Zn/MnO2 coin; nominal = cycle-10 capacity; discharge-first | batch suffix only on 12 cells (`Batch-3`); temperature (README codes) 25/30/40 °C: 130/9/1; electrolyte: 63 codes, <= 4 each; **package (README code) 1/2/3: 98/31/11** (CR2032/2025/2026 per repo docs) | **1.010** | **yes (cell type: package)** |

Group membership for the three qualifying datasets: `data/conf/groups.csv` (from filenames
for SNL and Tongji; from the README table for ZN-coin). One ZN-coin file
(`ZN-coin_2_432-1_20231227204455_01_1`) has no exact README entry and is mapped to
`ZN-coin_432-1_20231227204455_01_1`, which differs only by the `2_` token.

## Decision
Qualifying: **SNL (temperature), Tongji (cell series), ZN-coin (package)**.
Total download **0.115 + 1.440 + 1.010 = 2.565 GB <= 3 GB**, so all three are downloaded.

Borderline cases, listed for the PI and **not** used: HUST and NA-ion would qualify if
their undocumented filename indices were accepted as batches. MICH would qualify with a
crossed formation x temperature grouping (4 groups of 9-11). SDU / Stanford / Stanford_2
might have protocol or formation groups, but their per-cell assignment is not visible
without downloading the cell files.

Counts differ between READMEs and zips for SNL (52 vs 61), Tongji (108 vs 130), ZN-coin
(100 vs 140), NA-ion (31 vs 64) and MICH_EXP (12 vs 18). The zip contents are used.
