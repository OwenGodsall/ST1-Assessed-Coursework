"""Plot absorbance spectra for each concentration in a concentration series.

One figure per input file. Every concentration is one line of absorbance
against band centre wavelength. Line opacity increases with concentration.

    python plot_concentration_series.py spectrometer-data/concentration-series/concentration-results-YYYYMMDD-HHMMSS.csv [...]
"""

import csv
import math
import os
import sys
from collections import defaultdict
from datetime import datetime

import matplotlib
matplotlib.use("Agg")  # file output only; avoids needing Tcl/Tk
import matplotlib.pyplot as plt

LINE_COLOUR = "#d6b62a"
ALPHA_MIN, ALPHA_MAX = 0.2, 1.0


def load(path):
    """Return (unit, {concentration: [(wavelength, A, sd_A), ...]}), sorted by wavelength."""
    series = defaultdict(list)
    unit = ""
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            unit = r["concentration_unit"]
            a = float(r["absorbance"]) if r["absorbance"] else math.nan
            sd = float(r["absorbance_sd"]) if r["absorbance_sd"] else math.nan
            series[float(r["concentration"])].append(
                (int(r["wavelength_nm"]), a, sd))
    return unit, {c: sorted(rows) for c, rows in sorted(series.items())}


def alpha_for(conc, low, high):
    if high == low:
        return ALPHA_MAX
    return ALPHA_MIN + (ALPHA_MAX - ALPHA_MIN) * (conc - low) / (high - low)


def plot(path, out_dir):
    unit, series = load(path)
    if not series:
        sys.exit(f"No rows in {path}.")
    low, high = min(series), max(series)

    fig, ax = plt.subplots(figsize=(8, 5))
    for conc, rows in series.items():
        valid = [r for r in rows if not math.isnan(r[1])]
        ax.plot([r[0] for r in valid], [r[1] for r in valid], color=LINE_COLOUR,
                alpha=alpha_for(conc, low, high), linewidth=2, marker="o", markersize=4,
                label=f"{conc:g} {unit}")

    ax.axhline(0, color="#999999", linewidth=1)
    ax.set(title=f"Absorbance spectra by concentration ({os.path.basename(path)})",
           xlabel="Band centre wavelength (nm)", ylabel="Absorbance A")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(title=f"Concentration ({unit})", frameon=False, fontsize=8,
              loc="upper left", bbox_to_anchor=(1.01, 1.0))
    fig.tight_layout()

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"concentration-plot-{stamp}.png")
    if os.path.exists(out):
        sys.exit(f"{out} already exists; not overwriting.")
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {out}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        plot(p, os.path.join(os.path.dirname(os.path.abspath(p)), "plots"))
