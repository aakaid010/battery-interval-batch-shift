# TODO for the Overleaf manuscript

main.tex was converted mechanically from `paper/draft/*.md`. No scientific text was written, rewritten, shortened or added. Everything below is left for the author: it is listed here and was not changed in the text.

## 1. Open markers in the text (shown in red in the PDF)

| # | Section | Marker (verbatim) | Status in main.tex |
|---|---------|-------------------|--------------------|
| 1 | 1 Introduction | [cite Severson 2019; Attia 2020] | Red marker kept, followed by `\citep{severson2019,attia2020}`. Delete the marker once checked. |
| 2 | 1 Introduction | [cite Vovk; Angelopoulos and Bates] | Red marker kept, followed by `\citep{vovk2005,angelopoulos2023}`. Delete the marker once checked. |
| 3 | 2 Related work | [cite reviews] | **Unresolved.** Red marker only: no review was named, so no entry was created. |
| 4 | 2 Related work | [cite Tibshirani et al. 2019; Barber et al. 2023] | Red marker kept, followed by `\citep{tibshirani2019,barber2023}`. Delete the marker once checked. |
| 5 | 2 Related work | [cite Vovk] | Red marker kept, followed by `\citep{vovk2005}`. Delete the marker once checked. |
| 6 | 3.1 Datasets | [verify batch dates and sources: b1–b3 from Severson et al. (2019), b4 from Attia et al. (2020)] | **Open.** Red marker only; the author-year text inside the marker was left as plain text. |
| 7 | 3.2 Labels and features | [list per dataset from docs/inventory_confirmatory.md] | **Open.** Red marker only. |
| 8 | 3.3 Pre-registration procedure | [add GitHub and Zenodo DOI] | **Open.** Red marker only. |

## 2. Placeholders added by the conversion (red in the PDF)

- `\title{[Title to be added]}`: the drafts contain no paper title.
- `\journal{[Journal name]}`: elsarticle prints this in the footer.
- Data and code availability: `[GitHub repository URL]`, `[Zenodo DOI]`.
- CRediT authorship contribution statement: `[CRediT statement to be added by the author(s)]`.
- Declaration of competing interest: `[Declaration of competing interest to be added by the author(s)]`.
- Second author: a commented-out block in the front matter of main.tex.

## 3. Draft checklist moved out of the paper

`02_data_methods.md` ends with "Items to verify before submission". That is a drafting checklist, not paper text, so it is **not** in main.tex. It is reproduced verbatim here:

- [ ] Batch dates and original sources of MATR b1–b4 (Severson et al., 2019; Attia et al., 2020). Liu (2026) labels the Severson batches 2017-05, 2017-06 and 2018-04; Wu et al. (2026) confirm the 2018 batch has 40 cells, matching our b3.
- [ ] Dataset sources and cell counts: resolved in docs/data_version_check.md and stated in 3.1. Still open: the SNL label file lists 52 cells while the BatteryLife paper says 50; mention it in a footnote if no explanation is found.
- [ ] Per-dataset feature lists for the confirmation sets (docs/inventory_confirmatory.md).
- [ ] The confirmatory end-of-life tolerance of 80.45% of nominal: confirm the wording against docs/protocol_confirmatory.md.
- [ ] Whether the S3 analysis used the same calibration fraction and seeds as S1 and S2.
- [ ] Code and data availability statement with the GitHub link and Zenodo DOI.

The draft header lines (document titles "Manuscript draft: …", the date/author line "Dec 10, 2026 · @Akaid", and the one-line notes on what each file contains) were also left out of main.tex.

## 4. Things that may be wrong or need a decision (NOT changed)

