"""Report figure: one example spectrum per juice, device against the reference spectrophotometer.

Five panels, three on top and two centred below. Each shows one 9 December sample chosen by Owen
(16 December 2026): device absorbance per band (points, +/- 1 SD of the five readings, in the juice's
colour) over the reference scan of the same sample (black line, 400 to 800 nm). NIR_855 is outside the
reference range and is not plotted. Each panel has its own absorbance scale, 0 to just above the largest
value plotted. No legend and no text in the panels: Owen describes them in the caption. Data loading is
shared with compare_reference_spectra.py and make_report_figures_reference_appendix.py.

Writes ST1-Principles-of-Sensing-Report/figures/final/fig-4-13-device-vs-reference-examples.pdf.
Refuses to overwrite unless --overwrite; --outdir writes elsewhere.
Needs numpy, matplotlib, SciencePlots and LaTeX (see report_style.py).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from report_style import three_two_axes, use_report_style
import numpy as np

from compare_reference_spectra import REFERENCE_RANGE_NM, SATURATION_ABS, load_device, load_reference
from make_report_figure_concentration import JUICE_COLOURS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ST1-Principles-of-Sensing-Report" / "figures" / "final" / "fig-4-13-device-vs-reference-examples.pdf"
EXAMPLES = [("apple", "batch 1", 50), ("orange", "batch 2", 10), ("pineapple", "batch 3", 20),
            ("blackcurrant", "batch 2", 100), ("cranberry", "batch 2", 100)]
REF_COLOUR = "black"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--outdir", type=Path)
    args = ap.parse_args()
    out = args.outdir / OUT.name if args.outdir else OUT
    if out.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; rerun with --overwrite: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    reference, _, _ = load_reference()
    device = load_device()
    lo, hi = REFERENCE_RANGE_NM

    use_report_style({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                      "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})
    fig = plt.figure(figsize=(6.0, 3.9))
    axs = three_two_axes(fig, hspace=0.55, wspace=0.38)
    for ax, (juice, batch, conc) in zip(axs, EXAMPLES):
        key = next(k for k in device if k[0] == juice and k[1] == batch and float(k[2]) == conc)
        wl, ab, ref_file = reference[key]
        m = (wl >= lo) & (wl <= hi)
        pts = [b for b in device[key] if lo <= b["wavelength_nm"] <= hi]
        x = np.array([b["wavelength_nm"] for b in pts]); y = np.array([b["absorbance"] for b in pts])
        e = np.array([b["absorbance_sd"] for b in pts])
        ax.plot(wl[m], ab[m], color=REF_COLOUR, lw=0.9, zorder=1)
        ax.errorbar(x, y, yerr=e, fmt="o", ms=3.2, color=JUICE_COLOURS[juice], ecolor=JUICE_COLOURS[juice],
                    elinewidth=0.7, capsize=1.5, zorder=2)
        top = max(np.nanmax(ab[m]), np.nanmax(y + np.nan_to_num(e)))
        ax.set_ylim(0, top * 1.08)
        ax.set_xlim(lo, hi)
        ax.set_xticks([400, 500, 600, 700, 800])
        ax.set_title(f"{juice.capitalize()}, batch {batch[-1]}, {conc:g}\\,\\%")
        ax.set_xlabel("Wavelength (nm)")
        ax.set_ylabel("Absorbance")
        print(f"{juice} {batch} {conc:g} %: {len(pts)} device bands, reference {ref_file}, "
              f"reference max {np.nanmax(ab[m]):.3f}{' (at its 3.0 limit)' if np.nanmax(ab[m]) >= SATURATION_ABS - 1e-9 else ''}, "
              f"device range {np.nanmin(y):.3f} to {np.nanmax(y):.3f}")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    main()
