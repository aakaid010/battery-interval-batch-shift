"""Mechanical Markdown -> LaTeX conversion of paper/draft/*.md into paper/overleaf/main.tex,
plus the separate Supplementary Material document paper/overleaf/supplementary.tex.

Text is carried over verbatim: only escaping, markup conversion (including inline maths for
symbols such as log10, S_src and Qd), citation commands, cross-references and red marker
colouring are applied. Figure captions come from paper/figures/captions.json and table
captions from paper/tables/*.tex, both written by paper/make_exhibits.py.

Usage (from repo root):  python paper/build_tex.py [report.json]
"""
import json
import re
import shutil
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
DRAFT = PAPER / "draft"
OUT = PAPER / "overleaf"

TITLE = ("Conformal intervals for battery cycle-life prediction fail under batch shift: "
         "a pre-registered study of few-shot recalibration")

# ---------------------------------------------------------------- exhibits
CAPTIONS = {int(k): v for k, v in json.loads((PAPER / "figures" / "captions.json").read_text(encoding="utf-8")).items()}
# Main-text exhibits. The drafts' own numbers only identify which exhibit is meant; LaTeX
# numbers figures and tables in order of first citation.
FIGFILES = {1: "fig1_design", 2: "fig2_coverage_by_split", 3: "fig3_miscentring", 4: "fig4_coverage_vs_k",
            6: "fig6_confirmatory", 8: "fig8_power"}
# Figure widths as a fraction of \linewidth (1 for multi-panel figures, 0.75 for single-panel ones), keyed by exhibit
# number; make_exhibits.py draws each figure at this printed width and checks its text is at least 7 pt.
_FRAC = json.loads((PAPER / "figures" / "widths.json").read_text(encoding="utf-8"))
_FIGNAME = {1: "fig1_design", 2: "fig2_coverage_by_split", 3: "fig3_miscentring", 4: "fig4_coverage_vs_k",
            5: "fig5_coverage_vs_width", 6: "fig6_confirmatory", 7: "fig7_offset_coverage", 8: "fig8_power",
            9: "figS3_r6_coverage_vs_k", 10: "figS4_r7_p10_gain_vs_s"}
FIGWIDTH = {n: (r"\linewidth" if _FRAC[f] == 1 else f"{_FRAC[f]:g}\\linewidth") for n, f in _FIGNAME.items()}
TABFILES = {1: "tab1_datasets", 3: "tab3_methods_k5"}
# Supplementary Material (separate document); the drafts cite these by their fixed S-numbers.
# (S-number, file, exhibit number for captions.json / FIGWIDTH)
SUPP_TABLES = [(1, "tabS1_c2_inventory"), (2, "tab2_gates"), (3, "tab4_gpr_vs_split"), (4, "tabS4_r6_summary")]
SUPP_FIGS = [(1, "fig5_coverage_vs_width", 5), (2, "fig7_offset_coverage", 7), (3, "figS3_r6_coverage_vs_k", 9),
             (4, "figS4_r7_p10_gain_vs_s", 10)]
FEATURE_CAPTION = "Features computed for each cell from cycles 1\u2013100."