1. **§3.1, SNL exclusions (wording).** The text says "one labelled SNL cell was excluded", but 61 − 48 = 13 SNL cells were excluded: 8 unlabelled and 5 labelled (results/conf/SNL/dropped_cells.csv has 13 rows). docs/data_version_check.md says one labelled cell was dropped *for the same reason* (never reaching 80.45%). The sentence may need "for the same reason" or similar so it does not read as the only labelled exclusion.
2. **§3.2, end-of-life definition.** The first sentence defines cycle life as Qd falling "below 80% of nominal capacity". The Deviation paragraph then says the rule actually used was Qd ≤ 0.8 × nominal + 0.005 Ah (80.45% of nominal for the confirmation sets). Consider stating the rule that was used in the definition, or pointing to the Deviation.
3. **§6.2, (iv) coverage on the confirmation sets.** The text says "(iv) over-covered again (0.98–1.00)". Table 3 at k = 5 gives (iv) mean coverage 1.000 in SNL, Tongji and ZN-coin, with minimum group 0.999–1.000. 0.98 may come from other k values; check which k the range refers to.
4. **§6.1, (iv) range on MATR.** "mean coverage was 0.977–0.996". Table 2 (R3, k = 1–5) shows 0.982–0.996, so 0.977 presumably comes from k = 8, which no exhibit shows. Fine if intended.
5. **§6.2, "Fig. 6 and Table 3 give the results".** The per-dataset gate verdicts are in Table 2 (Conf. rows). Consider citing Table 2 as well.
6. **Table order.** Table 4 is first cited in §5.3, before Table 3 (first cited in §6.1). To keep the draft's numbering 1–4, Table 4 is placed right after Table 3 in §6.1. Elsevier asks for tables numbered in order of first citation. Either swap the numbers of Tables 3 and 4 (files and text) or accept the current order.
7. **Figure captions.** As instructed, each caption is the note printed under the figure in the PDF (verbatim; Fig. 2's † restored from make_exhibits.py, where pdftotext dropped it). Consequences:
   - The same note is still printed *inside* each figure image, so it appears twice.
   - The captions have no descriptive first sentence. Fig. 1 starts with "*R2 passed …" and Fig. 5 is only "Source: results/r3/r3_summary.csv. Shaded 0.85-0.95."
   - Captions for Figs. 2–6 cite repository file paths (results/…csv), which journals usually do not accept in captions.
8. **Table captions and notes** (from paper/tables/*.tex, unchanged) are terse ("Datasets"), include repository file paths, and Table 4's caption has "IN-RANGE" in capitals. Tables 1–3 are set on landscape pages, and all four are scaled down to fit, so the font is small. Restyling would mean editing the table files or make_exhibits.py.
9. **§3.2 feature table** (Markdown in the draft) has no number or caption. It is typeset inline as a booktabs table. Elsevier requires every table to be numbered and captioned.
10. **§2, "BatteryML"** is named without a reference.
11. **§2, BatLiNet.** The text says "(Zhang et al., BatLiNet)" without a year. It is cited as arXiv:2310.05052 (2023) and renders as "(Zhang et al., 2023, BatLiNet)". Check whether a journal version should be cited instead (not looked up).
12. **Tibshirani et al. 2019** is cited from its arXiv record (1904.06019). A NeurIPS 2019 proceedings version exists but was not looked up, so it is not used.
13. **Elsevier items not in the drafts:** Highlights (separate file), declaration of generative AI use in writing, Funding, Acknowledgements.
14. **Typesetting kept verbatim:** "log10", "Qd", "S_src", "q_src" and similar appear as plain text, not math (e.g. log$_{10}$, $S_\mathrm{src}$). Converting them would be a markup choice for the author.

## 5. References (refs.bib)

All 15 entries were filled only from records looked up on 2026-12-10. **No entry is UNVERIFIED.**

| Key | Source of the fields |
|-----|----------------------|
| severson2019 | Crossref, doi:10.1038/s41560-019-0356-8 |
| attia2020 | Crossref, doi:10.1038/s41586-020-1994-5 |
| preger2020 | Crossref, doi:10.1149/1945-7111/abae37 |
| zhu2022 | Crossref, doi:10.1038/s41467-022-29837-w |
| tan2025 | Crossref, doi:10.1145/3711896.3737372 (KDD 2025); arXiv:2502.18807 |
| zhang2023batlinet | arXiv API, 2310.05052 |
| yu2024 | Crossref, doi:10.1109/isgteurope62998.2024.10863102 |
| javanmardi2022 | arXiv API, 2212.14612 |
| wu2026 | Crossref, doi:10.3390/a19070535 |
| pregowska2026 | Crossref, doi:10.1016/j.enconman.2026.122086 |
| liu2026 | arXiv API, 2610.41696 |
| vovk2005 | Crossref, doi:10.1007/b106715 (title, publisher, year); authors from Open Library, ISBN 0387001522, because the Crossref record has no author list |
| angelopoulos2023 | Crossref, doi:10.1561/2200000101 |
| tibshirani2019 | arXiv API, 1904.06019 |
| barber2023 | Crossref, doi:10.1214/23-AOS2276 |

## 6. Build notes

- Compiles with `latexmk -pdf` (pdflatex + BibTeX, elsarticle-harv). On Overleaf, use the pdfLaTeX compiler.
- The Unicode symbols used verbatim in the text (−, ŷ, σ, δ, ≤, ∞, …) are mapped with `newunicodechar` in the preamble.
- Tables are `\input` unchanged from tables/*.tex. The `\inputtable` wrapper only scales an over-wide tabular and sets single spacing inside it.
- Harmless hyperref warnings ("Token not allowed in a PDF string") come from elsarticle putting the author line, with \corref and the ORCID icon, into the PDF metadata.
