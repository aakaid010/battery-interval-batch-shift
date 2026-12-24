"""Build the paper's figures and tables from committed result files only.

No models are fitted and nothing is re-run. Every plotted or tabulated number is read
from results/ (CSV files or the recorded Markdown reports) or, for Supplementary Table S1,
from the final C2 inventory in docs/protocol_confirmatory_c2.md. Where a value also appears
in a report or in the manuscript text, an assertion checks that the two agree.

Figure notes are not drawn inside the images; they are written, with the descriptive first
sentence, to paper/figures/captions.json, which the LaTeX build uses as figure captions.

Usage (from repo root):  python paper/make_exhibits.py
"""
import json
import shutil
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
FIG = ROOT / "paper" / "figures"
TAB = ROOT / "paper" / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

# validated palette from earlier rounds (figures/r3, figures/conf)
# One colour per method in every figure: (a) blue, (i) orange, (ii) grey, (iii) green, (iv) brown.
BLUE, ORANGE, GREY, GREEN, BROWN = "#2878D8", "#F07030", "#707070", "#00B090", "#8C5A2B"
GOLD = "#f2a600"  # Fig. 1 verdict badges only (PASS*, HOLDS)
PURPLE = "#8e6bbf"  # simulation rounds (R6, R7) in Fig. 1
INK, MUTED = "#222222", "#666666"
METHOD_STYLE = {  # key: (label, colour, marker)
    "none": ("(a) no correction", BLUE, "o"),
    "i_bias": ("(i) bias correction", ORANGE, "s"),
    "ii_recal": ("(ii) in-sample recal.", GREY, "v"),
    "iii_honest": ("(iii) honest recal.", GREEN, "^"),
    "iv_batch": ("(iv) batch-effect conformal", BROWN, "D"),
    "v_weighted": ("(v) weighted split conformal", None, None),
    "vi_refit": ("(vi) refit", "black", "p"),
    "vi_refit_w5": ("(vi-w) refit, weight 5", None, None),
}
CAPTIONS = {}  # figure number -> caption (descriptive sentence, then notes)
BATCHES = ["b1", "b2", "b3", "b4"]
CONF = ["SNL", "Tongji", "ZN-coin"]

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 7, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#444444", "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.titlesize": 8, "axes.titleweight": "bold", "legend.frameon": False,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.labelsize": 8, "legend.fontsize": 7,
    "pdf.fonttype": 42,
})

# Submission sizes: multi-panel figures 7.2 in wide, single-panel figures 3.5 in wide. Every figure is drawn and
# saved at exactly that width (no "tight" cropping), and save() checks at that size that no text is smaller than
# MIN_PT, that at most three font sizes are used, that no text leaves the canvas, and that no text overlaps other text,
# data or a reference line. The LaTeX preprint scales the 7.2 in figures to its 160 mm text block.
TEXTWIDTH_IN = 160 / 25.4
MIN_PT = 7.0
MULTI_IN, SINGLE_IN = 7.2, 3.5
FIG_IN = {"fig1_design": MULTI_IN, "fig2_coverage_by_split": MULTI_IN, "fig3_miscentring": MULTI_IN,
          "fig4_coverage_vs_k": MULTI_IN, "fig5_coverage_vs_width": SINGLE_IN, "fig6_confirmatory": MULTI_IN,
          "fig7_offset_coverage": SINGLE_IN, "fig8_power": SINGLE_IN, "figS3_r6_coverage_vs_k": MULTI_IN,
          "figS4_r7_p10_gain_vs_s": MULTI_IN}
# printed width in the LaTeX documents, as a fraction of \linewidth (written to figures/widths.json)
FIG_FRAC = {k: round(min(1.0, v / TEXTWIDTH_IN), 4) for k, v in FIG_IN.items()}
FONT_CHECK = {}  # figure -> (smallest font, number of font sizes)
OVERLAPS = {}    # figure -> list of remaining text conflicts


def print_width(name):
    return FIG_IN[name]


def _tbox(t, rend):
    """Box of the text itself (an Annotation's own extent would include its leader line)."""
    return matplotlib.text.Text.get_window_extent(t, rend)


def _texts(fig):
    """Visible, drawn texts (tick labels of ticks outside the view limits are not drawn and are left out)."""
    rend = fig.canvas.get_renderer()
    drawn, ticklabels = set(), set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                ticklabels.update((id(tk.label1), id(tk.label2)))
            if ax.axison:  # an axes switched off draws no tick labels
                for tk in axis._update_ticks():
                    drawn.update((id(tk.label1), id(tk.label2)))
    return [t for t in fig.findobj(matplotlib.text.Text)
            if t.get_visible() and t.get_text().strip() and _tbox(t, rend).width > 0
            and (id(t) not in ticklabels or id(t) in drawn)]


def _data_items(ax):
    """Data and reference-line artists of an axes (gridlines and shaded bands excluded)."""
    from matplotlib.container import BarContainer
    bars = [b for c in ax.containers if isinstance(c, BarContainer) for b in c]
    return list(ax.lines), list(ax.collections), bars


def _seg_hits(pts, bb):
    from matplotlib.path import Path
    for a, b in zip(pts[:-1], pts[1:]):
        if np.isfinite(a).all() and np.isfinite(b).all() and Path([a, b]).intersects_bbox(bb, filled=False):
            return True
    return False


def text_conflicts(fig, t, others=None, tol=0.4):
    """Conflicts of one text with data/reference lines in its axes (or any axes, for figure-level text), with the
    canvas, and with the other texts. tol (pt) shrinks the text box, so that touching by less than tol is ignored."""
    from matplotlib.transforms import Bbox
    from matplotlib.collections import PathCollection, LineCollection
    rend = fig.canvas.get_renderer()
    px = tol * fig.dpi / 72
    bb0 = _tbox(t, rend)
    bb = Bbox.from_extents(bb0.x0 + px, bb0.y0 + px, bb0.x1 - px, bb0.y1 - px)
    out = []
    W, H = fig.bbox.width, fig.bbox.height
    if bb.x0 < 0 or bb.y0 < 0 or bb.x1 > W or bb.y1 > H:
        out.append("outside the canvas")
    ax_t = t.axes
    if ax_t is None:
        ax_list = [a for a in fig.axes if a.bbox.overlaps(bb)]
    else:
        ax_list = [ax_t]
    for ax in ax_list:
        lines, colls, bars = _data_items(ax)
        clip = Bbox.intersection(bb, ax.bbox)
        for l in lines:
            if not l.get_visible():
                continue
            b = clip if l.get_clip_on() else bb
            if b is None:
                continue
            pts = l.get_transform().transform(l.get_xydata())
            if l.get_linestyle() not in ("None", "none", "", " ") and _seg_hits(pts, b):
                out.append(f"line {l.get_label()!r}")
            if l.get_marker() not in (None, "None", "none", "", " "):
                r = l.get_markersize() / 2 * fig.dpi / 72
                if any(b.x0 - r <= x <= b.x1 + r and b.y0 - r <= y <= b.y1 + r for x, y in pts if np.isfinite(x)):
                    out.append(f"markers of {l.get_label()!r}")
        for c in colls:
            if not c.get_visible() or clip is None:
                continue
            if isinstance(c, PathCollection):
                pts = c.get_offset_transform().transform(c.get_offsets())
                sz = np.broadcast_to(np.asarray(c.get_sizes(), float), (len(pts),)) if len(c.get_sizes()) else np.zeros(len(pts))
                for (x, y), s_ in zip(pts, sz):
                    r = np.sqrt(s_) / 2 * fig.dpi / 72
                    if clip.x0 - r <= x <= clip.x1 + r and clip.y0 - r <= y <= clip.y1 + r:
                        out.append("scatter point"); break
            elif isinstance(c, LineCollection):
                tr = c.get_transform()
                if any(_seg_hits(tr.transform(pp.vertices), clip) for pp in c.get_paths()):
                    out.append("error bar")
        if t.get_gid() != "inbar":
            for b in bars:
                if b.get_window_extent(rend).overlaps(bb):
                    out.append("bar"); break
    for o in (others if others is not None else _texts(fig)):
        if o is t:
            continue
        ob = _tbox(o, rend)
        if bb.overlaps(Bbox.from_extents(ob.x0 + px, ob.y0 + px, ob.x1 - px, ob.y1 - px)):
            out.append(f"text {o.get_text()[:20]!r}")
    return out


def legend_conflicts(fig):
    """Legend boxes against data and reference lines."""
    out = []
    rend = fig.canvas.get_renderer()
    legs = [a.get_legend() for a in fig.axes if a.get_legend()] + list(fig.legends)
    for lg in legs:
        bb = lg.get_window_extent(rend)
        for ax in fig.axes:
            if not ax.bbox.overlaps(bb):
                continue
            lines, colls, bars = _data_items(ax)
            from matplotlib.transforms import Bbox
            clip = Bbox.intersection(bb, ax.bbox)
            if clip is None:
                continue
            for l in lines:
                if l.get_linestyle() not in ("None", "none", "", " ") and \
                        _seg_hits(l.get_transform().transform(l.get_xydata()), clip):
                    out.append(f"legend box touches line {l.get_label()!r} in axes {ax.get_title(loc='left')!r}")
            if any(b.get_window_extent(rend).overlaps(clip) for b in bars):
                out.append("legend box touches a bar")
    return out


def overlap_report(fig):
    fig.canvas.draw()
    texts = _texts(fig)
    issues = []
    for t in texts:
        for c in text_conflicts(fig, t, texts):
            if c.startswith("text "):  # report each text pair once
                o = next(o for o in texts if o is not t and c == f"text {o.get_text()[:20]!r}")
                if id(o) < id(t):
                    continue
            issues.append(f"{t.get_text()[:30]!r}: {c}")
    return issues + legend_conflicts(fig)