# ---------------------------------------------------------------- citations
# Citation markers whose references were checked: the investigator asked (release prep) to
# drop the red marker text and keep only the citation.
MARKER_CITES = {
    "cite Severson 2019; Attia 2020": "severson2019,attia2020",
    "cite Vovk; Angelopoulos and Bates": "vovk2005,angelopoulos2023",
    "cite Tibshirani et al. 2019; Barber et al. 2023": "tibshirani2019,barber2023",
    "cite Vovk": "vovk2005",
}
# Markers the investigator asked to resolve: replaced in full, no red text left. (The
# [list per dataset ...] and [add GitHub and Zenodo DOI] markers are gone from the drafts,
# which now state the feature lists, URL and DOI themselves; any other marker stays red.)
MARKER_RESOLVED = {
    'cite Hu et al. 2020, Joule, "Battery lifetime prognostics"; Sulzer et al. 2021, Joule':
        r"\cite{hu2020,sulzer2021}",
}
HIGHLIGHTS = [  # verbatim from the investigator; at most 85 characters each (checked below)
    "Random-split validation hides a coverage failure in battery-life intervals",
    "Coverage of nominal 90% intervals falls to 0.15\u20130.62 under batch shift",
    "The failure is a batch-specific offset of predictions, not narrow intervals",
    "On MATR, recalibrating with five new cells beat refitting and weighted conformal",
    "None of 15 further public datasets has enough cells per group to confirm a fix",
]
for _h in HIGHLIGHTS:
    assert len(_h) <= 85, (len(_h), _h)
JOURNAL = "Journal of Energy Storage"
# Numbered citations (Journal of Energy Storage, elsarticle-num): a textual citation keeps the authors' names as
# written in the draft and replaces the year with the reference number ("Severson et al. [n]"); a parenthetical
# citation becomes the bracketed number ("... BatteryLife [n]"). The space before a citation is made unbreakable
# in inline().
AUTHOR_YEAR = [  # (verbatim text, replacement); applied outside markers only
    ("(Zhang et al., BatLiNet)", r"(Zhang et al.~\cite{zhang2025batlinet}, BatLiNet)"),
    ("such as BatteryML and BatteryLife", r"such as BatteryML \cite{zhang2024batteryml} and BatteryLife"),
    ("Severson et al. (2019)", r"Severson et al.~\cite{severson2019}"),
    ("Attia et al. (2020)", r"Attia et al.~\cite{attia2020}"),
    ("(Tan et al., 2025)", r"\cite{tan2025}"),
    ("Yu et al. (2024)", r"Yu et al.~\cite{yu2024}"),
    ("Javanmardi and Hüllermeier (2022)", r"Javanmardi and Hüllermeier~\cite{javanmardi2022}"),
    ("Wu et al. (2026)", r"Wu et al.~\cite{wu2026}"),
    ("Pregowska and Marynowicz (2026)", r"Pregowska and Marynowicz~\cite{pregowska2026}"),
    ("Liu (2026)", r"Liu~\cite{liu2026}"),
    ("(Preger et al., 2020)", r"\cite{preger2020}"),
    ("(Zhu et al., 2022)", r"\cite{zhu2022}"),
    ("Tibshirani et al. (2019)", r"Tibshirani et al.~\cite{tibshirani2019}"),
]
MARKER_RE = re.compile(r"\[((?:cite|verify|list per dataset|add GitHub)[^\]]*)\]")

# ---------------------------------------------------------------- inline maths (typesetting only)
MATH_EXACT = [  # whole expressions first
    ("σ_w = (Σe² / (N − C))^{1/2}", r"$\sigma_w = (\Sigma e^2 / (N - C))^{1/2}$"),
    ("S_src = {|y_i − ŷ_i|}", r"$S_\mathrm{src} = \{|y_i - \hat{y}_i|\}$"),
    ("q_src = q(S_src)", r"$q_\mathrm{src} = q(S_\mathrm{src})$"),
    ("r_j = y_j − ŷ_j", r"$r_j = y_j - \hat{y}_j$"),
    ("q_w = q(|e|)", r"$q_w = q(|e|)$"),
]
MATH_SYMBOLS = {"S_src": r"S_\mathrm{src}", "q_src": r"q_\mathrm{src}", "q_v": "q_v", "q_w": "q_w", "e_c": "e_c",
                "r_j": "r_j", "y_j": "y_j", "y_i": "y_i", "ŷ_i": r"\hat{y}_i", "ŷ_j": r"\hat{y}_j", "σ_w": r"\sigma_w"}
MATH_SYM_RE = re.compile(r"(?<![\w\\])(" + "|".join(re.escape(k) for k in MATH_SYMBOLS) + r")(?!\w)")

