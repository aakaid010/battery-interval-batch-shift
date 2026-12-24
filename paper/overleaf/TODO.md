# TODO for the Overleaf manuscript

Rebuilt on 2026-12-13 from the shortened `paper/draft/*.md` by `paper/build_tex.py`, with exhibits from `paper/make_exhibits.py`.

The draft text is converted mechanically. No scientific text was written, rewritten, shortened or added. Everything below is left for the author.

**Size:**
- main.pdf: 19 pages; supplementary.pdf: 10 pages (Table S2 runs over two pages; Table S4, Figs. S3 and S4 added 2026-12-24).
- Main text, Introduction to Conclusion: about 4,900 words (4,409 before the 2026-12-24 draft update, which added a net 491 words outside the abstract; not recounted from scratch). The original count covered the draft paragraphs and lists; headings, the feature table, captions, the abstract and the drafting checklist are excluded.
- Abstract: 246 words (counted by whitespace), after the 2026-12-24 abstract edit.

## 1. Open markers in the text (shown in red in the PDF)

None. The shortened drafts state the feature lists, the repository URL and the DOI themselves. The [list per dataset ...] and [add GitHub and Zenodo DOI] markers are gone, and their handling was removed from build\_tex.py. Five citation markers are still in the drafts. build\_tex.py turns each into its citation, with no red text:
- [cite Severson 2019; Attia 2020];
- [cite Vovk; Angelopoulos and Bates];
- [cite Hu et al. 2020, ...; Sulzer et al. 2021, ...];
- [cite Tibshirani et al. 2019; Barber et al. 2023];
- [cite Vovk].

Plain URLs in the draft text (§3.3) are set with `\url`, so they break at the margin.

## 2. Placeholders (red in the PDF)

None. On 2026-12-24 the five statements (CRediT, competing interest, funding, acknowledgements, generative-AI declaration) were filled in build\_tex.py with the author's text, and the commented-out second-author block was removed from the front matter. The generative-AI heading now reads "... in the manuscript preparation process".

- **Filled:**
  - Data and code availability: the GitHub URL and Zenodo DOI.
  - The journal: Journal of Energy Storage. elsarticle does not print it in this MiKTeX version.
  - The highlights: five bullets of 74–80 characters.

## 3. Draft checklist kept out of the paper

`02_data_methods.md` ends with "Items to verify before submission". This is a drafting checklist, so it is not in main.tex. It is reproduced verbatim:

- [ ] Batch dates and original sources of MATR b1–b4 (Severson et al., 2019; Attia et al., 2020). Liu (2026) labels the Severson batches 2017-05, 2017-06 and 2018-04; Wu et al. (2026) confirm the 2018 batch has 40 cells, matching our b3.
- [ ] Dataset sources and cell counts: resolved in docs/data\_version\_check.md and stated in 3.1. Still open: the SNL label file lists 52 cells while the BatteryLife paper says 50; mention it in a footnote if no explanation is found.
- [ ] Per-dataset feature lists for the confirmation sets (docs/inventory\_confirmatory.md).
- [ ] The confirmatory end-of-life tolerance of 80.45% of nominal: confirm the wording against docs/protocol\_confirmatory.md.
- [ ] Whether the S3 analysis used the same calibration fraction and seeds as S1 and S2.
  - **Checked in the code: yes** (src/evaluate.py, used for the pilot and R1).
  - S1, S2 and S3 run through one loop, so each gets the same 25% calibration fraction (`ncal = round(0.25 * len(tr))`), seeds 0–4 (`SEEDS = range(5)`) and model seeds.
  - results/per\_cell\_runs.csv confirms seeds 0–4 for each split.
  - The calibration draws differ between instances (random-generator seed `1000 * instance + seed`), but the procedure is identical.
  - S1 uses a 70/30 train/test split; S2 and S3 hold out a whole batch or cluster.
- [ ] Code and data availability statement with the GitHub link and Zenodo DOI.

**Done but still unticked in the draft:**
- The per-dataset feature lists are now stated in §3.2.
- The code and data availability statement is filled.

The draft header lines (document titles, the date/author line and the one-line notes on what each file contains) are also left out of main.tex.

## 4. Things that may be wrong or need a decision (NOT changed)

1. **Exhibit numbering.** Main-text exhibits are numbered in order of first citation, and every in-text reference uses `\ref`, so text and exhibits agree. If you edit the drafts by hand, use the printed numbers.

   | Draft | Printed | Exhibit |
   |---|---|---|
   | Table 1 | Table 1 | Datasets |
   | Table F | Table 2 | Features |
   | Table 3 | Table 3 | Methods at k = 5 |
   | Fig. 1–4 | Figs. 1–4 | unchanged |
   | Fig. 6 | Fig. 5 | Confirmatory test |
   | Fig. 8 | Fig. 6 | Power of a coverage test (R5) |

2. **Supplementary exhibits.** They use the S-numbers the drafts cite:
   - Table S1: C2 inventory;
   - Table S2: gates, formerly Table 2;
   - Table S3: GPR vs split conformal, formerly Table 4;
   - Fig. S1: coverage against width, formerly Fig. 5;
   - Fig. S2: offset decomposition, formerly Fig. 7.

   main.tex cites them as plain text ("Supplementary Table~S2"), because they are in another document. build\_tex.py checks that every S-number cited exists and that every supplementary exhibit is cited. supplementary.tex holds only the five exhibits, with no text of its own apart from the heading "Supplementary material".
