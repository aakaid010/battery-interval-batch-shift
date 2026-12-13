# TODO for the Overleaf manuscript

Rebuilt on 2026-12-13 from the updated `paper/draft/*.md` by `paper/build_tex.py`, with exhibits from `paper/make_exhibits.py`.

The draft text is converted mechanically. No scientific text was written, rewritten, shortened or added, except the per-dataset feature list that replaces a marker at the investigator's request (section 1). Markup was changed only where the build request asked for it (section 5). Everything below is left for the author.

Abstract: 242 words (draft text, counted by whitespace). PDF: 44 pages.

## 1. Open markers in the text (shown in red in the PDF)

None. All [cite ...], [verify ...], [list ...] and [add ...] markers are resolved.

### Resolved in this build (2026-12-13, repository and DOI)

- **§3.3, [add GitHub and Zenodo DOI]:** replaced in the build by "(https://github.com/aakaid010/battery-interval-batch-shift; doi:10.5281/zenodo.25140204)", with live links.
  - **Draft not updated:** 02\_data\_methods.md still contains the marker; the text lives only in build\_tex.py (`MARKER_RESOLVED`). Edit the draft if it should match.
- **Data and code availability:** the [GitHub repository URL] and [Zenodo DOI] placeholders are replaced by the URL and the DOI link.
- **`xurl` package added** so the URL can break at the margin. It was 73 pt too wide before.

### Resolved in the build of 2026-12-13 (release preparation)

- **Four citation markers removed, citations kept** (as instructed). `build_tex.py` now replaces each marker with its citation only:
  - [cite Severson 2019; Attia 2020] (§1) becomes `\citep{severson2019,attia2020}`;
  - [cite Vovk; Angelopoulos and Bates] (§1) becomes `\citep{vovk2005,angelopoulos2023}`;
  - [cite Tibshirani et al. 2019; Barber et al. 2023] (§2) becomes `\citep{tibshirani2019,barber2023}`;
  - [cite Vovk] (§2) becomes `\citep{vovk2005}`.
- **§3.1, [verify batch dates and sources ...]:** removed by the draft edit in 02\_data\_methods.md. The new text says b1–b3 hold the 124 cells of Severson et al. (2019), with start dates 2017-05-12, 2017-06-30 and 2018-04-12, and that b4 matches the 45-cell validation batch of Attia et al. (2020), started 2019-01-24. The counts match the data (41 + 43 + 40 = 124; b4 = 45), and the dates match docs/protocol.md. Those dates come from the original publications, not from the BatteryLife files, so check them against the papers.

### Resolved in the build of 2026-12-11

- **§2, [cite Hu et al. 2020, Joule, "Battery lifetime prognostics"; Sulzer et al. 2021, Joule].** Both papers were found on Crossref and added to refs.bib (`hu2020`, `sulzer2021`; see section 6). The marker is replaced by `\citep{hu2020,sulzer2021}`.
- **§3.2, [list per dataset from docs/inventory_confirmatory.md].** Replaced by "(SNL: the capacity-fade, charging and temperature features of Table 2, 10 in all; Tongji and ZN-coin: the capacity-fade and charging features, 7 in all)".
  - **Source:** docs/inventory\_confirmatory.md, the file the marker names, has **no** feature lists. They are recorded in results/conf/{SNL,Tongji,ZN-coin}/features.json and repeated in results/conf/confirmatory\_report.md. The sentence was built from those files. SNL keeps Q2, Q10, Q100, Qmax\_minus\_Q2, slope\_91\_100, intercept\_91\_100, chg\_time\_2\_6, T\_max, T\_mean and T\_min. Tongji and ZN-coin keep the same set without the three temperature features.
  - **Draft not updated:** the text lives only in build\_tex.py (`MARKER_RESOLVED`). Copy it into 02\_data\_methods.md if you want the draft to match.
- **"Table F"** (§3.2) now renders as a reference to the feature table (Table 2). **"Supplementary Table S1"** (§6.4) renders as a reference to Table S1.

## 2. Placeholders (red in the PDF)

- **Statements:**
  - CRediT authorship contribution statement;
  - Declaration of competing interest;
  - Declaration of generative AI and AI-assisted technologies in the writing process;
  - Funding;
  - Acknowledgements.
- **Second author:** a commented-out block in the front matter.
- **Now filled:**
  - Data and code availability: GitHub URL and Zenodo DOI (2026-12-13).
  - The journal is set to `\journal{Journal of Energy Storage}`. This MiKTeX version of elsarticle prints no "Preprint submitted to" footer, so the name does not show in the PDF; it is used when the class prints the footer.
  - The highlights are the five bullets you supplied, verbatim. Character counts, including spaces: 74, 70, 75, 80 and 78, so all are at most 85. build\_tex.py asserts this.