markers = []      # (section label, marker text) for TODO.md
resolved = []     # markers replaced as instructed
cite_uses = []    # citations inserted, for the report
math_uses = {}    # converted symbol -> count, for the report
current_section = ""


supp_cited = set()


def supp_check(kind, n):
    nums = [k for k, *_ in (SUPP_TABLES if kind == "Table" else SUPP_FIGS)]
    assert n in nums, f"Supplementary {kind} S{n} does not exist"
    supp_cited.add(f"{kind} S{n}")


def main_fig(n):
    assert n in FIGFILES, f"Fig. {n} is not a main-text figure (moved to the supplement?)"
    return n


def esc(s):
    out = []
    for ch in s:
        out.append({"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
                    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}.get(ch, ch))
    return "".join(out)


def inline(s):
    """Convert one Markdown text run to LaTeX."""
    s = s.replace("\\[", "[").replace("\\]", "]").replace("\\_", "_")
    held = []

    def hold(tex):
        held.append(tex)
        return f"\x00{len(held) - 1}\x00"

    def marker(m):
        text = m.group(1)
        if text in MARKER_RESOLVED:
            resolved.append((current_section, "[" + text + "]"))
            return hold(MARKER_RESOLVED[text])
        keys = MARKER_CITES.get(text)
        if keys:
            resolved.append((current_section, "[" + text + "]"))
            cite_uses.append(keys)
            return hold(r"\cite{" + keys + "}")
        markers.append((current_section, "[" + text + "]"))
        return hold(r"\mk{[" + esc(text) + "]}")

    s = MARKER_RE.sub(marker, s)
    for old, new in AUTHOR_YEAR:
        while old in s:
            cite_uses.append(new)
            s = s.replace(old, hold(new), 1)

    def mathhold(key, tex):
        math_uses[key] = math_uses.get(key, 0) + 1
        return hold(tex)

    for old, new in MATH_EXACT:
        while old in s:
            s = s.replace(old, mathhold(old, new), 1)
    s = MATH_SYM_RE.sub(lambda m: mathhold(m.group(1), "$" + MATH_SYMBOLS[m.group(1)] + "$"), s)
    s = re.sub(r"\blog10\b", lambda m: mathhold("log10", r"$\log_{10}$"), s)
    s = re.sub(r"\bQd\b", lambda m: mathhold("Qd", r"$Q_\mathrm{d}$"), s)
    # URLs typeset with \url so they can break at the margin (trailing punctuation stays text)
    s = re.sub(r"https?://[^\s)]*[^\s).,;:]", lambda m: hold(r"\url{" + m.group(0) + "}"), s)
    # Supplementary exhibits live in another document: fixed S-numbers, plain text
    s = re.sub(r"\bSupplementary (Table|Fig\.) S(\d)\b", lambda m: (
        supp_check(m.group(1), int(m.group(2))), hold("Supplementary " + m.group(1) + "~S" + m.group(2)))[1], s)
    # a second exhibit in the same reference ("Supplementary Fig. S3 and Table S4")
    s = re.sub(r"(?<=\x00) and (Table|Fig\.) S(\d)\b", lambda m: (
        supp_check(m.group(1), int(m.group(2))), " and " + hold(m.group(1) + "~S" + m.group(2)))[1], s)
    s = re.sub(r"\bFig\. (\d)", lambda m: hold(r"Fig.~\ref{fig:" + str(main_fig(int(m.group(1)))) + "}"), s)
    s = re.sub(r"\bTable F\b", lambda m: hold(r"Table~\ref{tab:features}"), s)
    s = re.sub(r"\bTable (\d)", lambda m: hold(r"Table~\ref{tab:" + TABFILES[int(m.group(1))] + "}"), s)
    s = re.sub(r"\bSection (\d(?:\.\d)?)", lambda m: hold(r"Section~\ref{sec:" + m.group(1) + "}"), s)
    s = re.sub(r'"([^"]+)"', lambda m: hold("``") + m.group(1) + hold("''"), s)
    bold = []
    s = re.sub(r"\*\*(.+?)\*\*", lambda m: (bold.append(m.group(1)), f"\x01{len(bold) - 1}\x01")[1], s)
    ital = []
    s = re.sub(r"(?<![\w*])\*([^*]+?)\*(?![\w*])", lambda m: (ital.append(m.group(1)), f"\x02{len(ital) - 1}\x02")[1], s)
    s = esc(s)
    s = re.sub("\x01(\\d+)\x01", lambda m: r"\textbf{" + esc(bold[int(m.group(1))]) + "}", s)
    s = re.sub("\x02(\\d+)\x02", lambda m: r"\emph{" + esc(ital[int(m.group(1))]) + "}", s)
    for _ in range(3):  # held items may sit inside bold/italic text
        s = re.sub("\x00(\\d+)\x00", lambda m: held[int(m.group(1))], s)
    return s.replace(" \\cite{", "~\\cite{")  # no line break between a word and its citation number


