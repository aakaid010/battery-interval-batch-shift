# TODO for the Overleaf manuscript

Rebuilt on 2026-12-11 from the updated `paper/draft/*.md` by `paper/build_tex.py`, with exhibits from `paper/make_exhibits.py`.

The draft text is converted mechanically. No scientific text was written, rewritten, shortened or added. Captions, placeholders and typesetting were changed only where the build request asked for it (section 5). Everything below is left for the author.

Abstract: 242 words (draft text, counted by whitespace).

## 1. Open markers in the text (shown in red in the PDF)

| # | Section | Marker (verbatim) | Status in main.tex |
|---|---------|-------------------|--------------------|
| 1 | 1 Introduction | [cite Severson 2019; Attia 2020] | Red marker kept, followed by `\citep{severson2019,attia2020}`. Delete the marker once checked. |
| 2 | 1 Introduction | [cite Vovk; Angelopoulos and Bates] | Red marker kept, followed by `\citep{vovk2005,angelopoulos2023}`. Delete the marker once checked. |
| 3 | 2 Related work | [cite reviews] | **Unresolved.** Red marker only: no review was named, so no entry was created. |
| 4 | 2 Related work | [cite Tibshirani et al. 2019; Barber et al. 2023] | Red marker kept, followed by `\citep{tibshirani2019,barber2023}`. Delete the marker once checked. |
| 5 | 2 Related work | [cite Vovk] | Red marker kept, followed by `\citep{vovk2005}`. Delete the marker once checked. |
| 6 | 3.1 Datasets | [verify batch dates and sources: b1–b3 from Severson et al. (2019), b4 from Attia et al. (2020)] | **Open.** Red marker only. |
| 7 | 3.2 Labels and features | [list per dataset from docs/inventory_confirmatory.md] | **Open.** Red marker only. |
| 8 | 3.3 Pre-registration procedure | [add GitHub and Zenodo DOI] | **Open.** Red marker only. |
| 9 | 6.4 A second confirmation could not be run | [verify: add the inventory as Supplementary Table S1] | **Ready to resolve.** Table S1 now exists, in "Supplementary material" after the references, with label `tab:tabS1_c2_inventory`. The marker is kept verbatim. Replace it in the draft with a citation such as "(Supplementary Table S1)". |

## 2. Placeholders (red in the PDF)

- `\journal{[Journal name]}`: elsarticle prints this in the footer.
- **Highlights:** five red placeholder bullets in the `highlights` environment, printed on page 1. Elsevier asks for 3–5 bullets of at most 85 characters each, including spaces. Bullets 4 and 5 are marked optional.
- **Data and code availability:** `[GitHub repository URL]`, `[Zenodo DOI]`.
- **Statements:**
  - CRediT authorship contribution statement;
  - Declaration of competing interest;
  - Declaration of generative AI and AI-assisted technologies in the writing process (new);
  - Funding (new);
  - Acknowledgements (new).
- **Second author:** a commented-out block in the front matter.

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

### Carried over from the previous build

1. **§3.1, SNL exclusions (wording).** The text says "one labelled SNL cell was excluded", but 13 SNL cells were excluded in total: 8 unlabelled and 5 labelled (results/conf/SNL/dropped\_cells.csv). docs/data\_version\_check.md says one labelled cell was dropped *for the same reason*. The sentence may need that qualifier.
2. **§3.2, end-of-life definition.** The definition says "below 80% of nominal capacity", but the rule actually used, given in the Deviation, is Qd ≤ 0.8 × nominal + 0.005 Ah.
3. **§6.3, (iv) on the confirmation sets.** The text says "(iv) over-covered again (0.98–1.00)", but Table 5 at k = 5 shows (iv) at 0.999–1.000. The 0.98 may come from another k.
4. **§6.1, (iv) range on MATR.** "0.977–0.996": Table 3 (R3, k = 1–5) shows 0.982–0.996, so 0.977 presumably comes from k = 8, which no exhibit shows.
5. **§6.3, "Fig. 6 and Table 3 give the results".** The draft's Table 3 is now Table 5. The per-dataset gate verdicts are in Table 3 (the gates table; draft "Table 2"). Consider citing it as well.
6. **Typesetting of feature names.** Feature identifiers (log\_var\_dQ, Q2, Qmax\_minus\_Q2, T\_max, …) and Qdlin are kept as plain text, because they are code names rather than symbols. Set them in `\texttt` if preferred.

### New with this build

7. **The feature table is not cited in the text.** It is now numbered and captioned (Table 2, "Features computed for each cell from cycles 1–100."). It is placed after the "Features." paragraph of §3.2, but no sentence refers to it. Elsevier asks for every table to be cited.
8. **The draft's table numbers differ from the printed ones.** Tables are now numbered in order of first citation. The drafts still use the old numbers; every `Table N` in the text is converted to a `\ref` to the intended table, so the printed numbers are correct:

   | Draft | Printed | Table |
   |---|---|---|
   | Table 1 | 1 | Datasets |
   | (none) | 2 | Features |
   | Table 2 | 3 | Gates |
   | Table 4 | 4 | GPR vs split conformal |
   | Table 3 | 5 | Method comparison |

   If the drafts are edited by hand, use the printed numbers.
