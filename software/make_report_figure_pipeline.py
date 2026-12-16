"""Schematic of the classification pipeline, from device readings to a prediction (report figure).

--style flow (default): flowchart with coloured boxes (red: input and outputs; blue: processing)
and small pictures of the data at each stage, with a classification branch and a concentration-regression
branch. Writes ST1-Principles-of-Sensing-Report/figures/final/fig-4-6-processing-pipeline.pdf. The regression
branch follows software/juice_concentration_regression.ipynb (one model per juice, absorbance not normalised;
its mini plot is blackcurrant, 9 December, mean absorbance over 12 bands against concentration).
--style simple: one row, after Owen's sketch of 15 December: sensor data (a measured
absorbance spectrum), feature extraction (its SNV and shape-feature vectors), the two tasks, and
model selection. Writes ST1-Principles-of-Sensing-Report/figures/final/fig-4-6-classification-pipeline-simple.pdf.
The example is the blackcurrant 50 % spectrum of batch 1 (run "9 Dec run 09 blackcurrant"); its
features are computed with the functions in make_report_figures_classification.py.
--style detailed: six boxes and an evaluation panel. Writes
ST1-Principles-of-Sensing-Report/figures/final/fig-4-6-classification-pipeline.pdf.
Counts (spectra, runs, runs per period, bands) are read from
data/concentration-series/juice-analysis-set-20261212.csv, so the figure stays
true to the data. Methods follow software/spectrometer_logger.py (absorbance), software/CLAUDE.md section 2
(readings and flags) and software/make_report_figures_classification.py (features, models, evaluation).
Refuses to overwrite unless --overwrite; --outdir writes elsewhere. Needs pandas, matplotlib, SciencePlots and LaTeX (see report_style.py).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from report_style import bold, heatmap_ticks, italic, use_report_style  # noqa: F401
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "concentration-series" / "juice-analysis-set-20261212.csv"
FINAL = ROOT / "ST1-Principles-of-Sensing-Report" / "figures" / "final"
OUT = {"detailed": FINAL / "fig-4-6-classification-pipeline.pdf", "simple": FINAL / "fig-4-6-classification-pipeline-simple.pdf",
       "flow": FINAL / "fig-4-6-processing-pipeline.pdf"}
EXAMPLE = {"run": "9 Dec run 09 blackcurrant", "concentration": 50.0}
DROP_BANDS = ["F1_405", "F2_425"]
GREY, EDGE, ACCENT, TEXT = "#F2F2F2", "#7A7A7A", "#2F6DB5", "#1A1A1A"


def counts():
    d = pd.read_csv(DATA)
    r = d[d["in_reduced_set"]]
    spectra = r.drop_duplicates(["source_file", "sample_index", "timestamp"])
    runs = spectra.drop_duplicates("run")
    return {"spectra": len(spectra), "runs": len(runs),
            "runs_early": int((runs["period"] == "4-8 Dec").sum()), "runs_late": int((runs["period"] == "9 Dec").sum()),
            "bands_all": d["band"].nunique(), "bands_kept": d.loc[~d["band"].isin(DROP_BANDS), "band"].nunique()}


def box(ax, x, y, w, h, step, title, lines, fill=GREY, edge=EDGE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fill, ec=edge, lw=0.8))
    ax.text(x + 0.08, y + h - 0.08, bold(f"{step}  {title}"), ha="left", va="top", fontsize=8.5, color=TEXT)
    ax.text(x + 0.08, y + h - 0.34, "\n".join(lines), ha="left", va="top", fontsize=7.5, color=TEXT, linespacing=1.35)


def arrow(ax, p0, p1, rad=0.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=9, lw=1.0, color="black",
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))


def example_spectrum():
    from make_report_figures_classification import shape_features, snv  # same features as the report table
    d = pd.read_csv(DATA)
    d = d[d["in_reduced_set"] & ~d["band"].isin(DROP_BANDS) & (d["run"] == EXAMPLE["run"])
          & (d["concentration"] == EXAMPLE["concentration"])].sort_values("wavelength_nm")
    assert len(d) == 10, len(d)
    wl, a = d["wavelength_nm"].to_numpy(float), d["absorbance"].to_numpy(float)
    return wl, a, snv(a[None, :])[0], np.array(shape_features(wl, a))


def bracket_vector(ax, x, ytop, lines, label, width=0.62, dy=0.17):
    h = dy * len(lines) + 0.06
    for k, t in enumerate(lines):
        ax.text(x + width / 2, ytop - 0.08 - k * dy, t, ha="center", va="top", fontsize=7.5, color=TEXT)
    for side, xs in [(-1, x), (1, x + width)]:
        ax.plot([xs - side * 0.05, xs, xs, xs - side * 0.05], [ytop, ytop, ytop - h, ytop - h], color=TEXT, lw=0.8)
    ax.text(x + width / 2, ytop + 0.06, label, ha="center", va="bottom", fontsize=8, color=TEXT)


def tree_icon(ax, x, y, s=0.16):
    pts = {"r": (x, y + 1.6 * s), "a": (x - s, y + 0.6 * s), "b": (x + s, y + 0.6 * s),
           "c": (x - 1.5 * s, y - 0.4 * s), "d": (x - 0.5 * s, y - 0.4 * s)}
    for p, q in [("r", "a"), ("r", "b"), ("a", "c"), ("a", "d")]:
        ax.plot(*zip(pts[p], pts[q]), color=EDGE, lw=0.9, zorder=4)
    for k, (px, py) in pts.items():
        ax.add_patch(Rectangle((px - 0.05, py - 0.05), 0.1, 0.1, fc=ACCENT if k in "bcd" else "white", ec=EDGE, lw=0.8, zorder=5))


def draw_simple(out):
    wl, a, s_vec, sh = example_spectrum()
    W, H = 6.0, 2.45
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    ytitle = H - 0.12
    for xc, t in [(0.95, "Sensor data"), (2.95, "Feature extraction"), (4.45, "Task"), (5.45, "Model selection")]:
        ax.text(xc, ytitle, bold(t), ha="center", va="top", fontsize=9, color=TEXT)
    # 1 spectrum
    sp = fig.add_axes([0.40 / W, 0.55 / H, 1.15 / W, 1.15 / H])
    sp.plot(wl, a, color=EDGE, lw=0.8, zorder=1)
    sp.plot(wl, a, "o", ms=3.2, color=ACCENT, zorder=2)
    sp.set_xlabel("$\\lambda$ (nm)", fontsize=7.5, labelpad=1); sp.set_ylabel("$A$", fontsize=7.5, labelpad=1)
    sp.set_xticks([500, 700]); sp.tick_params(labelsize=7, length=2, pad=1)
    sp.set_yticks([0, 0.4, 0.8]); sp.set_ylim(0, 0.85)
    for side in ["top", "right"]:
        sp.spines[side].set_visible(False)
    ax.text(0.98, 0.12, f"{len(wl)} bands; blackcurrant, {EXAMPLE['concentration']:g} \\%", ha="center", va="bottom", fontsize=7, color=EDGE)
    arrow(ax, (1.62, 1.22), (2.0, 1.22))
    # 2 feature vectors
    snv_lines = [f"{v:.2f}".replace("-", "−") for v in s_vec[:3]] + ["$\\vdots$", f"{s_vec[-1]:.2f}".replace("-", "−")]
    shape_lines = [f"{sh[0]:.0f} nm", f"{sh[1]:.0f} nm", f"{sh[2]:.2f}".replace("-", "−"), f"{sh[3]:.2f}", f"{sh[4]:.2f}"]
    bracket_vector(ax, 2.12, 1.78, snv_lines, f"SNV ({len(s_vec)})")
    ax.text(2.95, 1.28, italic("or"), ha="center", va="center", fontsize=8, color=EDGE)
    bracket_vector(ax, 3.17, 1.78, shape_lines, "Shape (5)", width=0.66)
    ax.text(2.95, 0.12, "Both remove concentration", ha="center", va="bottom", fontsize=7, color=EDGE)
    # 3 tasks
    ty_top, ty_bot = 1.62, 0.78
    for yy in (ty_top, ty_bot):
        arrow(ax, (3.95, 1.22), (4.12, yy))
    ax.text(4.45, ty_top, "5 classes\njuice", ha="center", va="center", fontsize=8, color=TEXT, linespacing=1.2)
    ax.text(4.45, ty_bot, "3 classes\ncolour", ha="center", va="center", fontsize=8, color=TEXT, linespacing=1.2)
    # 4 model selection
    for yy in (ty_top, ty_bot):
        arrow(ax, (4.8, yy), (5.12, yy))
        tree_icon(ax, 5.45, yy - 0.1)
    ax.text(5.45, 0.12, "Decision tree or random\nforest; leave one run out,\nbalanced accuracy",
            ha="center", va="bottom", fontsize=7, color=EDGE, linespacing=1.15)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


RED_F, RED_E, BLUE_F, BLUE_E = "#F8CECC", "#B85450", "#DAE8FC", "#6C8EBF"


def fbox(ax, x, y, w, h, kind, title, sub=None):
    fc, ec = (RED_F, RED_E) if kind == "io" else (BLUE_F, BLUE_E)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.07", fc=fc, ec=ec, lw=0.9, zorder=2))
    ax.text(x + w / 2, y + h - 0.07, bold(title), ha="center", va="top", fontsize=8, color=TEXT, zorder=3, linespacing=1.1)
    if sub:
        ax.text(x + w / 2, y + 0.06, sub, ha="center", va="bottom", fontsize=6.8, color=TEXT, zorder=3, linespacing=1.15)


def mini_axes(fig, W, H, x, y, w, h):
    m = fig.add_axes([x / W, y / H, w / W, h / H])
    m.set_facecolor("none")
    for side in ["top", "right"]:
        m.spines[side].set_visible(False)
    m.tick_params(labelsize=5.5, length=1.5, pad=1)
    return m


def concentration_example():
    """Blackcurrant, 9 December batches: mean absorbance over the 12 bands against concentration."""
    d = pd.read_csv(DATA)
    d = d[(d["juice"] == "blackcurrant") & (d["period"] == "9 Dec")]
    piv = d.pivot_table(index=["source_file", "sample_index", "timestamp", "concentration"], columns="band", values="absorbance")
    piv = piv.dropna()  # complete spectra only
    c = piv.index.get_level_values("concentration").to_numpy(float)
    return c, piv.mean(axis=1).to_numpy(float)


def draw_flow(out):
    wl, a, s_vec, sh = example_spectrum()
    cc, ma = concentration_example()
    W, H = 6.0, 3.25
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    bw, bh = 1.02, 1.12
    xs = [0.02, 1.25, 2.5, 3.75, 4.98]
    ymid, ytop, ybot = (H - bh) / 2, H - bh - 0.02, 0.02
    # 1 device reading (input) and 2 absorbance spectrum
    fbox(ax, xs[0], ymid + 0.2, bw, bh - 0.4, "io", "Device reading", "dark and lit reads,\nwater blank, sample")
    fbox(ax, xs[1], ymid, bw, bh, "proc", "Absorbance\nspectrum", "dark-subtracted,\nmean of 5 reads")
    m = mini_axes(fig, W, H, xs[1] + 0.2, ymid + 0.28, bw - 0.3, 0.46)
    m.plot(wl, a, color=BLUE_E, lw=0.7); m.plot(wl, a, "o", ms=1.8, color=TEXT)
    m.set_xticks([]); m.set_yticks([])
    m.set_xlabel("$\\lambda$", fontsize=6, labelpad=0); m.set_ylabel("$A$", fontsize=6, labelpad=0)
    # classification branch (top)
    fbox(ax, xs[2], ytop, bw, bh, "proc", "Features", "drop F1, F2 and samples\nwith a band $<$ 50 counts;\nSNV or shape (5)")
    m = mini_axes(fig, W, H, xs[2] + 0.2, ytop + 0.46, bw - 0.3, 0.32)
    m.plot(wl, s_vec, color=BLUE_E, lw=0.7); m.plot(wl, s_vec, "o", ms=1.8, color=TEXT)
    m.axhline(0, color="#9A9A9A", lw=0.5); m.set_xticks([]); m.set_yticks([])
    m.set_xlabel("$\\lambda$", fontsize=6, labelpad=0); m.set_ylabel("SNV", fontsize=6, labelpad=0)
    fbox(ax, xs[3], ytop, bw, bh, "proc", "Classifier", "decision tree or\nrandom forest")
    tree_icon(ax, xs[3] + bw / 2 + 0.06, ytop + 0.5, s=0.13)
    fbox(ax, xs[4], ytop, bw, bh, "io", "Juice (5) or\ncolour class (3)", "leave one run out,\nand 9 $\\rightarrow$ 4--8 Dec;\nbalanced accuracy,\nmean of 11 seeds")
    # concentration branch (bottom)
    fbox(ax, xs[2], ybot, bw, bh, "proc", "Mean absorbance", "over 12 bands (10 for\norange, pineapple);\none juice")
    m = mini_axes(fig, W, H, xs[2] + 0.22, ybot + 0.48, bw - 0.32, 0.3)
    m.plot(cc, ma, "o", ms=1.6, color=TEXT)
    k, b0 = np.polyfit(cc, ma, 1); xx = np.array([0, cc.max()])
    m.plot(xx, k * xx + b0, color=BLUE_E, lw=0.8)
    m.set_xticks([]); m.set_yticks([])
    m.set_xlabel("concentration", fontsize=5.5, labelpad=0); m.set_ylabel("mean $A$", fontsize=5.5, labelpad=0)
    fbox(ax, xs[3], ybot, bw, bh, "proc", "Regression\nper juice", "linear fit of $A$ on\nconcentration, inverted")
    m = mini_axes(fig, W, H, xs[3] + 0.3, ybot + 0.3, bw - 0.55, 0.36)
    m.plot([0, 1], [0, 1], color=BLUE_E, lw=1.0); m.plot([0.2, 0.45, 0.7], [0.25, 0.42, 0.72], "o", ms=1.8, color=TEXT)
    m.set_xticks([]); m.set_yticks([]); m.set_xlim(0, 1); m.set_ylim(0, 1)
    fbox(ax, xs[4], ybot, bw, bh, "io", "Concentration\n(\\% juice)", "leave one batch out\n(batches 1--3);\nRMSE in pp")
    # arrows
    arrow(ax, (xs[0] + bw, ymid + bh / 2), (xs[1], ymid + bh / 2))
    arrow(ax, (xs[1] + bw, ymid + bh / 2 + 0.1), (xs[2], ytop + bh / 2))
    arrow(ax, (xs[1] + bw, ymid + bh / 2 - 0.1), (xs[2], ybot + bh / 2))
    for yy in (ytop + bh / 2, ybot + bh / 2):
        arrow(ax, (xs[2] + bw, yy), (xs[3], yy))
        arrow(ax, (xs[3] + bw, yy), (xs[4], yy))
    # the predicted juice selects the regression model
    ax.add_patch(FancyArrowPatch((xs[4] + 0.25, ytop), (xs[3] + bw / 2 + 0.15, ybot + bh), arrowstyle="-|>", mutation_scale=8,
                                 lw=0.8, color="black", ls=(0, (3, 2)), shrinkA=2, shrinkB=2, connectionstyle="arc3,rad=-0.25"))
    ax.text(xs[4] + 0.66, H / 2 + 0.02, italic("juice selects the\nmodel (true label\nused in evaluation)"), ha="center", va="center", fontsize=6.5, color="black", linespacing=1.1)
    # key and data note (information formerly in the caption; added 16 December 2026)
    kx, ky = xs[0] + 0.04, ybot + 0.52
    for k, (fc, ec, lab) in enumerate([(RED_F, RED_E, "input / output"), (BLUE_F, BLUE_E, "processing")]):
        ax.add_patch(FancyBboxPatch((kx, ky - k * 0.17), 0.13, 0.1, boxstyle="round,pad=0,rounding_size=0.02", fc=fc, ec=ec, lw=0.8))
        ax.text(kx + 0.19, ky - k * 0.17 + 0.05, lab, ha="left", va="center", fontsize=6.5, color=TEXT)
    ax.text(kx, ybot + 0.04, "small plots: measured\ndata, blackcurrant", ha="left", va="bottom", fontsize=6.2, color=EDGE, linespacing=1.1)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--outdir", type=Path)
    ap.add_argument("--style", choices=["flow", "simple", "detailed"], default="flow")
    args = ap.parse_args()
    out = args.outdir / OUT[args.style].name if args.outdir else OUT[args.style]
    if out.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; rerun with --overwrite: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    use_report_style()
    if args.style in ("simple", "flow"):
        (draw_simple if args.style == "simple" else draw_flow)(out)
        print("wrote", out)
        return
    c = counts()
    W, H = 6.0, 4.65
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    bw, bh, gap = 1.74, 1.30, 0.34
    x = [0.05, 0.05 + bw + gap, 0.05 + 2 * (bw + gap)]
    y1, y2 = H - 0.05 - bh, H - 0.05 - 2 * bh - 0.32

    box(ax, x[0], y1, bw, bh, "1", "Device reading", [
        f"AS7343, {c['bands_all']} bands",
        "Dark read (LED off), lit read",
        "(LED on): net = lit $-$ dark",
        "Water blank, then sample:",
        "6 readings each, first discarded",
        "Band excluded if net $<$ 50 or saturated"])
    box(ax, x[1], y1, bw, bh, "2", "Absorbance spectrum", [
        r"$A = -\log_{10}(\bar{N}_\mathrm{sample}\,/\,\bar{N}_\mathrm{blank})$",
        "per band, mean of 5 readings",
        "Drop F1 (405 nm), F2 (425 nm):",
        f"{c['bands_kept']} bands kept",
        "Keep complete spectra:",
        f"{c['spectra']} spectra from {c['runs']} runs"])
    box(ax, x[2], y1, bw, bh, "3", "Features", [
        "Shape (5): min$-$max normalise,",
        "then centroid, width, slope,",
        "area, spectral entropy",
        f"SNV ({c['bands_kept']}): subtract the spectrum's",
        "mean, divide by its s.d.",
        "Both remove concentration"])
    box(ax, x[0], y2, bw, bh, "4", "Task (label)", [
        "Five juices: apple, orange,",
        "pineapple, blackcurrant,",
        "cranberry",
        "Three colour classes:",
        "pale (apple), yellow-orange",
        "(orange, pineapple), red-purple"])
    box(ax, x[1], y2, bw, bh, "5", "Model", [
        "Standardise each feature",
        "(fitted on training runs only)",
        "Decision tree (depth 3)",
        "Random forest (200 trees)",
        "Baseline: uniform random"])
    box(ax, x[2], y2, bw, bh, "6", "Prediction", [
        "Juice or colour class",
        "for each spectrum",
        "",
        "Compared with the true",
        "label in evaluation (below)"])
    # flow arrows: row 1 left to right, wrap to row 2, row 2 left to right
    mid1, mid2 = y1 + bh / 2, y2 + bh / 2
    arrow(ax, (x[0] + bw, mid1), (x[1], mid1))
    arrow(ax, (x[1] + bw, mid1), (x[2], mid1))
    arrow(ax, (x[2] + bw / 2, y1), (x[1] + bw / 2, y2 + bh), rad=0.0)
    arrow(ax, (x[0] + bw, mid2), (x[1], mid2))
    arrow(ax, (x[1] + bw, mid2), (x[2], mid2))
    ax.text((x[2] + x[1] + bw) / 2 + 0.08, (y1 + y2 + bh) / 2 + 0.06, italic("features"), fontsize=7, color=EDGE, ha="center", va="bottom")
    ax.text(x[0] + bw + gap / 2, mid2 + 0.06, italic("labels"), fontsize=7, color=EDGE, ha="center", va="bottom")

    # evaluation panel
    eh = 1.30
    ey = y2 - 0.28 - eh
    ax.add_patch(FancyBboxPatch((0.05, ey), W - 0.1, eh, boxstyle="round,pad=0,rounding_size=0.06", fc="white", ec=EDGE, lw=0.8, ls="--"))
    ax.text(0.13, ey + eh - 0.08, bold("7  Evaluation (unit of evaluation: a run, all concentrations of one preparation)"),
            ha="left", va="top", fontsize=8.5, color=TEXT)
    # leave one run out: tiles, one held out
    tx, ty, tw, th, tg = 0.18, ey + eh - 0.66, 0.135, 0.2, 0.025
    n_early = c["runs_early"]
    for i in range(c["runs"]):
        xx = tx + i * (tw + tg) + (0.12 if i >= n_early else 0)
        held = i == 6
        ax.add_patch(Rectangle((xx, ty), tw, th, fc=ACCENT if held else "#D9D9D9", ec="white", lw=0.5))
    ax.text(tx, ty - 0.05, f"Leave one run out: train on {c['runs'] - 1} runs, test on the held-out run (blue); repeat for all {c['runs']} runs",
            ha="left", va="top", fontsize=7.5, color=TEXT)
    ax.text(tx, ty + th + 0.05, f"4$-$8 Dec ({n_early} runs)", fontsize=7, color=EDGE, va="bottom")
    ax.text(tx + n_early * (tw + tg) + 0.12, ty + th + 0.05, f"9 Dec ({c['runs_late']} runs)", fontsize=7, color=EDGE, va="bottom")
    ax.text(tx, ty - 0.24, "Day transfer: train on 9 Dec, test on 4$-$8 Dec (new carton and day; no cranberry)",
            ha="left", va="top", fontsize=7.5, color=TEXT)
    ax.text(tx, ty - 0.42, "Metric: balanced accuracy (mean recall per class; chance 0.20 for five juices, 0.33 for colour classes), mean of 11 seeds",
            ha="left", va="top", fontsize=7.5, color=TEXT)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", out, c)


if __name__ == "__main__":
    main()