def md_table(rows):
    """The draft's Markdown feature table, as a numbered and captioned table float."""
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], [r for r in cells[2:]]
    out = [r"\begin{table}[tbp]", r"\centering", r"\small", r"\caption{" + inline(FEATURE_CAPTION) + "}",
           r"\label{tab:features}",
           r"\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash\hsize=0.75\hsize}X"
           r">{\raggedright\arraybackslash\hsize=0.85\hsize}X>{\raggedright\arraybackslash\hsize=1.4\hsize}X@{}}",
           r"\toprule", " & ".join(inline(c) for c in head) + r" \\", r"\midrule"]
    out += [" & ".join(inline(c) for c in r) + r" \\" for r in body]
    out += [r"\bottomrule", r"\end{tabularx}", r"\end{table}"]
    return "\n".join(out)


def fig_env(n):
    w = FIGWIDTH.get(n, r"\textwidth")
    return "\n".join([r"\begin{figure}[tbp]", r"\centering",
                      rf"\includegraphics[width={w}]{{figures/{FIGFILES[n]}.pdf}}",
                      r"\caption{" + inline(CAPTIONS[n]) + "}", rf"\label{{fig:{n}}}", r"\end{figure}"])


def tab_env(n):
    return r"\inputtable{tables/" + TABFILES[n] + "}"


placed_figs, placed_tabs = set(), []


def floats_after(md_block):
    """Floats first cited in this block go right after it, in order of citation, so that LaTeX
    numbers figures and tables in order of first citation."""
    out = []
    for m in re.finditer(r"\b(Fig\.|Table) (\d)", md_block):
        kind, n = m.group(1), int(m.group(2))
        if kind == "Fig." and n not in placed_figs:
            placed_figs.add(n)
            out.append(fig_env(n))
        elif kind == "Table" and TABFILES[n] not in placed_tabs:
            placed_tabs.append(TABFILES[n])
            out.append(tab_env(n))
    return out


