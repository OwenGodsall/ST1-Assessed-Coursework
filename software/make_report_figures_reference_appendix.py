"""Appendix figures: device spectra against the reference spectrophotometer, every 9 December batch.

One PDF per juice: rows are batches 1 to 3, columns are concentrations; device absorbance per band
(points, +/- 1 SD of the five readings) over the reference scan (line, 400 to 800 nm). Every panel of
every juice uses the same absorbance scale, 0 to the largest absorbance in any device reading or
reference scan (reference capped at 3.0, its upper limit), except juices in Y_TOP (apple: 0 to 1, since
16 December 2026; values above the top are clipped and counted). NIR_855 is outside the reference range
and is not plotted. Data loading is shared with compare_reference_spectra.py.

Writes ST1-Principles-of-Sensing-Report/figures/appendix/fig-b-device-vs-reference-<juice>.pdf.
Refuses to overwrite unless --overwrite; --outdir writes elsewhere. Needs numpy, matplotlib, SciencePlots and LaTeX (see report_style.py).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from report_style import bold, heatmap_ticks, italic, use_report_style  # noqa: F401
import numpy as np

from compare_reference_spectra import (BATCH_LABELS, PLOT_JUICE_ORDER, REFERENCE_RANGE_NM, SATURATION_ABS,
                                       load_device, load_reference)

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "ST1-Principles-of-Sensing-Report" / "figures" / "appendix"
WIDTH_IN = 6.0
DEVICE_COLOUR, REF_COLOUR = "#C0392B", "#333333"
# Per-juice absorbance axis top, overriding the common scale (Owen, 16 December 2026: apple 0 to 1).
Y_TOP = {"apple": 1.0}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--outdir", type=Path)
    args = ap.parse_args()
    out_dir = args.outdir or OUT_DIR
    outs = {j: out_dir / f"fig-b-device-vs-reference-{j}.pdf" for j in PLOT_JUICE_ORDER}
    if not args.overwrite and any(p.exists() for p in outs.values()):
        raise SystemExit("Output exists; rerun with --overwrite: " + ", ".join(str(p) for p in outs.values() if p.exists()))
    out_dir.mkdir(parents=True, exist_ok=True)
    reference, _, _ = load_reference()
    device = load_device()

    # one scale for everything: 0 to the largest absorbance plotted anywhere
    lo, hi = REFERENCE_RANGE_NM
    tops = []
    for key, bands in device.items():
        tops += [b["absorbance"] + (0 if np.isnan(b["absorbance_sd"]) else b["absorbance_sd"])
                 for b in bands if lo <= b["wavelength_nm"] <= hi and not np.isnan(b["absorbance"])]
        if key in reference:
            wl, ab, _ = reference[key]
            tops.append(float(np.nanmax(ab[(wl >= lo) & (wl <= hi)])))
    y_max = max(tops)
    below_zero = sum(1 for bands in device.values() for b in bands
                     if lo <= b["wavelength_nm"] <= hi and b["absorbance"] < 0)
    print(f"common absorbance scale: 0 to {y_max:.3f}; device band values below zero (drawn at the axis): {below_zero}")

    use_report_style({'font.size': 7, 'xtick.labelsize': 6, 'ytick.labelsize': 6})
    for juice in PLOT_JUICE_ORDER:
        concs = sorted({k[2] for k in device if k[0] == juice})
        fig, axes = plt.subplots(3, len(concs), figsize=(WIDTH_IN, 3.6), sharex=True, sharey=True, squeeze=False,
                                 gridspec_kw={"hspace": 0.18, "wspace": 0.12})
        for r, batch in enumerate(BATCH_LABELS):
            for c, conc in enumerate(concs):
                ax = axes[r][c]
                key = (juice, batch, conc)
                if key not in device:
                    ax.text(0.5, 0.5, "no sample", ha="center", va="center", transform=ax.transAxes, color="0.5", fontsize=6.5)
                else:
                    wl, ab, _ = reference[key]
                    m = (wl >= lo) & (wl <= hi)
                    ax.plot(wl[m], ab[m], color=REF_COLOUR, lw=0.9, label="reference")
                    pts = [b for b in device[key] if lo <= b["wavelength_nm"] <= hi]
                    x = np.array([b["wavelength_nm"] for b in pts]); y = np.array([b["absorbance"] for b in pts])
                    e = np.array([b["absorbance_sd"] for b in pts])
                    ax.errorbar(x, y, yerr=e, fmt="o", ms=2.2, color=DEVICE_COLOUR, ecolor=DEVICE_COLOUR,
                                elinewidth=0.6, capsize=1, label="device")
                    if np.nanmax(ab[m]) >= SATURATION_ABS - 1e-9:
                        ax.text(0.97, 0.97, "ref. at limit", ha="right", va="top", transform=ax.transAxes, fontsize=5.5, color="0.35")
                ax.set_ylim(0, Y_TOP.get(juice, y_max * 1.03))
                ax.set_xlim(lo, hi)
                ax.set_xticks([500, 700])
                if r == 0:
                    ax.set_title(f"{conc:g} \\%", fontsize=7.5)
                if c == 0:
                    ax.set_ylabel(f"Batch {batch[-1]}\nabsorbance", fontsize=7)
                if r == 2:
                    ax.set_xlabel("nm", fontsize=6.5, labelpad=1)
        if juice in Y_TOP:
            clipped_dev = sum(1 for k, bands in device.items() if k[0] == juice for b in bands
                              if lo <= b["wavelength_nm"] <= hi and b["absorbance"] > Y_TOP[juice])
            clipped_ref = sum(1 for k in device if k[0] == juice and k in reference
                              and np.nanmax(reference[k][1][(reference[k][0] >= lo) & (reference[k][0] <= hi)]) > Y_TOP[juice])
            print(f"{juice}: axis 0 to {Y_TOP[juice]}; device band values above it: {clipped_dev}; reference scans reaching above it: {clipped_ref}")
        handles, labels = next((a.get_legend_handles_labels() for a in axes.flat if a.get_legend_handles_labels()[0]), ([], []))
        fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.04))
        fig.savefig(outs[juice], bbox_inches="tight", pad_inches=0.02)
        plt.close(fig)
        print("wrote", outs[juice])


if __name__ == "__main__":
    main()
