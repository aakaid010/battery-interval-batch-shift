**Inventory of the 15 BatteryLife datasets not used before, screened for the second confirmatory test.**

| Dataset | Chemistry / format | Cells | Download (GB) | Grouping variables: cells per group |
|---|---|---|---|---|
| MICH | NMC111/graphite pouch, 2.36 Ah | 40 | 0.120 | temperature: 25C 21 / 45C 19 ; formation: BL 20 / MC 20 ; temperature × formation: 25C-BL 11 / 25C-MC 10 / 45C-MC 10 / 45C-BL 9 ; protocol: 1-1C 40 |
| Farasis (v12, Hugging Face only) | NMC811/graphite (PA, PB, PC) and NMC9/Si-C (PD), pouch | 123 | 120.8 | batch token: b1 73 / b2 31 / none (PD) 11 ; cell type: PC 79 / PA 19 / PB 14 / PD 11 ; type × batch: PC-b1 57 / PC-b2 22 / PD 11 / PB-b1 10 / PA-b3 8 / PA-b1 6 / PA-b2 5 / PB-b2 4 ; protocol token: CCCV 86 / none 30 / MP 5 / Driving 2 |
| XJTU (v12) | NMC532 18650, 2 Ah | 55 | 1.452 | protocol "batch": 2 15 / 1 8 / 3 8 / 4 8 / 5 8 / 6 8 ; temperature: room temperature 55 |
| SDU | NMC/graphite 18650, 2.4 Ah | 86 | 2.014 | protocol: 16 charge/discharge protocols, sizes unknown ; formation: several protocols, sizes unknown ; temperature: 25C 86. Per-cell assignment is not in BatteryLife metadata; file names are SDU_Battery_<n> |
| Stanford | NMC523/graphite 18650, 0.24 Ah | 41 | 1.353 | formation protocols: sizes unknown ; protocol: 1 cycling protocol, 41 ; temperature: 30C 41 |
| Stanford_2 | NMC523/graphite 18650, 0.24 Ah | 181 | 6.534 | release: 2 releases, per-cell assignment unknown (38 of Stanford's 41 file names also appear in Stanford_2) ; formation protocols: sizes unknown ; temperature: 30C 181 |
| HUST | LFP/graphite 18650, 1.1 Ah | 77 | 1.393 | protocol: 77 protocols × 1 cell ; filename index (meaning undocumented): 1, 3, 4, 7, 8, 9, 10 have 8 each; 2, 5, 6 have 7 each ; temperature: 30C 77 |
| RWTH | NMC/carbon 18650, 3 Ah | 48 | 1.059 | none: 1 protocol, 25C, 48 cells |
| CALCE | LCO/graphite prismatic, 1.1 Ah | 13 | 0.089 | cell type: CX2 7 / CS2 6 |
| HNEI | LCO+NMC/graphite 18650, 2.8 Ah | 14 | 0.043 | none: 25C, 0.5-1.5C, 14 cells |
| ISU-ILCC | NMC/graphite Li-polymer, 0.25 Ah | 240 | 10.064 | protocol: 202 protocols (README) ; filename protocol group G*: 61 groups, 57 of 4 cells and 4 of 3 ; temperature: 30C 240 |
| NA-ion | Na-ion 18650, 1.0 Ah | 64 | 0.289 | temperature: 25C 61 / 30C 3 ; current: 6C 17 / 3C 9 / others ≤ 5 ; filename prefix (undocumented): 270040-1 to -6 and -8 have 8 each / 270040-7 3 / others 5 |
| CALB | Li-ion, industrial | 27 | 0.013 | temperature: 35C 14 / 0C 8 / 45C 3 / 25C 2 |
| MICH_EXP | NMC111 pouch, 5 Ah | 18 | 0.068 | temperature: 25C 6 / −5C 6 / 45C 6 ; protocol (SOC window × rate): 6 protocols × 3 |
| UL_PUR | NCA 18650, 3.4 Ah | 10 | 0.006 | test-condition token: NA 4 / EX 3 / OV 3 ; N-index: N20 4 / N10 3 / N15 3 ; temperature: 23C 10 |

Counts come from dataset metadata, README files and file names only; no cell data or cycle-life values were opened. Already used and excluded: MATR, SNL, Tongji and ZN-coin. Selection rule: at least three groups of at least 20 cells under one grouping variable, total download at most 4 GB. No dataset qualified; the maximum was two groups (MICH, Farasis). Undocumented: a file-name index whose meaning is not documented, not treated as a grouping.