def convert(md_text, skip_after=None):
    """Return {section number or name: latex body} for one draft file."""
    global current_section
    lines = md_text.split("\n")
    sections, key, buf = {}, None, []
    i = 0

    def flush_para(par):
        if par:
            text = " ".join(par)
            buf.append(inline(text))
            buf.extend(floats_after(text))

    para = []
    while i < len(lines):
        ln = lines[i]
        if skip_after and ln.startswith(skip_after):
            break
        m2 = re.match(r"^## (?:(\d)\. )?(.+)$", ln)
        m3 = re.match(r"^### (?:(\d\.\d) )?(.+)$", ln)
        if m2:
            flush_para(para); para = []
            if key is not None:
                sections[key] = "\n\n".join(buf)
            key, buf = (m2.group(1) or m2.group(2)), []
            current_section = (f"Section {m2.group(1)}. " if m2.group(1) else "") + m2.group(2)
            if m2.group(1):
                buf.append(r"\section{" + inline(m2.group(2)) + r"}\label{sec:" + m2.group(1) + "}")
            i += 1; continue
        if key is None:          # draft title, date and drafting note before the first section
            i += 1; continue
        if m3:
            flush_para(para); para = []
            current_section = f"Section {m3.group(1)} {m3.group(2)}"
            buf.append(r"\subsection{" + inline(m3.group(2)) + r"}\label{sec:" + m3.group(1) + "}")
            i += 1; continue
        if ln.startswith("```latex"):
            flush_para(para); para = []
            j = i + 1; eq = []
            while not lines[j].startswith("```"):
                eq.append(lines[j]); j += 1
            buf.append("\\begin{equation}\n" + "\n".join(eq) + "\n\\end{equation}")
            i = j + 1; continue
        if ln.startswith("|"):
            flush_para(para); para = []
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i]); i += 1
            placed_tabs.append("features")
            buf.append(md_table(rows)); continue
        mo = re.match(r"^(\d+)\. (.+)$", ln)
        mu = re.match(r"^- (.+)$", ln)
        if mo or mu:
            flush_para(para); para = []
            env = "enumerate" if mo else "itemize"
            pat = r"^\d+\. (.+)$" if mo else r"^- (.+)$"
            items = []
            while i < len(lines) and re.match(pat, lines[i]):
                items.append(re.match(pat, lines[i]).group(1)); i += 1
            buf.append(f"\\begin{{{env}}}\n" + "\n".join(r"\item " + inline(t) for t in items) + f"\n\\end{{{env}}}")
            buf.extend(floats_after(" ".join(items)))
            continue
        if ln.strip() == "":
            flush_para(para); para = []
        else:
            para.append(ln.strip())
        i += 1
    flush_para(para)
    if key is not None:
        sections[key] = "\n\n".join(buf)
    return sections


read = lambda name: (DRAFT / name).read_text(encoding="utf-8")
# Convert in reading order so floats are numbered in order of first citation.
d01, d02, d03 = read("01_front_and_discussion.md"), read("02_data_methods.md"), read("03_results.md")
s01a = convert(d01.split("\n## 7. ")[0])                       # Abstract..Section 2 come first in the paper
s02 = convert(d02, skip_after="### Items to verify before submission")
s03 = convert(d03)
s01b = convert("## 7. " + d01.split("\n## 7. ")[1])             # Sections 7, 8, 9, Abstract, Keywords

abstract_md = s01b.pop("Abstract")
kw_line = re.search(r"\*\*Keywords:\*\* (.+)", d01).group(1)
abstract_tex = abstract_md.replace(r"\textbf{Keywords:} " + inline(kw_line), "").strip()
keywords_tex = r" \sep ".join(inline(k.strip()) for k in kw_line.split(";"))
body = "\n\n".join([s01a["1"], s01a["2"], s02["3"], s02["4"], s03["5"], s03["6"],
                    s01b["7"], s01b["8"], s01b["9"]])
abstract_plain = re.search(r"\n## Abstract\n\n(.+?)\n\n\*\*Keywords", d01, re.S).group(1)

checklist = d02.split("### Items to verify before submission")[1].strip()