3. **Typesetting of feature names.** Feature identifiers (log\_var\_dQ, Q2, Qmax\_minus\_Q2, T\_max, …) are kept as plain text, because they are code names. Set them in `\texttt` if preferred.
4. **§6.4 and Table S1, Farasis download size.** The text says 121 GB and Table S1 says 120.8 GB. They agree after rounding.
5. **Resolved: Table S2 (gates) now has the R4 comparison.** See section 5.
6. **Resolved by the draft edit: Fig. 1 has eight rows.** §3.3 now says that Fig. 1 also shows R5 and the second confirmatory test, which was not run.
7. **§6.1, "0.977–0.996 over k = 1–8".** This is correct (results/r3/r3\_summary.csv), but no exhibit shows k = 8.
8. **Feature-list sentence:** build\_tex.py no longer holds its own version; the draft's own wording is printed.

## 4b. Figure restyle (2026-12-24)

- One colour per method in every figure ((a) #2878D8, (i) #F07030, (ii) #707070, (iii) #00B090, (iv) #8C5A2B brown); sentence-case axis labels with $\log_{10}$; figures saved at exactly 7.2 in (multi-panel) or 3.5 in (Figs. 7, 8 and Supplementary Fig. S1) wide, smallest text 7 pt, at most three font sizes. The preprint scales the 7.2 in figures to its 160 mm text block (7 pt prints at about 6.1 pt there; at journal size it is 7 pt).
- make\_exhibits.py checks every saved figure for text overlapping text, data or reference lines and for text outside the canvas; none remain.
- Graphical abstract: paper/figures/graphical\_abstract.pdf/.png (5.5 x 2.6 in, 300 dpi), a separate upload file, not in main.pdf or this project.
- refs.bib: stray "}" after zhang2024batteryml removed.

## 5. Changes made in this build (2026-12-24, R6 and R7)

- **Drafts:** rebuilt verbatim from the updated `paper/draft/*.md` (contributions, §3.3, §6.1 R6/R7 paragraphs, §7.1, §7.3, §8, §9, abstract).
- **Fig. 1:** R6 (FAIL) and R7 (PASS) rows added, with purple bars for the simulations; values recomputed from results/r6 and results/r7 and checked against the recorded verdicts. Caption extended.
- **Supplementary Fig. S3:** R6, (iii) mean coverage against k per tau/sigma (results/r6 figure, redrawn from r6_summary.csv at print size). The caption states that the gate failed and why.
- **Supplementary Table S4:** R6 at k = 5 and 8, tau/sigma 0, 0.5, 1, 2, Normal noise, n_eval = 40; (i), (ii), (iii) mean coverage and (iii) p10; both source-offset variants.
- **Supplementary Fig. S4:** R7, p10 gain of (iii) over (i) against s, panels by k (results/r7 figure, redrawn from r7_summary.csv at print size). The caption states that R7 was designed after R6, that its gate tolerances were fixed from R6 values, and that the gate passed.
- **build\_tex.py:** "Supplementary Fig. S3 and Table S4" now registers both exhibits; τ, ρ and ≈ are mapped for LaTeX.

**Resolved in the draft (2026-12-24):** §6.1 now gives the pure-offset differences as −0.002 to +0.027, consistent with the R7 paragraph.

## 5b. Changes made in the 2026-12-13 build (R4 in Table S2)

- **Table S2 (gates):** the R4 comparison is added, from results/r4/r4\_report.md ("Verdict under both readings").
  - **Criterion 1, reading A** (worst-batch coverage, finite intervals only, the pre-registered rule): (iii) 0.806 (b3); (v) has no finite interval in b2; (vi) 0.734 (b4); (vi-w) 0.721 (b4). Met.
  - **Criterion 2** (lowest mean Winkler among methods with mean coverage in [0.85, 0.95]): only (iii) is in the band (0.887; Winkler 0.325). Met.
  - **Reading A verdict:** HOLDS.
  - **Criterion 1, reading B** (infinite intervals count as covering; not pre-registered): (iii) 0.806, (v) 0.913, (vi) 0.734, (vi-w) 0.720. Not met.
  - **Reading B verdict:** DOES NOT HOLD.
  - **How the values were produced:** make\_exhibits.py recomputes them from results/r4/r4\_summary.csv and asserts them against the recorded values and both verdicts in r4\_report.md.
  - **Caption:** now "... the confirmatory test and the R4 comparison". The notes define readings A and B.
- **Table S2 layout:** wrapped columns. The table continues on a second page ("Table S2 (continued)") from the confirmatory rows on, because at one page it had to be shrunk until it was unreadable.
- **Draft edit:** §3.3 (the Fig. 1 contents) was converted verbatim.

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
  - Two documents: `main.tex` (the paper) and `supplementary.tex` (Supplementary Material, same title and author). Compile each one separately. On Overleaf, set main.tex as the main document and compile supplementary.tex by selecting it.
- **Unicode** symbols used verbatim in the text (−, ŷ, σ, δ, ≤, ∞, †, …) are mapped with `newunicodechar`.
- **Tables:**
  - `\inputtable` sets single spacing and scales an oversized tabular.
  - Tables 1 and 3 in the paper and Tables S1 and S2 in the supplement are rotated (`sidewaystable`), so their fonts are small.
- **Harmless hyperref warnings** ("Token not allowed in a PDF string") come from the ORCID icon in the author line.