9. **§4.4 and Table 5 handle (v) differently.** §4.4 says infinite intervals are "excluded from coverage means, with the number of excluded groups stated". That rule is group-level. (v) has infinite intervals for individual cells and no batch with all intervals infinite. So Table 5 shows (v)'s raw coverage (0.959; worst 0.913), with infinite intervals counted as covering and marked †. The note gives the finite-only values: 0.485 (b1), 0.833 (b3), 0.429 (b4), and none finite in b2. §6.2 reports the same raw values. §4.4 may need a sentence for per-cell infinite intervals.
10. **§6.3, "Miss direction in the confirmation sets".**
    - The paragraph opens "Where the uncorrected intervals were finite and failed, the misses were one-sided". ZN-coin package2 is then said to have "missed on both sides". Its uncorrected coverage is 0.833, so it did not fail the 0.80 criterion, but the sentence order reads like an exception.
    - SNL 25 °C also had infinite uncorrected intervals (all 5 seeds; signed error +0.069), but only SNL 35 °C and ZN-coin package1 are named.
    - All other numbers in the paragraph match results/r4/diag\_confirmatory.csv.
11. **§6.4, the C2 gate.** The text says C2 "was declared with a gate that could be evaluated: groups of at least 15 in-range evaluation cells, and a baseline whose quantile rank is capped". This gate is not recorded in any committed file: docs/protocol\_confirmatory\_c2.md contains only the selection rule, the inventory and the decisions, because Steps 2–3 were never written. Either commit the declared gate or soften the wording.
12. **§6.4 and contribution 4, "SDU … per-cell protocol assignment is not published".** docs/protocol\_confirmatory\_c2.md says only that the assignment is not in BatteryLife metadata or file names. The original source (Zenodo 14859405) was not consulted. "Not published in BatteryLife" would match the record exactly.
13. **§6.4 and Table S1, Farasis download size.** The text says 121 GB; Table S1 says 120.8 GB. These agree after rounding.
14. **Table 3 (gates) has no R4 rows.** Its caption now says it covers the pilot, R1–R3 and the confirmatory test. The R4 comparison appears in Fig. 1 (marked HOLDS† with the second reading in the caption) and in Table 5. Add R4 rows if the gates table should list every round.
15. **Fig. 1 shows C2 as a seventh row** ("declared, not run"). §3.3 says "The study ran as six rounds". That is consistent, because C2 was not run, but readers may count seven boxes.

## 5. Changes made in this build (exhibits and markup only)

- **Title:** "Conformal intervals for battery cycle-life prediction fail under batch shift: a pre-registered study of few-shot recalibration".
- **Table 5 (method comparison)** gains MATR rows for (v), (vi) and (vi-w) from results/r4/r4\_summary.csv at k = 5, with assertions against the manuscript values (0.959/0.913, 0.821/0.734, 0.828/0.720, 88%).
  - The R4 rows for (a), (i) and (iii) are asserted equal to R3.
  - (v) shows its share of infinite intervals per batch and overall (710/805 cells, 88%), and ∞ for width and Winkler.
- **Supplementary Table S1** is the final C2 inventory, parsed from docs/protocol\_confirmatory\_c2.md, with assertions on row count and key counts.
- **Fig. 1:**
  - R4 is added after the confirmatory test, with the verdict HOLDS†.
  - C2 is added as "Declared, not run: no qualifying dataset".
  - The large phase bands are replaced by coloured bars per row (blue for development, green for confirmation).
- **Captions:**
  - Every figure and table caption is one descriptive sentence followed by notes.
  - Repository paths and capitalised words (IN-RANGE, VERDICT) are removed.
  - Notes are no longer drawn inside the figure images, so they appear only once, in the caption. Legends and panel labels stay in the images.
  - Figure captions come from paper/figures/captions.json.
- **Table order:** tables are numbered in order of first citation (see item 8). Wide tables use `sidewaystable` instead of `\afterpage` + landscape, so the numbering follows the source order.
- **Feature table:** numbered and captioned.
- **Maths typesetting:**
  - log10 → $\log_{10}$; Qd → $Q_\mathrm{d}$;
  - S\_src, q\_src, q\_v, q\_w, e\_c, r\_j, y\_i, ŷ\_i, σ\_w → maths;
  - σ\_w = (Σe² / (N − C))^{1/2} → one maths expression.
- **"Section 6.4"** now links to §6.4. Before, the converter only handled one-digit section numbers.
- **Figures** may go on float pages (`[tbp]`), so the taller Fig. 1 no longer pushes every figure to the end.

## 6. References (refs.bib)

All 16 entries were filled from looked-up records. **No entry is UNVERIFIED.**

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

## 7. Build notes

- **Compiling:**
  - `latexmk -pdf` (pdflatex + BibTeX, elsarticle-harv). On Overleaf, use pdfLaTeX.
  - Rebuild from the repo root with `python paper/make_exhibits.py`, then `python paper/build_tex.py`.
- **Unicode** symbols used verbatim in the text (−, ŷ, σ, δ, ≤, ∞, †, …) are mapped with `newunicodechar`.
- **Tables:**
  - `\inputtable` sets single spacing and scales an oversized tabular.
  - Tables 1, 3 and 5 and Table S1 are rotated (`sidewaystable`), so their fonts are small.
- **Harmless hyperref warnings** ("Token not allowed in a PDF string") come from the ORCID icon in the author line.