preamble = r"""\documentclass[preprint,12pt]{elsarticle}

\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath}
\usepackage{newtxtext,newtxmath}  % Times-like text and maths
\usepackage{microtype}
\usepackage[a4paper,margin=2.5cm]{geometry}
\usepackage{setspace}
\setstretch{1.15}
\usepackage{etoolbox}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{array}
\usepackage{xltabular}  % long supplementary tables that break across pages
\usepackage{pdflscape}
\usepackage{xcolor}
\usepackage{newunicodechar}
\usepackage{textcomp}
\usepackage[font=small,labelfont=bf,labelsep=period,skip=6pt]{caption}
\captionsetup[figure]{name=Fig.}
\usepackage[colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue]{hyperref}
\usepackage{xurl}  % lets the repository URL break at the margin
\usepackage{orcidlink}

% Numbered citations, as used by the Journal of Energy Storage
\biboptions{numbers,sort&compress}

% Tables and captions are single-spaced
\AtBeginEnvironment{table}{\setstretch{1}}
\AtBeginEnvironment{figure}{\setstretch{1}}
\AtBeginEnvironment{landscape}{\setstretch{1}}
\AtBeginEnvironment{thebibliography}{\setstretch{1}}
\renewcommand{\arraystretch}{1.1}

% Floats: allow a page to carry more float material before LaTeX holds floats back
\renewcommand{\topfraction}{0.9}
\renewcommand{\bottomfraction}{0.8}
\renewcommand{\textfraction}{0.1}
\renewcommand{\floatpagefraction}{0.75}
\setcounter{topnumber}{3}
\setcounter{totalnumber}{4}
\makeatletter  % float pages are filled from the top
\setlength{\@fptop}{0pt}
\setlength{\@fpsep}{12pt plus 2fil}
\setlength{\@fpbot}{0pt plus 1fil}
\makeatother

% Unicode characters used verbatim in the draft text
\newunicodechar{−}{\ensuremath{-}}
\newunicodechar{ŷ}{\ensuremath{\hat{y}}}
\newunicodechar{σ}{\ensuremath{\sigma}}
\newunicodechar{τ}{\ensuremath{\tau}}
\newunicodechar{ρ}{\ensuremath{\rho}}
\newunicodechar{≈}{\ensuremath{\approx}}
\newunicodechar{α}{\ensuremath{\alpha}}
\newunicodechar{δ}{\ensuremath{\delta}}
\newunicodechar{Σ}{\ensuremath{\Sigma}}
\newunicodechar{∈}{\ensuremath{\in}}
\newunicodechar{≤}{\ensuremath{\le}}
\newunicodechar{≥}{\ensuremath{\ge}}
\newunicodechar{⌈}{\ensuremath{\lceil}}
\newunicodechar{⌉}{\ensuremath{\rceil}}
\newunicodechar{∞}{\ensuremath{\infty}}
\newunicodechar{₄}{\ensuremath{_4}}
\newunicodechar{²}{\ensuremath{^2}}
\newunicodechar{†}{\textsuperscript{\textdagger}}

% Open-item markers ([cite], [verify], ...) and placeholders stay visible in red; see TODO.md
\newcommand{\mk}[1]{\textcolor{red}{#1}}

% Tables are \input from tables/*.tex (written by make_exhibits.py: booktabs + tabularx at the text width)
\newcommand{\inputtable}[1]{\input{#1}}

% allow a little extra interword space so long file paths inside markers do not overrun the margin
\setlength{\emergencystretch}{3em}

\journal{""" + JOURNAL + r"""}
"""

title_author = r"""
\title{""" + TITLE + r"""}

\author[cuet]{Kazi Ahsan Ahmed Akaid\corref{cor1}\,\orcidlink{0009-0004-2553-1243}}
\ead{akaid0001@gmail.com}
\cortext[cor1]{Corresponding author. ORCID: 0009-0004-2553-1243}
\affiliation[cuet]{organization={Department of Mechanical Engineering, Chittagong University of Engineering \& Technology (CUET)},
            city={Chattogram},
            country={Bangladesh}}

"""

main_front = r"""
% Highlights: 3-5 bullets, at most 85 characters each (including spaces)
\begin{highlights}
""" + "\n".join(r"\item " + inline(h) for h in HIGHLIGHTS) + r"""
\end{highlights}

\begin{abstract}
"""