def place(fig, ax, xy, text, candidates, color=None, arrow=False, **kw):
    """Annotate xy with text at the first candidate offset (points) whose text has no conflict; after the given
    candidates, rings of offsets at growing distance are tried (with a leader line)."""
    ring = [(round(r * np.cos(a_)), round(r * np.sin(a_))) for r in (10, 16, 24, 32, 42, 54)
            for a_ in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    for n_, (dx, dy) in enumerate(list(candidates) + ring):
        if n_ >= len(candidates):
            arrow = True
        ha = "left" if dx > 0 else ("right" if dx < 0 else "center")
        va = "bottom" if dy > 0 else ("top" if dy < 0 else "center")
        a = ax.annotate(text, xy, xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=color or INK,
                        arrowprops=dict(arrowstyle="-", color="0.55", lw=0.5, shrinkA=0, shrinkB=2) if arrow else None,
                        **kw)
        fig.canvas.draw()
        if not text_conflicts(fig, a):
            return a
        a.remove()
    raise AssertionError(f"no free position for label {text!r}")


def save(fig, name, path=None, width=None):
    width = width or print_width(name)
    assert abs(fig.get_figwidth() - width) < 1e-6, (name, fig.get_figwidth(), width)
    fig.canvas.draw()
    sizes = sorted({round(t.get_fontsize(), 2) for t in _texts(fig)})
    FONT_CHECK[name] = (min(sizes), len(sizes))
    assert min(sizes) >= MIN_PT, f"{name}: smallest text {min(sizes)} pt"
    assert len(sizes) <= 3, f"{name}: {len(sizes)} font sizes {sizes}"
    OVERLAPS[name] = overlap_report(fig)
    out = path or FIG
    fig.savefig(out / f"{name}.png", dpi=300)
    fig.savefig(out / f"{name}.pdf")
    plt.close(fig)


def wrap_to(fig, text, width_in, size, weight="normal"):
    """Break text into lines no wider than width_in at the given font size (measured, not estimated)."""
    from matplotlib.font_manager import FontProperties
    rend = fig.canvas.get_renderer()
    prop = FontProperties(size=size, weight=weight)
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if not cur or rend.get_text_width_height_descent(t, prop, ismath=False)[0] / fig.dpi <= width_in:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return "\n".join(lines)


def close(a, b, tol=0.0006):
    assert abs(a - b) <= tol, (a, b)


def md_rows(path, start_pattern):
    """Return the rows (lists of cells) of the first Markdown table after start_pattern."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    i = next(j for j, l in enumerate(lines) if re.search(start_pattern, l))
    while not lines[i].startswith("|"):
        i += 1
    rows = []
    for l in lines[i + 2:]:
        if not l.startswith("|"):
            break
        rows.append([c.strip() for c in l.strip().strip("|").split("|")])
    return rows


def num(s):
    return float(re.sub(r"[^0-9.+-]", "", s.split()[0]))


# ---------------------------------------------------------------- recorded MATR values
# R1 report: "R1 (no IR features) vs pilot" table -> split, method, group, n, pilot cov, R1 cov
r1_tab = pd.DataFrame(md_rows(RES / "r1" / "r1_report.md", r"^## Secondary: R1"),
                      columns=["split", "method", "group", "n", "pilot_cov", "r1_cov", "pilot_w", "r1_w"])
for c in ["n", "pilot_cov", "r1_cov", "pilot_w", "r1_w"]:
    r1_tab[c] = r1_tab[c].astype(float)
lgbm_a = r1_tab[r1_tab.method == "(a) split conformal, LightGBM"]
inr = pd.read_csv(RES / "r1" / "r1_inrange.csv")
inr_a = inr[(inr.model == "lgbm") & (inr.method == "a_split")]
r2s = pd.read_csv(RES / "r2" / "r2_summary.csv")
r3s = pd.read_csv(RES / "r3" / "r3_summary.csv")
r4s = pd.read_csv(RES / "r4" / "r4_summary.csv")
cells = pd.read_csv(RES / "cells.csv")


def matr_mean(summary, method, k):
    """Mean over the four held-out batches (unweighted, as in the R2/R3 gates)."""
    s = summary[(summary.method == method) & (summary.k == k)].set_index("heldout").loc[BATCHES]
    return s


def r4_k5(method):
    """R4 summary rows per held-out batch at k = 5; (v) is k-independent (stored as k = 0)."""
    return matr_mean(r4s, method, 0 if method == "v_weighted" else 5)


# R4 reproduces R3 for the shared methods (paired draws), so R3 and R4 rows sit in one table
for m in ["none", "i_bias", "iii_honest"]:
    a, b = r4_k5(m), matr_mean(r3s, m, 5)
    for c in ["coverage", "width", "winkler"]:
        assert np.allclose(a[c].values, b[c].values, atol=1e-12), (m, c)
_v = r4_k5("v_weighted")
V_SHARE_INF = _v.n_inf.sum() / _v.n_cells.sum()
close(V_SHARE_INF, 0.882)
close(_v.coverage.mean(), 0.959); close(_v.coverage.min(), 0.913)
close(r4_k5("vi_refit").coverage.mean(), 0.821); close(r4_k5("vi_refit").coverage.min(), 0.734)
close(r4_k5("vi_refit_w5").coverage.mean(), 0.828); close(r4_k5("vi_refit_w5").coverage.min(), 0.720)
close(r4_k5("iii_honest").coverage.min(), 0.806)

# ---------------------------------------------------------------- recorded confirmatory values
conf_sum = {d: pd.read_csv(RES / "conf" / d / "summary.csv") for d in CONF}
conf_folds = {d: pd.read_csv(RES / "conf" / d / "folds.csv") for d in CONF}


def conf_k5(d, method):
    s = conf_sum[d]
    return s[(s.method == method) & (s.k == 5)].set_index("group")


# ============================================================ Figure 1: design
def fig1():
    rounds = [
        ("Pilot", "MATR", "Split conformal (a): S1 random,\nS2 batch held out, S3 protocol\ncluster held out",
         "S1 mean cov. 0.87-0.93 AND worst\ngroup < 0.80 in S2 or S3", "PASS",
         "S1 0.903; S2 worst 0.056 (b2);\nS3 worst 0.613 (cluster 4)"),
        ("R1", "MATR", "Drop internal-resistance features;\nevaluate S2 on in-range cells",
         "S1 0.87-0.93 AND some batch\nin-range < 0.80 (n >= 15)", "PASS",
         "S1 0.896; in-range 0.146-0.620\n(all 4 batches)"),
        ("R2", "MATR", "Few-shot recalibration (ii) with\nk labelled cells (in-sample)",
         "Some k <= 5: mean >= 0.85 AND\nno batch < 0.75", "PASS*",
         "k = 3: mean 0.854, min 0.771;\n*not trusted (margin 0.004)"),
        ("R3", "MATR", "Batch-effect conformal (iv);\nhonest recalibration (iii) reported",
         "(iv) some k <= 5: mean >= 0.85 AND\nevery batch >= 0.80", "VOID",
         "Passed by over-covering\n(0.977-0.996) at 1.5-2.3x width;\ngate design flaw"),
        ("Confirmatory", "SNL / Tongji / ZN-coin", "Frozen protocol; (iii) primary,\nleave-one-group-out",
         "(iii), k = 5, per dataset: mean\n0.85-0.95, every group >= 0.80,\nwidth <= 1.3x (a); need 2 of 3\ndatasets, with (a) failing there",
         "FAIL", "Tongji PASS; SNL, ZN-coin FAIL\n(1 of 3; (a) infinite, n_cal < 9)"),
    ]
    # R4 (development data again, after the confirmatory test) and C2 (declared, not run)
    iii, v = r4_k5("iii_honest"), r4_k5("v_weighted")
    vi, viw = r4_k5("vi_refit"), r4_k5("vi_refit_w5")
    rounds += [
        ("R4", "MATR", "Baselines on the R3 draws:\nweighted conformal (v), refit (vi),\nrefit with weight 5 (vi-w)",
         "k = 5: (iii) highest worst-batch\ncov. (finite intervals) AND lowest\nWinkler among mean cov. 0.85-0.95", "HOLDS†",
         f"worst batch: (iii) {iii.coverage.min():.3f}, (vi) {vi.coverage.min():.3f},\n"
         f"(vi-w) {viw.coverage.min():.3f}; (v) infinite for\n{100 * V_SHARE_INF:.0f}% of cells (none finite in b2)"),
        ("C2", "BatteryLife v12", "Second confirmatory test;\nselection: >= 3 groups of >= 20\ncells, download <= 4 GB",
         "Dataset selection rule fixed\nbefore any data were opened", "NOT RUN",
         "Declared, not run: no qualifying\ndataset (at most 2 groups of\n>= 20 cells in 15 datasets)"),
    ]
    # R5 (post hoc, no gate), from the committed R5 outputs
    r5a, r5b, _, r5_first, r5_stay = r5_values()
    rounds += [
        ("R5", "MATR, Tongji,\nsimulation", "Post-hoc analyses, no gate:\ncoverage from the batch offset;\npower of a coverage test",
         "None (post hoc)", "NO GATE",
         f"Offset explains (a)'s coverage (MATR\n|diff| {r5a.loc['MATR'].abs_diff.min():.2f}-{r5a.loc['MATR'].abs_diff.max():.2f}); a coverage test"
         f" needs\n>= {r5_stay} evaluation cells per group"),
    ]
    # R6 and R7 (simulations), from the committed R6/R7 outputs
    r6 = r6_gate()
    r7g, r7s = r7_values()
    p7 = r7s[(r7s.variant == "primary") & (r7s.s == 0.5) & (r7s.k >= 5)]
    iii7, i7 = p7[p7.method == "iii_honest"].mean_cov, p7[p7.method == "i_bias"].mean_cov
    rounds += [
        ("R6", "MATR predictions,\nsimulated labels", "Semi-synthetic simulation: batch\noffset + noise; (a), (i)-(iii)",
         "tau/sigma <= 2, k >= 5: (iii) mean\ncov. 0.87-0.95 AND >= (i), (ii)", "FAIL",
         f"{int(r6.ok.sum())} of {len(r6)} scenarios; over-covers at\ntau/sigma >= 1 (source offsets inflate\n"
         f"the source quantile); below (i) at k = 8"),
        ("R7", "MATR, Tongji,\nsimulation", "Batch-specific spread added;\ndesigned after R6",
         "s = 0: |(iii) - (i)| <= 0.03; p10 gain\nrises with s; s = 0.5: (iii) 0.85-0.95", "PASS",
         f"{int(r7g.ok.sum())} of {len(r7g)} checks; s = 0.5: (iii)\n{iii7.min():.3f}-{iii7.max():.3f}, (i) "
         f"{i7.min():.3f}-{i7.max():.3f}"),
    ]
    assert (v.n_finite[v.index == "b2"] == 0).all()
    phase = {"Pilot": "dev", "R1": "dev", "R2": "dev", "R3": "dev", "Confirmatory": "conf", "R4": "dev", "C2": "conf", "R5": "post",
             "R6": "sim", "R7": "sim"}
    pcol = {"dev": BLUE, "conf": "#00a383", "post": GREY, "sim": PURPLE}
    vcol = {"PASS": GREEN, "PASS*": GOLD, "VOID": GREY, "FAIL": "#d64545", "HOLDS†": GOLD, "NOT RUN": GREY, "NO GATE": GREY}
    # Drawn at print width in inch coordinates; text is re-wrapped (wording unchanged) to fit each column.
    W = print_width("fig1_design")
    FS, FS_SMALL, LS = 7.5, 7, 1.25
    f_ = (W - 0.1) / 6.05  # the column layout was designed for a 6.05 in drawing; scale it to the figure width
    cols = {"round": (0.17 * f_, 0.78 * f_), "what": (1.02 * f_, 1.42 * f_), "gate": (2.52 * f_, 1.52 * f_),
            "verdict": (4.12 * f_, 0.58 * f_), "obs": (4.78 * f_, W - 4.78 * f_ - 0.1)}  # left edge, width (in)
    fig = plt.figure(figsize=(W, 8))
    flat = lambda s: s.replace("\n", " ")
    rows = []
    for name, data, what, gate, verdict, obs in rounds:
        rows.append((name, wrap_to(fig, flat(data).replace(" / ", ", "), cols["round"][1], FS_SMALL),
                     wrap_to(fig, flat(what), cols["what"][1], FS), wrap_to(fig, flat(gate), cols["gate"][1], FS),
                     verdict, wrap_to(fig, flat(obs), cols["obs"][1], FS)))
    line_in = FS * LS / 72
    heights = [max(len(w.split("\n")) for w in (what, gate, obs)) * line_in + 0.16 for _, _, what, gate, _, obs in rows]
    heights = [max(hh, (1 + len(d.split("\n"))) * line_in + 0.18) for hh, (_, d, *_) in zip(heights, rows)]
    gap, head = 0.1, 0.3
    H = sum(heights) + gap * (len(rows) - 1) + head + 0.05
    fig.set_size_inches(W, H)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    for key, lab in [("round", "Round"), ("what", "What changed"), ("gate", "Pre-registered gate"),
                     ("verdict", "Verdict"), ("obs", "Recorded result")]:
        ax.text(cols[key][0], H - head / 2, lab, fontsize=8, fontweight="bold", color=MUTED, va="center")
    ax.add_patch(plt.Rectangle((0.04, H - head + 0.025), W - 0.08, 0.01, color="#9aa5b1", lw=0))  # header rule
    y_top = H - head - 0.02
    tops = []
    for (name, data, what, gate, verdict, obs), hh in zip(rows, heights):
        y = y_top - hh / 2
        tops.append((y_top, y_top - hh))
        ax.add_patch(FancyBboxPatch((0.04, y_top - hh), W - 0.08, hh, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc="white", ec="#9aa5b1", lw=0.7, zorder=1))
        ax.add_patch(plt.Rectangle((0.05, y_top - hh + 0.02), 0.06, hh - 0.04, color=pcol[phase[name]], lw=0, zorder=2))
        ax.text(cols["round"][0], y_top - 0.08, name, fontsize=8, fontweight="bold", color=INK, va="top")
        ax.text(cols["round"][0], y_top - 0.08 - line_in * 1.15, data, fontsize=FS_SMALL, color=MUTED, va="top",
                linespacing=LS)
        for key, txt in [("what", what), ("gate", gate), ("obs", obs)]:
            ax.text(cols[key][0], y, txt, fontsize=FS, color=INK, va="center", linespacing=LS)
        bx, bw = cols["verdict"]
        ax.add_patch(FancyBboxPatch((bx, y - 0.1), bw, 0.2, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=vcol[verdict], ec="none", zorder=2))
        ax.text(bx + bw / 2, y, verdict, fontsize=7, fontweight="bold", color="white", ha="center", va="center",
                zorder=3)
        y_top -= hh + gap
    for (_, b0), (t1, _) in zip(tops[:-1], tops[1:]):
        ax.annotate("", xy=(0.08, t1), xytext=(0.08, b0),
                    arrowprops=dict(arrowstyle="-|>", color="#9aa5b1", lw=0.9, shrinkA=0, shrinkB=0,
                                    mutation_scale=7))
    # every text block stays inside its column
    rend = fig.canvas.get_renderer()
    fig.canvas.draw()
    for t in ax.texts:
        bb = t.get_window_extent(rend).transformed(ax.transData.inverted())
        for key, (x0, wd) in cols.items():
            if abs(bb.x0 - x0) < 1e-6 and key != "verdict" and t.get_fontweight() != "bold":
                assert bb.x1 <= x0 + wd + 0.02, (key, t.get_text()[:30], bb.x1, x0 + wd)
    save(fig, "fig1_design")
    CAPTIONS[1] = (
        "Study design: the pre-registered rounds in the order they were run, with each gate and its verdict. "
        "Blue bars mark development rounds on MATR (169 LFP cells, 4 batches); green bars mark confirmation on "
        "new data, with the protocol or selection rule fixed before any data were opened; the grey bar marks "
        "post-hoc analyses without a gate (R5); purple bars mark the semi-synthetic simulations (R6, R7), which keep "
        "the real MATR predictions and simulate the labels. "
        "*R2 passed by 0.004 and was judged not trusted. The R3 pass was voided by an addendum because the gate "
        "had no upper bound. After R3, MATR was frozen as development data; R4 compared baselines on the same "
        "draws and changed no earlier verdict, and R5 added post-hoc analyses that change no result. "
        "†The R4 claim holds under the pre-registered rule, which computes worst-batch coverage over finite "
        f"intervals only; if infinite intervals count as covering, (v) reaches {v.coverage.min():.3f} and the "
        "claim does not hold. "
        "R6 failed its gate because the simulated source-batch offsets inflate the source quantile and because (iii) "
        "had to reach (i) without a tolerance; R7 was designed after R6, with its gate tolerances fixed from the R6 "
        "values before it ran.")

# ============================================================ R6 and R7 (simulations): Figs. S3, S4 and Table S4
def r6_summary():
    return pd.read_csv(RES / "r6" / "r6_summary.csv")


def r6_gate():
    """The R6 gate, recomputed from the committed summary and checked against the recorded verdict."""
    s = r6_summary()
    m = s[s.variant == "main"].pivot_table(index=["noise", "tau_sigma", "n_eval", "k"], columns="method",
                                           values="mean_cov").reset_index()
    g = m[(m.tau_sigma <= 2) & (m.k >= 5)].copy()
    g["ok"] = (g.iii_honest >= 0.87) & (g.iii_honest <= 0.95) & (g.iii_honest >= g.i_bias) & (g.iii_honest >= g.ii_recal)
    assert len(g) == 48 and int(g.ok.sum()) == 16
    assert "## Gate: **FAIL**" in (RES / "r6" / "r6_report.md").read_text(encoding="utf-8")
    return g


def r7_values():
    g = pd.read_csv(RES / "r7" / "r7_gate.csv")
    assert len(g) == 48 and g.ok.all()
    assert "## Gate (primary variant): **PASS**" in (RES / "r7" / "r7_report.md").read_text(encoding="utf-8")
    return g, pd.read_csv(RES / "r7" / "r7_summary.csv")


def figS3():
    # Same plot as results/r6/fig_r6_iii_coverage_vs_k (src/r6.py), redrawn from the committed CSV at print size.
    s = r6_summary()
    d = s[(s.variant == "main") & (s.method == "iii_honest")]
    ratios, ks = [0, 0.5, 1, 2, 3], [2, 3, 5, 8, 15]
    g = r6_gate()
    sigma = 0.0682
    log = (RES / "r6" / "run_log.txt").read_text(encoding="utf-8")
    msig = re.search(r"sigma = ([\d.]+) .*tau_MATR/sigma = ([\d.]+)", log)
    close(float(msig.group(1)), sigma, 1e-4)
    matr_ratio = float(msig.group(2))
    fig, axes = plt.subplots(2, 3, figsize=(print_width("figS3_r6_coverage_vs_k"), 4.4), sharey=True)
    styles = {("Normal", 40): ("#2a6fbb", "-", "o"), ("Normal", 15): ("#2a6fbb", "--", "o"),
              ("t3", 40): ("#c0392b", "-", "s"), ("t3", 15): ("#c0392b", "--", "s")}
    lo = min(0.80, float(d.mean_cov.min()) - 0.01)
    for ax, ratio in zip(axes.flat, ratios):
        ax.axhspan(0.87, 0.95, color="#2ca02c", alpha=0.12, lw=0)
        ax.axhline(0.90, color="0.5", lw=0.7, ls=":")
        for (noise, ne), (col, ls, mk) in styles.items():
            x = d[(d.tau_sigma == ratio) & (d.noise == noise) & (d.n_eval == ne)].sort_values("k")
            ax.plot(x.k, x.mean_cov, color=col, ls=ls, marker=mk, ms=3, lw=1.0,
                    label=f"{'normal' if noise == 'Normal' else 't3'} noise, n_eval = {ne}")
        ax.set_xscale("log"); ax.set_xticks(ks); ax.set_xticklabels(ks); ax.minorticks_off()
        ax.set_title(f"τ/σ = {ratio:g}")
        ax.set_ylim(lo, 1.0)
        ax.set_xlabel("k (labelled cells)")
    for ax in axes[:, 0]:
        ax.set_ylabel("(iii) mean coverage")
    leg = axes.flat[5]
    leg.axis("off")
    h, l = axes.flat[0].get_legend_handles_labels()
    h.append(plt.Rectangle((0, 0), 1, 1, color="#2ca02c", alpha=0.12, lw=0)); l.append("gate band 0.87-0.95")
    leg.legend(h, l, loc="center")
    axes[0, 2].tick_params(labelleft=True)
    fig.tight_layout()
    save(fig, "figS3_r6_coverage_vs_k")
    w = s[(s.variant == "main") & (s.method == "iii_honest") & (s.tau_sigma.isin([1, 2])) & (s.k >= 5)]
    CAPTIONS[9] = (
        "Mean coverage of honest recalibration (iii) against the number of labelled cells k in the R6 semi-synthetic "
        "simulation, one panel per ratio of batch-offset SD to noise SD (τ/σ). "
        "The real MATR LightGBM predictions are kept and the labels replaced by prediction + batch offset + noise, "
        "with offsets drawn from N(0, τ²) for the virtual held-out batch and for each of the three source batches, "
        f"σ = {sigma:.3f} log10 units (the within-batch spread of the MATR calibration residuals; MATR itself lies at "
        f"τ/σ ≈ {matr_ratio:.2f}), normal or t3 noise and 2,000 virtual held-out batches per scenario. Shaded: the "
        "pre-registered band 0.87–0.95; dotted line: 0.90. "
        "The pre-registered gate, which required for τ/σ ≤ 2 and k ≥ 5 a mean coverage of (iii) within the band and at "
        f"least that of (i) and (ii), failed: {int(g.ok.sum())} of {len(g)} scenarios met it. (iii) over-covers at "
        f"τ/σ ≥ 1 ({w.mean_cov.min():.2f}–{w.mean_cov.max():.2f}) because the simulated source-batch offsets inflate "
        "the source quantile, and at k = 8 it falls slightly below (i), because the conformal rank then selects a "
        "lower quantile level of the pooled scores.")


def table_r6():
    s = r6_summary()
    s = s[(s.n_eval == 40) & (s.noise == "Normal") & s.tau_sigma.isin([0, 0.5, 1, 2]) & s.k.isin([5, 8])]
    p = s.pivot_table(index=["variant", "tau_sigma", "k"], columns="method", values=["mean_cov", "p10_cov"])
    # checks against the values quoted in the R6 report and the manuscript
    close(p.loc[("main", 0, 5), ("mean_cov", "iii_honest")], 0.899)
    close(p.loc[("main", 1, 8), ("mean_cov", "iii_honest")], 0.951)
    close(p.loc[("src_offsets_0", 1, 5), ("mean_cov", "iii_honest")], 0.899)
    R = []
    for var, lab in (("main", "Random (gate)"), ("src_offsets_0", "None")):
        for t in (0, 0.5, 1, 2):
            for k in (5, 8):
                x = p.loc[(var, t, k)]
                R.append([lab, f"{t:g}", k, f"{x['mean_cov', 'i_bias']:.3f}", f"{x['mean_cov', 'ii_recal']:.3f}",
                          f"{x['mean_cov', 'iii_honest']:.3f}", f"{x['p10_cov', 'iii_honest']:.3f}"])
    df = pd.DataFrame(R, columns=["Source offsets", "τ/σ", "k", "(i)", "(ii)", "(iii)", "(iii) p10"])
    head = "\n".join([r" & & & \multicolumn{3}{c}{Mean coverage} & \\", r"\cmidrule(lr){4-6}",
                      r"Source offsets & $\tau/\sigma$ & $k$ & (i) & (ii) & (iii) & (iii) p10 \\"])
    body = []
    for i, r in enumerate(df.itertuples(index=False)):
        if i == 8:
            body.append(r"\midrule")
        body.append(" & ".join(tcell(v) if j else (tcell(v) if i % 8 == 0 else "") for j, v in enumerate(r)) + r" \\")
    write_table("tabS4_r6_summary", df, "R6 semi-synthetic simulation at k = 5 and k = 8: mean coverage of bias "
                "correction (i), in-sample recalibration (ii) and honest recalibration (iii), and the 10th percentile "
                "of coverage of (iii) across virtual held-out batches.",
                "Normal noise, 40 evaluation cells per virtual held-out batch, 2,000 virtual batches per row; τ/σ: "
                "ratio of batch-offset SD to within-batch noise SD (σ = 0.068 log10). Random (gate): the three source "
                "batches also carry offsets drawn from N(0, τ²), the pre-registered model on which the gate failed. "
                "None: source batches without offsets (secondary variant, not used for the gate); (i)-(iii) then do not "
                "depend on τ/σ. p10: 10th percentile of coverage across virtual batches.",
                cols=[("L", 1.6), ("R", 0.6), ("R", 0.4), ("R", 1), ("R", 1), ("R", 1), ("R", 1)], head=head, body=body)


def figS4():
    # Same content as results/r7/fig_r7_p10_gain_vs_s (src/r7.py), redrawn from the committed CSV at print size.
    g, B = r7_values()
    ks, svals = [3, 5, 8, 15], [0, 0.25, 0.5]
    fig, axes = plt.subplots(1, 4, figsize=(print_width("figS4_r7_p10_gain_vs_s"), 2.9), sharey=True)
    for ax, k in zip(axes, ks):
        ax.axhline(0, color="0.6", lw=0.7)
        for noise, col, mk in (("Normal", "#2a6fbb", "o"), ("t3", "#c0392b", "s")):
            nl = "normal" if noise == "Normal" else "t3"
            for variant, ratios in (("primary", [1]), ("secondary", [0, 1, 2])):
                for ratio in ratios:
                    x = B[(B.variant == variant) & (B.noise == noise) & (B.k == k) & (B.tau_sigma == ratio)]
                    x = x.pivot(index="s", columns="method", values="p10_cov")
                    if variant == "primary":
                        # the primary variant does not depend on tau/sigma: check, then draw once
                        for r2 in (0, 2):
                            y2 = B[(B.variant == variant) & (B.noise == noise) & (B.k == k) & (B.tau_sigma == r2)]
                            y2 = y2.pivot(index="s", columns="method", values="p10_cov")
                            cc = ["i_bias", "ii_recal", "iii_honest"]
                            assert np.allclose(y2[cc].values, x[cc].values, atol=1e-12)
                    lab = (f"{nl}, primary" if variant == "primary" else
                           (f"{nl}, random source offsets" if ratio == 0 else None))
                    ax.plot(x.index, x.iii_honest - x.i_bias, color=col, ls="-" if variant == "primary" else "--",
                            marker=mk if variant == "primary" else None, ms=3.5,
                            lw=1.3 if variant == "primary" else 0.8, alpha=1 if variant == "primary" else 0.6, label=lab)
        ax.set_title(f"k = {k}"); ax.set_xticks(svals); ax.set_xticklabels(["0", "0.25", "0.5"])
        ax.set_xlabel("Spread variability s")
    axes[0].set_ylabel("Gain in p10 coverage, (iii) − (i)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    save(fig, "figS4_r7_p10_gain_vs_s")
    p = B[(B.variant == "primary") & (B.s == 0.5) & (B.k >= 5)]
    iii, i_ = p[p.method == "iii_honest"].mean_cov, p[p.method == "i_bias"].mean_cov
    c1 = g[g.condition == 1].value.abs().max()
    k5 = B[(B.variant == "primary") & (B.noise == "Normal") & (B.k == 5) & (B.tau_sigma == 1)].pivot(
        index="s", columns="method", values="p10_cov")
    gain5 = (k5.iii_honest - k5.i_bias).values
    close(gain5[1], 0.05); close(gain5[2], 0.10)
    CAPTIONS[10] = (
        "Gain of honest recalibration (iii) over bias correction (i) in the 10th percentile of coverage across 2,000 "
        "virtual held-out batches, against the variability of batch spread s, in the R7 simulation (one panel per "
        "number of labelled cells k; 40 evaluation cells). "
        "Each batch has its own noise SD σ·exp(s·z), z ~ N(0, 1), on top of the R6 offset model. Solid lines: primary "
        "variant, source batches without offsets (identical for every τ/σ); dashed lines: random source offsets as "
        "in R6, τ/σ = 0, 1 and 2. "
        "R7 was designed after R6, and its gate tolerances were fixed from the R6 values before it ran (at s = 0, "
        "|(iii) − (i)| ≤ 0.03 in mean coverage; a gain that does not fall and rises overall from s = 0 to 0.5). "
        f"The pre-registered gate (primary variant) passed, {int(g.ok.sum())} of {len(g)} checks: at s = 0 the "
        f"largest difference was {c1:.3f}; at s = 0.5, (iii) had mean coverage {iii.min():.3f}–{iii.max():.3f} "
        f"against {i_.min():.3f}–{i_.max():.3f} for (i), for k ≥ 5.")


# ============================================================ R5 (post hoc): Figures 7 and 8
def r5_values():
    a = pd.read_csv(RES / "r5" / "r5_partA_offset_coverage.csv")
    sm = pd.read_csv(RES / "r5" / "r5_partA_summary.csv").set_index("dataset")
    b = pd.read_csv(RES / "r5" / "r5_partB_power.csv")
    ok = b["both_below_0.10"].values
    first = int(b.n_eval[ok].min())
    stay = int(next(n for i, n in enumerate(b.n_eval) if ok[i:].all()))
    return sm, b, a, first, stay


def fig7():
    sm, _, a, _, _ = r5_values()
    m = sm.loc["MATR"].set_index("group")
    for g, pr, ob in [("b1", 0.506, 0.600), ("b2", 0.231, 0.146), ("b3", 0.537, 0.620), ("b4", 0.658, 0.600)]:
        close(m.loc[g, "predicted"], pr); close(m.loc[g, "observed"], ob)
    t = sm.loc["Tongji"].set_index("group")
    close(t.loc["Tongji1", "predicted"], 0.909); close(t.loc["Tongji1", "observed"], 0.759)
    r = {d: np.corrcoef(a[a.dataset == d].predicted, a[a.dataset == d].observed)[0, 1] for d in ("MATR", "Tongji")}
    close(r["MATR"], 0.904); close(r["Tongji"], 0.944)
    # Same plot as results/r5/fig_r5_offset_coverage (src/r5.py, part_a), redrawn from the committed
    # CSVs at print size so that its text meets the minimum printed size.
    s = sm.reset_index()
    fig, ax = plt.subplots(figsize=(print_width("fig7_offset_coverage"), 3.4))
    ax.plot([0, 1], [0, 1], color="0.5", lw=0.8, ls="--", zorder=0)
    ax.axhline(0.9, color="0.85", lw=0.8, zorder=0)
    for ds, col, mk in (("MATR", "#2a6fbb", "o"), ("Tongji", "#00a383", "s")):
        sa, ss = a[a.dataset == ds], s[s.dataset == ds]
        ax.scatter(sa.predicted, sa.observed, s=14, color=col, alpha=0.35, marker=mk, lw=0)
        ax.scatter(ss.predicted, ss.observed, s=46, color=col, marker=mk, edgecolor="k", lw=0.6, label=ds)
    ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02)
    ax.set_xlabel("Coverage predicted from the offset")
    ax.set_ylabel("Observed coverage of (a)")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.86))
    fig.tight_layout()
    ax.text(0.98, 0.03, f"r = {r['MATR']:.2f} (MATR), {r['Tongji']:.2f} (Tongji)", transform=ax.transAxes,
            ha="right", va="bottom")
    ring = [(6, -6), (-6, -6), (6, 6), (-6, 6), (0, -9), (0, 9), (10, 0), (-10, 0), (12, -12), (-12, -12),
            (12, 12), (-12, 12), (16, -4), (-16, -4), (8, -18), (-8, -18), (20, 8), (-20, 8)]
    for rr in s.sort_values("group").itertuples():  # labels clear of every marker
        place(fig, ax, (rr.predicted, rr.observed), rr.group, ring, arrow=True)
    save(fig, "fig7_offset_coverage")
    CAPTIONS[7] = (
        "Coverage of uncorrected split-conformal intervals (a) predicted from the batch offset, against the "
        "observed coverage, for the four held-out MATR batches and the three Tongji groups. "
        "Predicted coverage is the share of the source calibration residuals, centred within each source batch "
        "or group and shifted by the held-out group's mean offset, that falls within the conformal half-width. "
        "Large markers are means over five seeds; small markers are single seeds; the dashed line is the identity "
        "and the grey line the 0.90 target. "
        "This is a post-hoc decomposition (R5), not an out-of-sample prediction: the offset is measured on the "
        f"same cells whose coverage is observed. Correlation over seed runs: r = {r['MATR']:.2f} (MATR), "
        f"{r['Tongji']:.2f} (Tongji).")


def fig8():
    _, b, _, first, stay = r5_values()
    assert (first, stay) == (25, 35), (first, stay)
    # Same plot as results/r5/fig_r5_power (src/r5.py, part_b), redrawn from the committed CSV at print size.
    import ast
    src = (ROOT / "src" / "r5.py").read_text(encoding="utf-8")
    ref_points = ast.literal_eval(re.search(r"^REF_POINTS = (\[.*?\])\n", src, re.S | re.M).group(1))
    fig, ax = plt.subplots(figsize=(print_width("fig8_power"), 3.0))
    ax.plot(b.n_eval, b.false_fail_sim, color="#c0392b", lw=1.4, label="False failure: true 0.90, obs. < 0.80")
    ax.plot(b.n_eval, b.false_pass_sim, color="#2a6fbb", lw=1.4, label="False pass: true 0.75, obs. ≥ 0.85")
    ax.axhline(0.10, color="0.4", lw=0.8, ls="--")
    ax.axvline(stay, color="0.4", lw=0.8, ls=":")
    groups = {"MATR": [p for p in ref_points if p[0].startswith("MATR")],
              "C1": [p for p in ref_points if not p[0].startswith(("MATR", "MICH"))],
              "MICH": [p for p in ref_points if p[0].startswith("MICH")]}
    for (gname, pts), col, yv in zip(groups.items(), ("#2a6fbb", "#00a383", "#e08e0b"), (-0.05, -0.09, -0.13)):
        xs = [p[1] for p in pts]
        ax.scatter(xs, [yv] * len(xs), color=col, s=22, marker="|", lw=2, clip_on=False)
        ax.text(61.5, yv, gname, va="center", color=col)
    ax.set_xlim(3.5, 61); ax.set_ylim(-0.15, 0.75); ax.set_yticks(np.arange(0, 0.75, 0.1))
    ax.set_xlabel("Evaluation cells in the held-out group (k = 5 labelled cells removed)")
    ax.set_ylabel("Error rate")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.0), borderaxespad=0.2)
    fig.tight_layout()
    save(fig, "fig8_power")
    CAPTIONS[8] = (
        "Error rates of a per-group coverage test against the number of evaluation cells in the held-out group, "
        "under a binomial model. "
        "False failure: a method with true coverage 0.90 is observed below 0.80; false pass: a method with true "
        "coverage 0.75 is observed at or above 0.85; 10,000 simulated replicates per group size, with k = 5 "
        "labelled cells removed from each group. "
        f"Both rates first fall below 0.10 (dashed line) at {first} evaluation cells and stay below it from {stay} "
        "(dotted line). Ticks below the axis mark the evaluation-group sizes of the MATR batches, the groups of the "
        "first confirmatory test (C1) and MICH (at most 15). "
        "The model ignores variation from the calibration draw, so the real error rates are higher and these "
        "thresholds are optimistic. Post-hoc analysis (R5).")


# ============================================================ Figure 2: coverage by split
def fig2():
    s1 = lgbm_a[lgbm_a.split == "S1"]
    s1 = s1[s1.group.str.startswith("batch:")]
    s3 = lgbm_a[(lgbm_a.split == "S3") & lgbm_a.group.str.startswith("heldout:")]
    s2 = inr_a[inr_a.subset == "in_range"].set_index("heldout_batch").loc[BATCHES]
    s1_pool = lgbm_a[(lgbm_a.split == "S1") & (lgbm_a.group == "pooled:all")].r1_cov.iloc[0]
    close(s1_pool, 0.896)
    close(s2.loc["b2", "coverage"], 0.146)
    # S1 coverage of protocol cluster 4 (recorded per-cluster S1 tables, pilot and R1)
    s1_cl4 = {}
    for tag, path in [("pilot", RES / "gate_and_tables.md"), ("R1", RES / "r1" / "gate_and_tables.md")]:
        row = [r for r in md_rows(path, r"^\| group type \| group \| model") if r[:4] == ["pcluster", "cluster4", "lgbm", "a_split"]]
        s1_cl4[tag] = float(row[0][5])
    close(s1_cl4["pilot"], 0.603)
    s3_pilot_cl4 = s3[s3.group == "heldout:cluster4"].pilot_cov.iloc[0]
    close(s3_pilot_cl4, 0.613)
    panels = [
        ("S1: random split", [g.split(":")[1] for g in s1.group], s1.r1_cov.values,
         [f"{v:.1f}/run" for v in s1.n.values]),
        ("S2: batch held out (in-range)", BATCHES, s2.coverage.values,
         [f"{int(v)}" for v in s2.n_cells.values]),
        ("S3: protocol cluster held out", [g.split(":")[1].replace("cluster", "cl. ") + ("†" if g == "heldout:cluster4" else "") for g in s3.group],
         s3.r1_cov.values, [f"{int(v)}" for v in s3.n.values]),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(print_width("fig2_coverage_by_split"), 2.9), sharey=True,
                             gridspec_kw={"width_ratios": [5, 4, 5]})
    for ax, (title, labels, cov, ns) in zip(axes, panels):
        x = np.arange(len(labels))
        for xi, c in zip(x, cov):  # every bar is method (a); hatching marks coverage below 0.80
            ax.bar(xi, c, color=BLUE, width=0.62, zorder=2, hatch="////" if c < 0.80 else None,
                   edgecolor="white" if c < 0.80 else "none", lw=0)
        ax.axhline(0.90, color=INK, ls="--", lw=0.9, zorder=3, label="0.90 target")
        ax.set_xticks(x, [f"{l}\n{n}" for l, n in zip(labels, ns)])
        ax.set_title(title, loc="left")
        ax.set_ylim(0, 1.1); ax.grid(axis="y", color="#e6e6e6", lw=0.6, zorder=0)
    axes[0].set_ylabel("Coverage of 90% interval")
    fig.tight_layout()
    for ax, (title, labels, cov, ns) in zip(axes, panels):
        for xi, c in zip(np.arange(len(labels)), cov):
            # above the bar top; inside the bar top (white) if that would touch the 0.90 line
            t = ax.text(xi, c + 0.015, f"{c:.2f}", ha="center", va="bottom", color=INK, zorder=4)
            fig.canvas.draw()
            if text_conflicts(fig, t):
                t.remove()
                ax.text(xi, c - 0.015, f"{c:.2f}", ha="center", va="top", color="white", zorder=4, gid="inbar")
    save(fig, "fig2_coverage_by_split")
    CAPTIONS[2] = (
        "Coverage of split-conformal 90% intervals (a) with LightGBM on MATR under a random split (S1), with a "
        "batch held out (S2, in-range cells) and with a protocol cluster held out (S3). "
        "All three panels use R1 features (internal resistance removed); the pilot gate used pilot features "
        f"(S3 cluster 4: {s3_pilot_cl4:.3f}). Under each bar: number of cells (S1: test cells per run). "
        "S1 and S3 coverage is cell-weighted over runs. Dashed line, 0.90 target; hatched bars, below 0.80. "
        f"†Cluster 4 is under-covered also in S1 ({s1_cl4['pilot']:.3f} pilot; {s1_cl4['R1']:.3f} R1), so its "
        "S3 shortfall is not only a hold-out effect.")


# ============================================================ Figure 3: miscentring
def fig3():
    from matplotlib.lines import Line2D
    pcr = pd.read_csv(RES / "r1" / "per_cell_runs.csv")
    d = pcr[(pcr.split == "S2") & (pcr.model == "lgbm") & (pcr.method == "a_split") & (pcr.seed == 0)].copy()
    d = d.merge(cells[["cell_id", "cycle_life"]], on="cell_id")
    fig, axes = plt.subplots(1, 4, figsize=(print_width("fig3_miscentring"), 2.15), sharex=True, sharey=True)
    lo_lim, hi_lim = 2.05, 3.45
    OUT = "#9a9a9a"
    for ax, b in zip(axes, BATCHES):
        g = d[d.instance == b].sort_values("y")
        rr = inr_a[(inr_a.heldout_batch == b) & (inr_a.subset == "in_range")].iloc[0]
        inside = (g.cycle_life >= rr.train_life_min) & (g.cycle_life <= rr.train_life_max)
        assert inside.sum() == rr.n_cells, (b, inside.sum(), rr.n_cells)
        pred = (g.lo + g.hi) / 2
        cov = (g.y >= g.lo) & (g.y <= g.hi)
        assert (cov == g.covered).all()
        for m, col in [(inside, BLUE), (~inside, OUT)]:
            ax.errorbar(g.y[m], pred[m], yerr=[pred[m] - g.lo[m], g.hi[m] - pred[m]], fmt="none",
                        ecolor=col, alpha=0.45, lw=0.7, zorder=2)
        for m, mk, sz in [(cov, "o", 9), (~cov, "^", 12)]:  # covered: circle; missed: triangle
            ax.scatter(g.y[m & inside], pred[m & inside], s=sz, marker=mk, color=BLUE, zorder=3, lw=0)
            ax.scatter(g.y[m & ~inside], pred[m & ~inside], s=sz + 3, marker=mk, facecolor="white", edgecolor=OUT,
                       lw=0.8, zorder=3)
        ax.plot([lo_lim, hi_lim], [lo_lim, hi_lim], color=INK, lw=0.8, zorder=1, label="identity")
        ax.set_title(f"{b} held out", loc="left")
        ax.set_xlim(lo_lim, hi_lim); ax.set_ylim(lo_lim, hi_lim); ax.set_aspect("equal")
        ax.grid(color="#eeeeee", lw=0.5, zorder=0)
        ax.set_xlabel(r"True $\mathrm{log}_{10}$ cycle life")
    axes[0].set_ylabel(r"Predicted $\mathrm{log}_{10}$ cycle life")
    fig.tight_layout()
    for ax, b in zip(axes, BATCHES):
        rr = inr_a[(inr_a.heldout_batch == b) & (inr_a.subset == "in_range")].iloc[0]
        t = ax.text(0.97, 0.04, f"In-range cov. {rr.coverage:.3f}\nSigned err. " +
                    f"{rr.mean_signed_err_log10:+.3f}".replace("-", "−"),
                    transform=ax.transAxes, va="bottom", ha="right", color=INK)
    key = [Line2D([], [], ls="none", marker="o", ms=3.4, color=BLUE, label="covered"),
           Line2D([], [], ls="none", marker="^", ms=3.8, color=BLUE, label="missed"),
           (Line2D([], [], ls="none", marker="o", ms=3.6, mfc="white", mec=OUT, mew=0.8),
            Line2D([], [], ls="none", marker="^", ms=3.8, mfc="white", mec=OUT, mew=0.8))]
    key_labels = ["covered", "missed", "outside range"]
    from matplotlib.legend_handler import HandlerTuple
    axes[0].legend(key, key_labels, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.1)},
                   loc="upper left", handletextpad=0.2, borderaxespad=0.3, labelspacing=0.25,
                   borderpad=0.2, frameon=False)
    save(fig, "fig3_miscentring")
    CAPTIONS[3] = (
        "Predicted against true log10 cycle life for each held-out MATR batch, with split-conformal 90% "
        "intervals (a). LightGBM, R1 features; intervals from model seed 0. Filled circles, covered cells; filled "
        "triangles, missed cells; grey open markers, cells outside the training range; the line is the identity. "
        "The in-range coverage and signed error (interval centre minus truth) printed in each panel are over 5 seeds.")


# ============================================================ Figure 4: coverage vs k (MATR)
def fig4():
    methods = ["i_bias", "ii_recal", "iii_honest", "iv_batch"]
    ks = sorted(r3s.k.unique())
    fig, axes = plt.subplots(1, 5, figsize=(print_width("fig4_coverage_vs_k"), 2.5), sharey=True)
    for ax, panel in zip(axes, ["mean"] + BATCHES):
        ax.axhspan(0.85, 0.95, color="#e3e8ef", zorder=0)
        ax.axhline(0.90, color=INK, ls="--", lw=0.7, zorder=1, label="0.90")
        for j, m in enumerate(methods):
            lab, col, mk = METHOD_STYLE[m]
            avail = set(r3s[r3s.method == m].k)  # (iii) is undefined at k = 1 (leave-one-out needs k >= 2)
            if panel == "mean":
                yv = [matr_mean(r3s, m, k).coverage.mean() if k in avail else np.nan for k in ks]
            else:
                yv = [r3s[(r3s.method == m) & (r3s.k == k) & (r3s.heldout == panel)].coverage.iloc[0]
                      if k in avail else np.nan for k in ks]
            xv = np.arange(len(ks)) + (j - 1.5) * 0.06
            ax.plot(xv, yv, color=col, marker=mk, ms=3.6, lw=1.2, label=lab, zorder=3)
        ax.set_xticks(range(len(ks)), ks)
        ax.set_title("Mean of 4 batches" if panel == "mean" else f"{panel} held out", loc="left")
        ax.set_xlabel("k")
        ax.set_ylim(0.68, 1.01)
    close(matr_mean(r3s, "iii_honest", 5).coverage.mean(), 0.887)
    close(matr_mean(r2s, "ii_recal", 3).coverage.mean(), 0.854)
    none_means = [matr_mean(r3s, "none", k).coverage.mean() for k in ks]
    assert all(round(v, 2) == 0.49 for v in none_means), none_means
    axes[0].set_ylabel("In-range coverage")
    h, l = axes[0].get_legend_handles_labels()
    h, l = h[1:], l[1:]  # methods only
    fig.legend(h, l, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save(fig, "fig4_coverage_vs_k")
    CAPTIONS[4] = (
        "In-range coverage of the corrected intervals on MATR against the number k of labelled cells from the "
        "held-out batch. 100 runs per point; (iii) needs k ≥ 2. Shaded band, 0.85–0.95; dashed line, 0.90. "
        "The uncorrected intervals (a) have mean coverage 0.49 at every k, below the plotted range.")


# ============================================================ Figure 5: coverage vs width (k = 5)
def fig5():
    methods = ["none", "i_bias", "ii_recal", "iii_honest", "iv_batch", "vi_refit"]
    fig, ax = plt.subplots(figsize=(print_width("fig5_coverage_vs_width"), 3.0))
    ax.axvspan(0.85, 0.95, color="#e3e8ef", zorder=0)
    ax.axvline(0.90, color=INK, ls="--", lw=0.7, label="0.90")
    pts = {}
    for m in methods:
        s = r4_k5(m) if m == "vi_refit" else matr_mean(r3s, m, 5)
        lab, col, mk = METHOD_STYLE[m]
        cx, wy = s.coverage.mean(), s.width.mean()
        pts[m] = (cx, wy)
        if m == "vi_refit":  # (vi) refit (R4): hollow black marker
            ax.scatter(cx, wy, marker=mk, s=40, facecolor="white", edgecolor="black", lw=0.9, zorder=4)
        else:
            ax.scatter(cx, wy, color=col, marker=mk, s=40, zorder=3, edgecolor="white", lw=0.6)
    close(matr_mean(r3s, "iii_honest", 5).width.mean(), 0.237, 0.001)
    close(pts["vi_refit"][0], 0.821)
    ax.set_xlabel("Mean in-range coverage (4 held-out batches)")
    ax.set_ylabel(r"Mean interval width ($\log_{10}$)")
    ax.set_xlim(0.40, 1.03); ax.set_ylim(0.17, 0.40)
    ax.grid(color="#eeeeee", lw=0.5, zorder=0)
    ax.set_title("MATR, k = 5 labelled cells", loc="left")
    fig.tight_layout()
    short = {"none": "(a) no correction", "i_bias": "(i) bias corr.", "ii_recal": "(ii) in-sample recal.",
             "iii_honest": "(iii) honest recal.", "iv_batch": "(iv) batch-effect conformal", "vi_refit": "(vi) refit"}
    cand = {"none": [(0, 7), (0, -7)],
            "iv_batch": [(-6, 0), (0, -7)],
            "iii_honest": [(-1, 34), (-1, 30), (-1, 38)],
            "ii_recal": [(-28, 16), (-30, 12), (-26, 20)],
            "i_bias": [(-6, -14), (0, -12), (-4, -18), (6, -16)],
            "vi_refit": [(-14, 8), (-12, 14), (-18, 0), (-10, -10)]}
    for m in ["none", "iv_batch", "iii_honest", "ii_recal", "i_bias", "vi_refit"]:
        place(fig, ax, pts[m], short[m], cand[m], arrow=m in ("iii_honest", "ii_recal", "i_bias", "vi_refit"))
    save(fig, "fig5_coverage_vs_width")
    CAPTIONS[5] = (
        "Mean in-range coverage against mean interval width for each method on MATR with k = 5 labelled cells. "
        "Means over the four held-out batches. Shaded band, 0.85–0.95; dashed line, 0.90. The hollow black marker is "
        "refitting the model with the five labelled cells, (vi), from the R4 comparison; weighted split conformal (v) "
        "is not shown because most of its intervals are infinite. Coverage and width of each method are in "
        "Table\u00a03 of the main paper.")


# ============================================================ Figure 6: confirmatory
def fig6():
    fig, axes = plt.subplots(1, 3, figsize=(print_width("fig6_confirmatory"), 2.9), sharey=True,
                             gridspec_kw={"width_ratios": [2, 3, 3]})
    bars_drawn = []
    for ax, d in zip(axes, CONF):
        a, h = conf_k5(d, "a_none"), conf_k5(d, "iii_honest")
        groups = list(h.index)
        x = np.arange(len(groups))
        for off, s, col in [(-0.18, a, BLUE), (0.18, h, GREEN)]:
            for xi, g in zip(x, groups):
                r = s.loc[g]
                if r.n_inf == 100:  # infinite in every run: no coverage bar, explicit marker
                    ax.text(xi + off, 0.01, "∞", ha="center", va="bottom", fontsize=11, color=col, fontweight="bold")
                else:
                    assert r.n_inf == 0
                    small = r.n_eval < 10
                    ax.bar(xi + off, r.coverage, width=0.34, color=col, alpha=0.45 if small else 1.0,
                           hatch="////" if small else None, edgecolor=col if small else "none", lw=0.6, zorder=2)
                    bars_drawn.append((ax, xi + off, r.coverage, small))
        ax.axhline(0.90, color=INK, ls="--", lw=0.8, zorder=3, label="0.90")
        ax.axhline(0.80, color=INK, ls=":", lw=0.8, zorder=3, label="0.80")
        lab = lambda g: g.replace("25C", "25 °C").replace("35C", "35 °C")
        ax.set_xticks(x, [f"{lab(g)}\nn = {int(h.loc[g, 'n_eval'])}" for g in groups])
        ax.set_ylim(0, 1.17); ax.set_xlim(-0.55, len(groups) - 0.45)
        ax.set_title(d, loc="left")
        ax.grid(axis="y", color="#eeeeee", lw=0.5, zorder=0)
    close(conf_k5("Tongji", "iii_honest").coverage.mean(), 0.930)
    axes[0].set_ylabel("In-range coverage, k = 5")
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    handles = [Patch(color=BLUE, label="(a) no correction"), Patch(color=GREEN, label="(iii) honest recal. [primary]"),
               Patch(fc="#bbbbbb", ec=GREY, hatch="////", lw=0.6, label="n < 10 evaluation cells"),
               Line2D([], [], ls="none", marker="$\\infty$", ms=7, color=INK,
                      label="interval infinite, no bar (calibration n < 9)")]
    fig.legend(handles=handles, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    # value labels: above the bar top; else inside the top of a solid bar (white); else above the 0.90 line,
    # raised until clear of the other labels
    for ax, xb, c, small in bars_drawn:
        lbl = f"{c:.2f}"
        for dy in (0.012, 0.006):
            t = ax.text(xb, c + dy, lbl, ha="center", va="bottom", zorder=4)
            fig.canvas.draw()
            if not text_conflicts(fig, t):
                break
            t.remove()
        else:
            t = None
        if t is not None:
            print("  fig6 label", lbl, "above bar")
            continue
        if c > 0.2:
            t = ax.text(xb, c - 0.012, lbl, ha="center", va="top", color="white", zorder=4, gid="inbar")
            fig.canvas.draw()
            if not text_conflicts(fig, t):
                print("  fig6 label", lbl, "inside bar")
                continue
            t.remove()
        print("  fig6 label", lbl, "above the 0.90 line")
        for y in np.arange(max(c, 0.90) + 0.015, 1.17, 0.01):
            t = ax.text(xb, y, lbl, ha="center", va="bottom", zorder=4)
            fig.canvas.draw()
            if not text_conflicts(fig, t):
                break
            t.remove()
        else:
            raise AssertionError(f"no free position for the {lbl} label")
    save(fig, "fig6_confirmatory")
    CAPTIONS[6] = (
        "In-range coverage of uncorrected (a) and honest-recalibrated (iii) intervals at k = 5 for each held-out "
        "group of the three confirmation datasets. n, evaluation cells per run. Dashed line, 0.90; dotted line, "
        "0.80. Hatched, lighter bars: groups with fewer than 10 evaluation cells, where one cell moves coverage "
        "by more than 0.10; ∞, interval infinite in all 100 runs, so no bar is drawn. SNL 15 °C was not evaluable "
        "(4 in-range cells).")


# ============================================================ graphical abstract (separate upload file)
def graphical_abstract():
    s1 = lgbm_a[(lgbm_a.split == "S1") & lgbm_a.group.str.startswith("batch:")].copy()
    s1["b"] = s1.group.str.split(":").str[1]
    s1 = s1.set_index("b").loc[BATCHES]
    s2 = inr_a[inr_a.subset == "in_range"].set_index("heldout_batch").loc[BATCHES]
    close(s2.loc["b2", "coverage"], 0.146)
    ks = sorted(r3s.k.unique())
    W, H = 5.5, 2.6
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, H), gridspec_kw={"width_ratios": [1, 1.1]})
    x = np.arange(4)
    a1.bar(x - 0.19, s1.r1_cov.values, width=0.36, color=BLUE, alpha=0.35, lw=0, zorder=2, label="Random split")
    a1.bar(x + 0.19, s2.coverage.values, width=0.36, color=BLUE, lw=0, zorder=2, label="Batch held out")
    a1.axhline(0.90, color=INK, ls="--", lw=0.8, zorder=3, label="0.90")
    a1.set_xticks(x, BATCHES); a1.set_ylim(0, 1.2); a1.set_yticks(np.arange(0, 1.01, 0.2))
    a1.set_ylabel("In-range coverage")
    a1.set_title("New batch: coverage collapses", loc="left")
    h1, l1 = a1.get_legend_handles_labels()
    keep = [i for i, l in enumerate(l1) if l != "0.90"]
    a1.legend([h1[i] for i in keep], [l1[i] for i in keep], loc="upper left", ncol=2, borderaxespad=0.2,
              handlelength=1.2, columnspacing=0.8, frameon=False)
    a2.axhspan(0.85, 0.95, color="#e3e8ef", zorder=0)
    for m, lab in [("none", "(a) no correction"), ("i_bias", "(i) bias correction"), ("iii_honest", "(iii) honest recal.")]:
        _, col, mk = METHOD_STYLE[m]
        avail = set(r3s[r3s.method == m].k)
        ks_m = [k for k in ks if k in avail]
        yv = [matr_mean(r3s, m, k).coverage.mean() for k in ks_m]
        a2.plot([ks.index(k) for k in ks_m], yv, color=col, marker=mk, ms=3.6, lw=1.3, label=lab, zorder=3)
    assert all(round(matr_mean(r3s, "none", k).coverage.mean(), 2) == 0.49 for k in ks)
    close(matr_mean(r3s, "iii_honest", 5).coverage.mean(), 0.887)
    a2.set_xticks(range(len(ks)), ks); a2.set_xlabel("Labelled cells from the new batch (k)")
    a2.set_ylim(0.3, 1.05); a2.set_ylabel("Mean in-range coverage")
    a2.set_title("5 labelled cells restore it", loc="left")
    a2.legend(loc="center right", frameon=False, borderaxespad=0.2, bbox_to_anchor=(1.0, 0.45))
    fig.tight_layout()
    save(fig, "graphical_abstract", width=W)
    assert abs(fig.get_figheight() - H) < 1e-6


# ============================================================ tables
def tex_escape(s):
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"),
                 ("<=", r"$\le$"), (">=", r"$\ge$"), ("~", r"$\sim$"), ("<", r"$<$"), (">", r"$>$"),
                 ("×", r"$\times$"), ("∞", r"$\infty$"), ("≈", r"$\approx$")]:
        s = s.replace(a, b)
    return s


def tcell(v):
    """A table cell: escaped, with en dashes in numeric ranges and true minus/plus signs."""
    s = tex_escape(v)
    s = re.sub(r"(?<=\d)-(?=\d)", "--", s)
    s = re.sub(r"(?<=R\d)-(?=R\d)", "--", s)
    s = re.sub(r"(?<![\w.$-])([-+])(?=\d)", r"$\1$", s)
    return s


def colspec(cols):
    """cols: list of (kind, weight). kind L/R: ragged-right / ragged-left (numbers) tabularx X columns, whose
    widths are in proportion to weight; any other kind is a plain column type (l, r, c)."""
    xw = [w for k, w in cols if k in ("L", "R")]
    parts = []
    for k, w in cols:
        if k in ("L", "R"):
            al = r"\raggedright" if k == "L" else r"\raggedleft"
            parts.append(rf">{{{al}\arraybackslash\hsize={w * len(xw) / sum(xw):.3f}\hsize}}X")
        else:
            parts.append(k)
    return "@{}" + "".join(parts) + "@{}"


def hcell(text, align="l"):
    """A header cell; a newline in text starts a second header line."""
    lines = [tex_escape(t) for t in text.split("\n")]
    if len(lines) == 1:
        return lines[0]
    return rf"\begin{{tabular}}[b]{{@{{}}{align}@{{}}}}" + r"\\".join(lines) + r"\end{tabular}"


def write_table(name, df, caption, notes="", cols=None, head=None, body=None, long=False, colsep=None, stretch=None,
                verbatim=False):
    """Booktabs + tabularx table at the full text width, \\small, single-spaced.
    caption: one descriptive sentence; notes: printed under the table (header abbreviations are explained there).
    cols: colspec() list; head: LaTeX header row(s) (default: df.columns); body: LaTeX body rows (default: df rows).
    long: landscape page(s) with xltabular, breaking across pages with "(continued)" headers (supplement only).
    colsep, stretch: optional \tabcolsep and \arraystretch for this table.
    verbatim: cells are only escaped (no dash or minus-sign typesetting), for text quoted from a document."""
    assert "results/" not in caption + notes and "docs/" not in caption + notes, name  # no repository paths
    md = [f"**{caption}**", "", "| " + " | ".join(c.replace("\n", " ") for c in df.columns) + " |",
          "|" + "---|" * len(df.columns)]
    md += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    if notes:
        md += ["", notes]
    (TAB / f"{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    cols = cols or [("L", 1)] * len(df.columns)
    ncol = len(cols)
    head = head or " & ".join(hcell(c, "r" if k == "R" else "l") for c, (k, _) in zip(df.columns, cols)) + r" \\"
    cellf = tex_escape if verbatim else tcell
    body = body or [" & ".join(cellf(v) for v in r) + r" \\" for r in df.itertuples(index=False)]
    note_tex = [r"\par\smallskip\noindent",
                rf"\begin{{minipage}}{{\linewidth}}\footnotesize {tex_escape(notes)}\end{{minipage}}"] if notes else []
    local = ([rf"\setlength{{\tabcolsep}}{{{colsep}}}"] if colsep else []) + \
            ([rf"\renewcommand{{\arraystretch}}{{{stretch}}}"] if stretch else [])
    if not long:
        tex = [r"\begin{table}[tbp]", r"\centering", r"\small", *local, rf"\caption{{{tex_escape(caption)}}}",
               rf"\label{{tab:{name}}}", rf"\begin{{tabularx}}{{\textwidth}}{{{colspec(cols)}}}", r"\toprule", head,
               r"\midrule", *body, r"\bottomrule", r"\end{tabularx}", *note_tex, r"\end{table}"]
    else:
        # \footnotesize is 10 pt in the 12 pt class; the notes sit in the last foot, so they stay with the last rows
        lastfoot = [r"\bottomrule"] + ([rf"\multicolumn{{{ncol}}}{{@{{}}p{{\linewidth}}@{{}}}}{{\rule{{0pt}}{{12pt}}"
                                        rf"{tex_escape(notes)}}}\\"] if notes else [])
        tex = [r"\begin{landscape}", r"\footnotesize", *local,
               rf"\begin{{xltabular}}{{\linewidth}}{{{colspec(cols)}}}",
               rf"\caption{{{tex_escape(caption)}}}\label{{tab:{name}}}\\", r"\toprule", head, r"\midrule",
               r"\endfirsthead",
               rf"\multicolumn{{{ncol}}}{{@{{}}l}}{{\tablename~\thetable{{}} (continued)}}\\[2pt]", r"\toprule", head,
               r"\midrule", r"\endhead",
               r"\midrule", rf"\multicolumn{{{ncol}}}{{r@{{}}}}{{\footnotesize (continued on next page)}}\\",
               r"\endfoot", *lastfoot, r"\endlastfoot",
               *body, r"\end{xltabular}", r"\end{landscape}"]
    (TAB / f"{name}.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")


def table_datasets():
    rows = []
    matr = md_rows(RES / "data_summary.md", r"^## Per batch")
    lives = cells.cycle_life
    rows.append(["MATR", "development", "collection batch", "169/169",
                 ", ".join(f"{r[0]} ({r[2]})" for r in matr), "14 (pilot), 12 (R1-R3)",
                 f"{lives.min()}-{int(lives.median())}-{lives.max()}"])
    grouping = {"SNL": "temperature", "Tongji": "cell series", "ZN-coin": "package"}
    for d in CONF:
        txt = (RES / "conf" / d / "data_summary.md").read_text(encoding="utf-8")
        nz = re.search(r"Cells in zip: (\d+); kept: (\d+)", txt)
        nf = re.search(r"Features used \((\d+)\)", txt).group(1)
        cl = re.search(r"Cycle life \(kept\): min (\d+), median (\d+), max (\d+)", txt)
        grp = md_rows(RES / "conf" / d / "data_summary.md", r"^\| group \| cells")
        rows.append([d, "confirmation", grouping[d], f"{nz.group(2)}/{nz.group(1)}",
                     ", ".join(f"{r[0]} ({r[2]})" for r in grp), nf, f"{cl.group(1)}-{cl.group(2)}-{cl.group(3)}"])
    df = pd.DataFrame(rows, columns=["Dataset", "Role", "Grouping", "Cells\nkept/all", "Groups (sizes)",
                                     "Features", "Cycle life\n(min–median–max)"])
    write_table("tab1_datasets", df, "Datasets used for development and confirmation, with their grouping and cell counts.",
                "Cells kept/all: cells kept for analysis / cells in the dataset. Groups (sizes): groups under the "
                "grouping variable, with the number of kept cells in each. Features: number of features used. "
                "Features were computed from the first 100 cycles. No confirmation dataset has usable "
                "capacity-voltage curves, and Tongji and ZN-coin have no temperature data.",
                cols=[("l", 0), ("l", 0), ("L", 1.05), ("R", 0.75), ("L", 1.35), ("R", 0.95), ("R", 1.6)], colsep="4pt")


def table_gates():
    R = []
    s1p = lgbm_a[(lgbm_a.split == "S1") & (lgbm_a.group == "pooled:all")].iloc[0]
    s2 = lgbm_a[(lgbm_a.split == "S2") & lgbm_a.group.str.startswith("heldout:")]
    s3 = lgbm_a[(lgbm_a.split == "S3") & lgbm_a.group.str.startswith("heldout:")]
    w2, w3 = s2.loc[s2.pilot_cov.idxmin()], s3.loc[s3.pilot_cov.idxmin()]
    close(s1p.pilot_cov, 0.903); close(w2.pilot_cov, 0.056); close(w3.pilot_cov, 0.613)
    R += [["Pilot", "S1 mean pooled coverage", "0.87-0.93", f"{s1p.pilot_cov:.3f}", "yes", ""],
          ["Pilot", "S2 or S3 worst group", "< 0.80",
           f"S2 {w2.pilot_cov:.3f} ({w2.group.split(':')[1]}, n {int(w2.n)}); S3 {w3.pilot_cov:.3f} "
           f"({w3.group.split(':')[1]}, n {int(w3.n)})", "yes", ""],
          ["Pilot", "verdict", "", "both criteria met", "", "PASS"]]
    ir = inr_a[inr_a.subset == "in_range"].set_index("heldout_batch").loc[BATCHES]
    R += [["R1", "S1 mean pooled coverage", "0.87-0.93", f"{s1p.r1_cov:.3f}", "yes", ""],
          ["R1", "some batch in-range < 0.80, n >= 15", "< 0.80",
           ", ".join(f"{b} {ir.loc[b, 'coverage']:.3f} (n {int(ir.loc[b, 'n_cells'])})" for b in BATCHES),
           "yes (4/4)", ""],
          ["R1", "verdict", "", "both criteria met", "", "PASS"]]
    for k in [1, 2, 3, 5]:
        s = matr_mean(r2s, "ii_recal", k)
        ok = s.coverage.mean() >= 0.85 and s.coverage.min() >= 0.75
        R.append(["R2", f"(ii), k = {k}: mean; min batch", ">= 0.85; >= 0.75",
                  f"{s.coverage.mean():.3f}; {s.coverage.min():.3f} ({s.coverage.idxmin()})", "yes" if ok else "no",
                  ""])
    R.append(["R2", "verdict", "", "criteria met at k = 3 and k = 5 (smallest k = 3)", "",
              "PASS (not trusted: margin 0.004)"])
    for k in [1, 2, 3, 5]:
        s = matr_mean(r3s, "iv_batch", k)
        ok = s.coverage.mean() >= 0.85 and s.coverage.min() >= 0.80
        R.append(["R3", f"(iv), k = {k}: mean; min batch", ">= 0.85; >= 0.80",
                  f"{s.coverage.mean():.3f}; {s.coverage.min():.3f} ({s.coverage.idxmin()})", "yes" if ok else "no",
                  ""])
    R.append(["R3", "verdict", "", "met at every k <= 5, by over-coverage", "",
              "VOID (addendum: gate had no upper bound)"])
    verdicts = {"SNL": "FAIL", "Tongji": "PASS", "ZN-coin": "FAIL"}
    for d in CONF:
        a, h = conf_k5(d, "a_none"), conf_k5(d, "iii_honest")
        m, mn = h.coverage.mean(), h.coverage.min()
        a_inf = (a.n_inf > 0).any()
        ratio = "∞ (a) infinite" if a_inf else f"{h.width.mean() / a.width.mean():.3f}"
        afail = [f"{g} {a.loc[g, 'coverage']:.3f}" + (" (∞)" if a.loc[g, "n_inf"] else "") for g in a.index]
        c3 = (not a_inf) and h.width.mean() / a.width.mean() <= 1.3
        R += [[f"Conf. {d}", "(iii) mean coverage, k = 5", "0.85-0.95", f"{m:.3f}", "yes" if 0.85 <= m <= 0.95 else "no",
               ""],
              [f"Conf. {d}", "(iii) every group", ">= 0.80", f"min {mn:.3f}", "yes" if mn >= 0.80 else "no", ""],
              [f"Conf. {d}", "width (iii) / width (a)", "<= 1.3", ratio, "yes" if c3 else "no", ""],
              [f"Conf. {d}", "(a) fails: some group < 0.80", "required", "; ".join(afail),
               "yes" if (a.coverage < 0.80).any() else "no", ""],
              [f"Conf. {d}", "verdict", "", ("criteria met: " + ", ".join(str(i) for i, ok in [(1, 0.85 <= m <= 0.95), (2, mn >= 0.80), (3, c3)] if ok)
                + "; not met: " + (", ".join(str(i) for i, ok in [(1, 0.85 <= m <= 0.95), (2, mn >= 0.80), (3, c3)] if not ok) or "none")
                + ("; (a) fails" if (a.coverage < 0.80).any() else "; (a) does not fail")),
               "", f"gate {verdicts[d]}"]]
    R.append(["Conf. overall", "gate + (a) fails in >= 2 of 3 datasets", ">= 2", "1 (Tongji)", "no", ""])
    R.append(["Conf. overall", "verdict", "", "", "", "FAIL"])
    R += r4_gate_rows()
    df = pd.DataFrame(R, columns=["Round", "Criterion", "Threshold", "Observed", "Met", "Verdict"])
    body = []
    for i, r in enumerate(R):
        if i and r[0] != R[i - 1][0]:
            body.append(r"\addlinespace[4pt]")
        cells_ = [tcell(v) for v in r]
        if r[1].startswith("verdict"):
            cells_[1], cells_[5] = rf"\emph{{{cells_[1]}}}", rf"\textbf{{{cells_[5]}}}"
        body.append(" & ".join(cells_) + r" \\")
    write_table("tab2_gates", df, "Pre-registered gates of the pilot, rounds R1-R3, the confirmatory test and "
                "the R4 comparison, with the observed values and verdicts.",
                "Verdict rows give each round's outcome; criterion rows show only whether that criterion was met. "
                "R2 and R3 gates required some k <= 5 to meet both criteria, so k rows marked no do not decide the verdict. "
                "Coverage of nominal 90% intervals. Pilot and R1: split conformal (a), LightGBM. R2 and R3 means are "
                "unweighted over the 4 held-out MATR batches, in-range cells. Confirmatory: leave-one-group-out, "
                "in-range cells, means over evaluable groups; ∞, interval infinite in all runs (calibration n < 9), "
                "counted as covered. R4: MATR, k = 5 ((v) uses no labels), means over the 4 held-out batches, "
                "in-range cells; reading A is the pre-registered rule, under which criterion 1 uses finite intervals "
                "only (pooled over each batch's runs); reading B, not pre-registered, counts infinite intervals as "
                "covering.",
                cols=[("L", 0.95), ("L", 2.25), ("L", 1.1), ("L", 2.55), ("l", 0), ("L", 1.15)], body=body, long=True)


R4_METHODS = [("iii_honest", "(iii)"), ("v_weighted", "(v)"), ("vi_refit", "(vi)"), ("vi_refit_w5", "(vi-w)")]


def r4_gate_rows():
    """R4 claim "(iii) is the best calibrated few-shot method" at k = 5, under both readings
    (results/r4/r4_report.md, "Verdict under both readings"); values recomputed from r4_summary.csv."""
    fin, raw, cov, wink = {}, {}, {}, {}
    for m, lab in R4_METHODS:
        s = r4_k5(m)
        f = s.n_finite_covered / s.n_finite.where(s.n_finite > 0)
        fin[lab] = None if f.isna().any() else (f.min(), f.idxmin())
        raw[lab] = (s.coverage.min(), s.coverage.idxmin())
        cov[lab], wink[lab] = s.coverage.mean(), s.winkler.mean()
    # recorded values (r4_report.md)
    close(fin["(iii)"][0], 0.806); close(fin["(vi)"][0], 0.734); close(fin["(vi-w)"][0], 0.721)
    assert fin["(v)"] is None and (r4_k5("v_weighted").n_finite == 0).loc["b2"]
    close(raw["(v)"][0], 0.913); close(raw["(vi-w)"][0], 0.720); close(wink["(iii)"], 0.325)
    rec = {r[0].strip("*").split(")")[0] + ")": r for r in md_rows(RES / "r4" / "r4_report.md", "## Verdict under both readings")}
    assert "HOLDS" in rec["(A)"][-1] and "DOES NOT HOLD" in rec["(B)"][-1], rec
    band = [lab for lab in cov if 0.85 <= cov[lab] <= 0.95]
    assert band == ["(iii)"], band
    c1 = all(fin[l] is None or fin[l][0] <= fin["(iii)"][0] for l in fin)
    c1b = all(raw[l][0] <= raw["(iii)"][0] for l in raw)
    assert c1 and not c1b
    fmt = lambda d, l: "no finite interval in b2" if d[l] is None else f"{d[l][0]:.3f} ({d[l][1]})"
    return [
        ["R4", "criterion 1, reading A: worst-batch coverage, finite intervals only, k = 5",
         "(iii) highest of (iii), (v), (vi), (vi-w)", "; ".join(f"{l} {fmt(fin, l)}" for l in fin), "yes", ""],
        ["R4", "criterion 2: mean Winkler among methods with mean coverage in [0.85, 0.95]", "(iii) lowest",
         f"in band: (iii) only ({cov['(iii)']:.3f}; Winkler {wink['(iii)']:.3f}); outside: "
         + ", ".join(f"{l} {cov[l]:.3f}" for l in cov if l != "(iii)"), "yes", ""],
        ["R4", "verdict, reading A (pre-registered)", "", "criteria 1 and 2 met", "", "HOLDS"],
        ["R4", "criterion 1, reading B: worst-batch coverage, infinite intervals count as covering",
         "(iii) highest of (iii), (v), (vi), (vi-w)", "; ".join(f"{l} {fmt(raw, l)}" for l in raw), "no", ""],
        ["R4", "verdict, reading B (not pre-registered)", "", "criterion 1 not met; criterion 2 met", "",
         "DOES NOT HOLD"]]


def table_methods():
    R = []
    n_excl_total = 0

    def row(dataset, key, summ, inf_mask, inf_runs):
        """Coverage mean/min over groups with finite intervals only; infinite groups shown as ∞."""
        nonlocal n_excl_total
        fin = summ[~inf_mask]
        n_ex = int(inf_mask.sum()); n_excl_total += n_ex
        if len(fin):
            mean_c, min_c = f"{fin.coverage.mean():.3f}", f"{fin.coverage.min():.3f} ({fin.coverage.idxmin()})"
        else:
            mean_c, min_c = "∞ (all groups)", "∞"
        inf_any = bool(inf_mask.any())
        # groups whose intervals are infinite are named after the count of infinite intervals
        return [dataset, METHOD_STYLE[key][0], mean_c, min_c,
                "∞" if inf_any else f"{summ.width.mean():.3f}", "∞" if inf_any else f"{summ.winkler.mean():.3f}",
                inf_runs + (" (" + ", ".join(summ.index[inf_mask]) + ")" if inf_any else "")]

    runs = pd.read_csv(RES / "r3" / "r3_runs.csv")
    for m in ["none", "i_bias", "ii_recal", "iii_honest", "iv_batch"]:
        s = matr_mean(r3s, m, 5)
        rr = runs[(runs.method == m) & (runs.k == 5)]
        ninf = int((~np.isfinite(rr.width)).sum())
        assert ninf == 0
        R.append(row("MATR (dev.)", m, s, pd.Series(False, index=s.index), f"{ninf}/{len(rr)}"))
    close(matr_mean(r3s, "iii_honest", 5).coverage.mean(), 0.887)
    # R4 baselines (same draws as R3). (v): per-cell infinite intervals, counted as covering (marked †)
    v = r4_k5("v_weighted")
    assert (v.n_runs == 5).all() and np.isinf(v.width).all() and np.isinf(v.winkler).all()
    R.append(["MATR (dev.)", METHOD_STYLE["v_weighted"][0], f"{v.coverage.mean():.3f}†",
              f"{v.coverage.min():.3f} ({v.coverage.idxmin()})†",
              "∞", "∞", f"{int(v.n_inf.sum())}/{int(v.n_cells.sum())} cells ({100 * V_SHARE_INF:.0f}%)"])
    v_share = ", ".join(f"{b} {100 * v.loc[b, 'share_inf']:.0f}%" for b in BATCHES)
    v_fin = ", ".join(f"{v.loc[b, 'coverage_finite_only']:.3f} ({b})" for b in BATCHES if v.loc[b, "n_finite"] > 0)
    v_nofin = [b for b in BATCHES if v.loc[b, "n_finite"] == 0]
    assert v_nofin == ["b2"], v_nofin
    for m in ["vi_refit", "vi_refit_w5"]:
        s = r4_k5(m)
        assert (s.n_inf == 0).all() and (s.n_runs == 100).all()
        R.append(row("MATR (dev.)", m, s, pd.Series(False, index=s.index), f"0/{int(s.n_runs.sum())}"))
    cmap = {"a_none": "none", "i_bias": "i_bias", "iii_honest": "iii_honest", "iv_batch": "iv_batch"}
    for d in CONF:
        for m, key in cmap.items():
            s = conf_k5(d, m)
            assert set(s.n_inf.unique()) <= {0, 100}  # infinite in all runs of a group or in none
            R.append(row(d, key, s, s.n_inf == 100, f"{int(s.n_inf.sum())}/{100 * len(s)}"))
    df = pd.DataFrame(R, columns=["Dataset", "Method", "Mean\ncoverage", "Worst\ngroup", "Mean\nwidth",
                                  "Mean\nWinkler", "Infinite\nintervals"])
    # Panel A: MATR (development); Panel B: the confirmation datasets, one block per dataset
    ncol = 6
    body = [rf"\multicolumn{{{ncol}}}{{@{{}}l}}{{\textbf{{Panel A. MATR (development)}}}} \\"]
    prev = None
    for r in R:
        if r[0] != "MATR (dev.)" and r[0] != prev:
            if prev == "MATR (dev.)":
                body += [r"\midrule", rf"\multicolumn{{{ncol}}}{{@{{}}l}}{{\textbf{{Panel B. Confirmation datasets}}}} \\"]
            else:
                body.append(r"\addlinespace[3pt]")
            body.append(rf"\multicolumn{{{ncol}}}{{@{{}}l}}{{\textit{{{tcell(r[0])}}}}} \\")
        prev = r[0]
        cells_ = [tcell(v) for v in r[1:]]
        if " (" in r[-1]:  # count, then the affected groups on a second line
            n_, g_ = r[-1].split(" (", 1)
            cells_[-1] = rf"\begin{{tabular}}[t]{{@{{}}r@{{}}}}{tcell(n_)}\\({tcell(g_)}\end{{tabular}}"
        body.append(" & ".join(cells_) + r" \\")
    write_table("tab3_methods_k5", df, "Coverage, width and Winkler score of each interval method with k = 5 labelled "
                "cells from the held-out group, on MATR and the three confirmation datasets.",
                "Mean coverage: mean over held-out groups with finite intervals. Worst group: lowest coverage of a "
                "held-out group with finite intervals (group in parentheses). Mean width: in log10 units. Infinite "
                "intervals: infinite intervals among all group runs (for (v), among cells), with the groups whose "
                "intervals are infinite in parentheses. "
                f"Coverage means and minima are unweighted over held-out groups whose intervals are finite; groups whose "
                f"intervals are infinite in every run (calibration n < 9) are shown as ∞ and excluded. {n_excl_total} "
                f"group-method entries were excluded in total: SNL (a) and (i) 2 of 2 groups each, ZN-coin (a) and (i) "
                f"1 of 3 groups each (package1); none in MATR or Tongji. Width and Winkler are ∞ when any group is infinite. "
                "(ii) was not run in the confirmatory protocol. (v), (vi) and (vi-w) were added in R4 on the same draws "
                "as R3. †(v) gives infinite intervals for individual cells; these are counted as covering, and its "
                f"width and Winkler score are therefore infinite. Share of cells with infinite (v) intervals: {v_share}. "
                "Over finite intervals only, its coverage is "
                f"{v_fin}, with no finite interval in {', '.join(v_nofin)}. (v) uses no labelled cells, so it is "
                "evaluated on all in-range cells of the held-out batch, with 5 runs per batch.",
                cols=[("L", 1), ("r", 0), ("r", 0), ("r", 0), ("r", 0), ("r", 0)], body=body, colsep="5pt",
                head=" & ".join(hcell(c, "l" if i == 0 else "r") for i, c in enumerate(df.columns[1:])) + r" \\",
                stretch="1")
    assert n_excl_total == 6, n_excl_total


def table_gpr():
    rows = md_rows(RES / "r2" / "r2_report.md", r"GPR coverage")
    R = []
    for r in rows:
        b, sub, n, gcov, gw, gwk, gse, scov = r
        if sub == "in_range":
            ref = inr_a[(inr_a.heldout_batch == b) & (inr_a.subset == "in_range")].iloc[0]
            close(num(scov), ref.coverage)
            R.append([b, n, f"{num(gcov):.3f}", gw, gse, f"{ref.coverage:.3f}",
                      f"{ref.mean_half_width_log10 * 2:.3f}", f"{ref.mean_signed_err_log10:+.3f}"])
        else:
            assert sub == "all"
            all_cov = {"b1": 0.707, "b2": 0.349, "b3": 0.750, "b4": 0.733}
            close(num(gcov), all_cov[b])  # caption quotes these all-cells values
    df = pd.DataFrame(R, columns=["Held-out batch", "n", "GPR coverage", "GPR width", "GPR signed err.",
                                  "Split conf. coverage", "Split conf. width", "Split conf. signed err."])
    head = "\n".join([r" & & \multicolumn{3}{c}{GPR} & \multicolumn{3}{c}{Split conformal (a)} \\",
                      r"\cmidrule(lr){3-5}\cmidrule(l){6-8}",
                      r"Batch & n & Coverage & Width & Signed err. & Coverage & Width & Signed err. \\"])
    write_table("tab4_gpr_vs_split", df, "Coverage, width and signed error of Gaussian-process (GPR) and split-conformal (a) "
                "intervals on the in-range cells of each held-out MATR batch.",
                "In-range cells are held-out cells whose true life lies within the training range. Over all held-out "
                "cells, GPR coverage is 0.707 (b1), 0.349 (b2), 0.750 (b3) and 0.733 (b4), pooled 0.633; b3 and b4 have "
                "no out-of-range cells. GPR: central 90% Gaussian interval (R2 secondary analysis). Split conformal: "
                "LightGBM, R1 features; width = 2 x recorded mean half-width. Widths in log10 units; signed error = "
                "interval centre minus truth. GPR coverage under the random split S1 is 0.898. "
                "Batch: held-out MATR batch; n: in-range cells; Signed err.: signed error.",
                cols=[("L", 0.8)] + [("R", 1)] * 7, head=head)


def table_inventory_c2():
    """Supplementary Table S1: the final C2 Step 1 inventory, verbatim from docs/protocol_confirmatory_c2.md."""
    rows = md_rows(ROOT / "docs" / "protocol_confirmatory_c2.md", r"^## Final Step 1 inventory")
    assert len(rows) == 15, len(rows)
    clean = lambda s: s.replace("`", "").replace("·", ";")
    R = [[r[0], r[1], r[2], r[3], clean(r[4])] for r in rows]
    by = {r[0]: r for r in R}
    assert by["MICH"][2] == "40" and by["Farasis (v12, Hugging Face only)"][2] == "123"
    assert by["Farasis (v12, Hugging Face only)"][3] == "120.8" and by["SDU"][2] == "86"
    assert "BL 20 / MC 20" in by["MICH"][4] and "b1 73 / b2 31" in by["Farasis (v12, Hugging Face only)"][4]
    # check against the manuscript's statement: no dataset has 3 groups of >= 20 cells (maximum 2)
    assert sum(1 for r in rows if "2 groups ≥ 20" in r[5]) == 2
    df = pd.DataFrame(R, columns=["Dataset", "Chemistry / format", "Cells", "Download\n(GB)",
                                  "Grouping variables: cells per group"])
    write_table("tabS1_c2_inventory", df, "Inventory of the 15 BatteryLife datasets not used before, screened for the "
                "second confirmatory test.",
                "Counts come from dataset metadata, README files and file names only; no cell data or cycle-life "
                "values were opened. Already used and excluded: MATR, SNL, Tongji and ZN-coin. Selection rule: at "
                "least three groups of at least 20 cells under one grouping variable, total download at most 4 GB. "
                "No dataset qualified; the maximum was two groups (MICH, Farasis). Undocumented: a file-name index "
                "whose meaning is not documented, not treated as a grouping.",
                cols=[("L", 0.85), ("L", 1.2), ("R", 0.3), ("R", 0.5), ("L", 4.4)], long=True, verbatim=True)


if __name__ == "__main__":
    for f in [fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, figS3, figS4, graphical_abstract, table_datasets,
              table_gates, table_methods, table_gpr, table_inventory_c2, table_r6]:
        f()
        print("done", f.__name__)
    assert sorted(CAPTIONS) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    for k, c in CAPTIONS.items():
        assert "results/" not in c and "docs/" not in c, k
    (FIG / "captions.json").write_text(json.dumps(CAPTIONS, ensure_ascii=False, indent=1), encoding="utf-8")
    (FIG / "widths.json").write_text(json.dumps(FIG_FRAC, indent=1), encoding="utf-8")
    for k, (fs, n) in FONT_CHECK.items():
        print(f"{k}: smallest font {fs} pt at submission size; {n} font sizes; text conflicts: "
              + ("none" if not OVERLAPS[k] else "; ".join(OVERLAPS[k])))