## 3. Draft checklist kept out of the paper

`02_data_methods.md` ends with "Items to verify before submission". This is a drafting checklist, so it is not in main.tex. It is reproduced verbatim:

- [ ] Batch dates and original sources of MATR b1–b4 (Severson et al., 2019; Attia et al., 2020). Liu (2026) labels the Severson batches 2017-05, 2017-06 and 2018-04; Wu et al. (2026) confirm the 2018 batch has 40 cells, matching our b3.
- [ ] Dataset sources and cell counts: resolved in docs/data\_version\_check.md and stated in 3.1. Still open: the SNL label file lists 52 cells while the BatteryLife paper says 50; mention it in a footnote if no explanation is found.
- [ ] Per-dataset feature lists for the confirmation sets (docs/inventory\_confirmatory.md).
- [ ] The confirmatory end-of-life tolerance of 80.45% of nominal: confirm the wording against docs/protocol\_confirmatory.md.
- [ ] Whether the S3 analysis used the same calibration fraction and seeds as S1 and S2.
- [ ] Code and data availability statement with the GitHub link and Zenodo DOI.

The draft header lines (document titles, the date/author line and the one-line notes on what each file contains) are also left out of main.tex.

## 4. Things that may be wrong or need a decision (NOT changed)

1. **The draft's table numbers differ from the printed ones.** Tables are numbered in order of first citation. Every `Table N` in the drafts is converted to a reference to the intended table, so the printed numbers are correct:

   | Draft | Printed | Table |
   |---|---|---|
   | Table 1 | 1 | Datasets |
   | Table F | 2 | Features |
   | Table 2 | 3 | Gates |
   | Table 4 | 4 | GPR vs split conformal |
   | Table 3 | 5 | Method comparison |

   **Figures follow the same rule.** The offset-coverage figure (the draft's "Fig. 7") is first cited in §5.2, before the draft's Figs. 4–6, so it prints as **Figure 4**:

   | Draft | Printed | Figure |
   |---|---|---|
   | Fig. 1–3 | 1–3 | unchanged |
   | Fig. 7 | 4 | Coverage of (a) predicted from the offset (R5) |
   | Fig. 4 | 5 | Coverage against k |
   | Fig. 5 | 6 | Coverage against width |
   | Fig. 6 | 7 | Confirmatory test |
   | Fig. 8 | 8 | Power of a coverage test (R5) |

   Every in-text reference uses `\ref`, so text and figures agree. To print the offset figure as Fig. 7, cite it first after the draft's Fig. 6 in the draft, or accept the renumbering.

   If the drafts are edited by hand, use the printed numbers.
2. **Typesetting of feature names.** Feature identifiers (log\_var\_dQ, Q2, Qmax\_minus\_Q2, T\_max, …) and Qdlin are kept as plain text, because they are code names. Set them in `\texttt` if preferred.
3. **§6.4 and Table S1, Farasis download size.** The text says 121 GB and Table S1 says 120.8 GB. They agree after rounding.
4. **Table 3 (gates) has no R4 rows.** Its caption says it covers the pilot, R1–R3 and the confirmatory test. R4 appears in Fig. 1 (HOLDS†) and in Table 5. Add R4 rows if the gates table should list every round.
5. **Fig. 1 now has eight rows**: pilot, R1–R3, confirmatory, R4, C2 ("declared, not run") and R5 ("post-hoc analyses, no gate"). §3.3 says "The study ran as six rounds: a pilot, four amendments on MATR (R1–R4) and a confirmatory test", and then describes R5 and C2 separately. That is consistent, but readers may count eight boxes.
6. **§6.1, "0.977–0.996 over k = 1–8".** This is correct: mean (iv) coverage on MATR is 0.996, 0.985, 0.987, 0.982 and 0.977 at k = 1, 2, 3, 5 and 8 (results/r3/r3\_summary.csv). No exhibit shows k = 8, so a reader cannot check the 0.977 against a figure or table.

### Resolved by the draft edits since the last build (checked against results)

- **§3.1, SNL exclusions:** now "excluded for the same reason … 13 of 61 SNL cells".
- **§3.2, end-of-life definition:** now refers to the tolerance under Deviation.
- **§6.3, (iv):** now "0.999–1.000 at k = 5", which matches Table 5.
- **§6.3 cites the gates table:** "the confirmatory rows of Table 2", which renders as Table 3.
- **The feature table is cited** ("Table F").
- **§4.4:** now has a sentence for per-cell infinite intervals.
- **§6.3, miss direction:**
  - package2 (a) coverage at k = 5 is 0.796, so "fell just below 0.80" is correct.
  - SNL offsets +0.069 (25 °C) and −0.113 (35 °C) match results/r4/diag\_confirmatory.csv.
- **§6.4, C2 gate:** now "planned with larger groups and an always-finite baseline", with no gate details that are absent from committed files.
- **§6.4, SDU:** now "not given in the BatteryLife metadata", which matches the record.

## 5. Changes made in this build (2026-12-13)

- **Citation markers:** see section 1. No text other than the four markers changed.
- **Draft edit:** 02\_data\_methods.md §3.1 (MATR batch sources and dates) was converted verbatim.
- **Exhibits:** regenerated by make\_exhibits.py, with no change apart from PDF timestamps (not committed).
- **Previous build (2026-12-11):**
  - R5 offset-coverage figure (printed Figure 4) and power figure (printed Figure 8);
  - R5 row in Fig. 1.

## 6. References (refs.bib)

All 18 entries were filled from looked-up records. **No entry is UNVERIFIED.**

| Key | Source of the fields |
|-----|----------------------|
| severson2019 | Crossref, doi:10.1038/s41560-019-0356-8 |
| attia2020 | Crossref, doi:10.1038/s41586-020-1994-5 |
| preger2020 | Crossref, doi:10.1149/1945-7111/abae37 |
| zhu2022 | Crossref, doi:10.1038/s41467-022-29837-w |
| tan2025 | Crossref, doi:10.1145/3711896.3737372 (KDD 2025); arXiv:2502.18807 |
| **zhang2025batlinet** (new key; was zhang2023batlinet) | Crossref, doi:10.1038/s42256-024-00972-x: Nature Machine Intelligence 7, 270–277 (2025). This is the published version of arXiv:2310.05052, with the same authors. The title changed to "Battery lifetime prediction across diverse ageing conditions with inter-cell deep learning". The text now renders as "(Zhang et al., 2025, BatLiNet)". |
| **zhang2024batteryml** (new) | arXiv API, 2310.14714; journal\_ref ICLR 2024. No DOI found in Crossref. Cited after "BatteryML" in §2. BibTeX warns "empty pages", which is harmless for conference papers without page numbers. |
| yu2024 | Crossref, doi:10.1109/isgteurope62998.2024.10863102 |
| javanmardi2022 | arXiv API, 2212.14612 |
| wu2026 | Crossref, doi:10.3390/a19070535 |
| pregowska2026 | Crossref, doi:10.1016/j.enconman.2026.122086 |
| liu2026 | arXiv API, 2610.41696 |
| vovk2005 | Crossref, doi:10.1007/b106715; authors from Open Library (ISBN 0387001522) |
| angelopoulos2023 | Crossref, doi:10.1561/2200000101 |
| tibshirani2019 | arXiv API, 1904.06019. **Kept as arXiv.** The paper appeared in NeurIPS 2019 (Advances in Neural Information Processing Systems 32), but Crossref has no DOI for it, so under the "only if a DOI exists" rule the arXiv record stays. Switch to the NeurIPS proceedings entry by hand if preferred. |
| barber2023 | Crossref, doi:10.1214/23-AOS2276 |
| **hu2020** (new) | Crossref, doi:10.1016/j.joule.2019.11.018: Hu, Xu, Lin, Pecht, "Battery Lifetime Prognostics", Joule 4(2), 310–346 (2020). |
| **sulzer2021** (new) | Crossref, doi:10.1016/j.joule.2021.06.005: Sulzer et al. (11 authors), "The challenge and opportunity of battery lifetime prediction from field data", Joule 5(8), 1934–1955 (2021). |

## 7. Build notes

- **Compiling:**
  - `latexmk -pdf` (pdflatex + BibTeX, elsarticle-harv). On Overleaf, use pdfLaTeX.
  - Rebuild from the repo root with `python paper/make_exhibits.py`, then `python paper/build_tex.py`.
- **Unicode** symbols used verbatim in the text (−, ŷ, σ, δ, ≤, ∞, †, …) are mapped with `newunicodechar`.
- **Tables:**
  - `\inputtable` sets single spacing and scales an oversized tabular.
  - Tables 1, 3 and 5 and Table S1 are rotated (`sidewaystable`), so their fonts are small.
- **Harmless hyperref warnings** ("Token not allowed in a PDF string") come from the ORCID icon in the author line.