backmatter = r"""
\section*{Data and code availability}
Code repository: \url{https://github.com/aakaid010/battery-interval-batch-shift}. Archived release: \href{https://doi.org/10.5281/zenodo.25140204}{doi:10.5281/zenodo.25140204}.

\section*{CRediT authorship contribution statement}
Kazi Ahsan Ahmed Akaid: Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Visualization, Writing -- original draft, Writing -- review \& editing.

\section*{Declaration of competing interest}
The author declares that he has no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

\section*{Funding}
This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

\section*{Acknowledgements}
The author thanks the creators of the BatteryLife dataset and the original data providers (Severson et al., Attia et al., Preger et al., and Zhu et al.) for making their battery-ageing data publicly available.

\section*{Declaration of generative AI and AI-assisted technologies in the manuscript preparation process}
During the preparation of this work the author used Claude (Anthropic) to help write and run the analysis code, draft and edit the manuscript text, and prepare figures and LaTeX formatting. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

\bibliographystyle{elsarticle-num}
\bibliography{refs}

\end{document}
"""

tex = (preamble + "\n\\begin{document}\n\n\\begin{frontmatter}\n" + title_author + main_front + abstract_tex + "\n\\end{abstract}\n\n\\begin{keyword}\n" + keywords_tex +
       "\n\\end{keyword}\n\n\\end{frontmatter}\n\n" + body + "\n" + backmatter)
(OUT / "main.tex").write_text(tex, encoding="utf-8")

# ---------------------------------------------------------------- supplementary material
supp = [preamble, r"""
\renewcommand{\thetable}{S\arabic{table}}
\renewcommand{\theHtable}{S\arabic{table}}
\renewcommand{\thefigure}{S\arabic{figure}}
\renewcommand{\theHfigure}{S\arabic{figure}}

\begin{document}

\begin{frontmatter}
""", title_author, r"""
\end{frontmatter}

\section*{Supplementary material}
"""]
for n, f in SUPP_TABLES:  # placed in S-number order, so LaTeX numbers them S1, S2, S3
    supp.append(r"\inputtable{tables/" + f + "}\n\\clearpage\n")
for n, f, k in SUPP_FIGS:
    w = FIGWIDTH.get(k, r"\textwidth")
    supp.append("\n".join([r"\begin{figure}[htbp]", r"\centering", rf"\includegraphics[width={w}]{{figures/{f}.pdf}}",
                            r"\caption{" + inline(CAPTIONS[k]) + "}", rf"\label{{fig:S{n}}}", r"\end{figure}", r"\clearpage", ""]))
supp.append("\n\\end{document}\n")
(OUT / "supplementary.tex").write_text("".join(supp), encoding="utf-8")
assert supp_cited == {f"Table S{n}" for n, _ in SUPP_TABLES} | {f"Fig. S{n}" for n, *_ in SUPP_FIGS}, supp_cited

# copy exhibits into the Overleaf project
(OUT / "figures").mkdir(exist_ok=True); (OUT / "tables").mkdir(exist_ok=True)
for f in list(FIGFILES.values()) + [f for _, f, _ in SUPP_FIGS]:
    shutil.copy2(PAPER / "figures" / f"{f}.pdf", OUT / "figures" / f"{f}.pdf")
for f in list(TABFILES.values()) + [f for _, f in SUPP_TABLES]:
    shutil.copy2(PAPER / "tables" / f"{f}.tex", OUT / "tables" / f"{f}.tex")

report = {"markers": markers, "resolved": resolved, "cites": cite_uses, "math": math_uses, "checklist": checklist,
          "figs": sorted(placed_figs), "table_order": placed_tabs, "supp_cited": sorted(supp_cited),
          "abstract_words": len(abstract_plain.split())}
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
print("figs", sorted(placed_figs), "table order", placed_tabs, "markers", len(markers), "cites", len(cite_uses),
      "math", math_uses, "abstract words", report["abstract_words"])
