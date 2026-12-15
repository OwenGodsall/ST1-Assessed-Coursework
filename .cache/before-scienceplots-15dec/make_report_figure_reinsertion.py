"""Appendix figure: cuvette reinsertion test, mean deviation in absorbance for each reinsertion.

Reads the rig-test summary written by rig_tests.py for the 4 December blue-dye run
(src/spectrometer-data/rig-tests/reseat/rig-test-reseat-20261204-145452-summary.csv): absorbance of
every band for each of the five reinsertions (A_by_set), the mean over the five (mean_A) and the
core-band flags. Uses the bands of the test's pass rule: core bands with mean A between
RESEAT_A_MIN and RESEAT_A_MAX (from rig_tests.py). For each reinsertion it plots the deviation of A
from the five-set mean, averaged over those bands (point), with +/- 1 SD across the bands (bar).

Writes ST1-Principles-of-Sensing-Report/figures/appendix/fig-c-cuvette-reinsertion.pdf.
Refuses to overwrite unless --overwrite; --outdir writes elsewhere. Needs numpy, pandas, matplotlib.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rig_tests import RESEAT_A_MAX, RESEAT_A_MIN

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = ROOT / "src" / "spectrometer-data" / "rig-tests" / "reseat" / "rig-test-reseat-20261204-145452-summary.csv"
OUT = ROOT / "ST1-Principles-of-Sensing-Report" / "figures" / "appendix" / "fig-c-cuvette-reinsertion.pdf"


def deviations():
    s = pd.read_csv(SUMMARY)
    by_set = s[s["section"] == "A_by_set"].pivot(index="band", columns="measure", values="value").astype(float)
    mean_a = s[s["section"] == "mean_A"].set_index("band")["value"].astype(float)
    core = s[s["section"] == "core"].set_index("band")["value"] == "yes"
    bands = [b for b in by_set.index if core.get(b, False) and RESEAT_A_MIN <= mean_a[b] <= RESEAT_A_MAX]
    dev = by_set.loc[bands].sub(mean_a[bands], axis=0)  # rows bands, columns sets
    return dev, bands


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--outdir", type=Path)
    args = ap.parse_args()
    out = args.outdir / OUT.name if args.outdir else OUT
    if out.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; rerun with --overwrite: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    dev, bands = deviations()
    m, e = dev.mean(axis=0).to_numpy(), dev.std(axis=0, ddof=1).to_numpy()
    x = np.arange(1, len(m) + 1)
    print(f"bands used ({len(bands)}): {bands}")
    for i, (mi, ei) in enumerate(zip(m, e), 1):
        print(f"reinsertion {i}: mean deviation {mi:+.5f}, SD across bands {ei:.5f}")
    print(f"SD of the five mean deviations: {np.std(m, ddof=1):.5f}")

    plt.rcParams.update({"font.family": "serif",
                         "font.serif": ["Times New Roman", "TeX Gyre Termes", "Nimbus Roman", "DejaVu Serif"],
                         "font.size": 9, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
                         "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(4.2, 2.6))
    ax.axhline(0, color="0.6", lw=0.8, zorder=1)
    ax.errorbar(x, m, yerr=e, fmt="o", ms=5, color="#2F6DB5", ecolor="#2F6DB5", elinewidth=1, capsize=3, zorder=2)
    ax.set_xticks(x)
    ax.set_xlim(0.5, len(m) + 0.5)
    lim = 1.25 * np.max(np.abs(np.r_[m + e, m - e]))
    ax.set_ylim(-lim, lim)
    ax.set_xlabel("Reinsertion")
    ax.set_ylabel("Deviation from mean absorbance")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    main()
