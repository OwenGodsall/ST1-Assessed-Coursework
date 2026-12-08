"""Plot absorbance spectra and net counts from a logger session.

    python plot_spectra.py spectrometer-data/juice-sessions/absorbance-results-YYYYMMDD-HHMMSS.csv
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

COLOURS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
MARKERS = ["o", "s", "^", "D", "v", "P"]


def load(path):
    """{label: [(wavelength, blank_net, sample_net, A, sd_A), ...]} sorted by wavelength."""
    data = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            data[r["label"]].append((int(r["wavelength_nm"]), float(r["blank_mean_net"]),
                                     float(r["sample_mean_net"]), float(r["absorbance"]),
                                     float(r["absorbance_sd"])))
    return {label: sorted(rows) for label, rows in data.items()}


def main(path):
    data = load(path)
    fig, (ax_a, ax_n) = plt.subplots(1, 2, figsize=(12, 4.8))

    for i, (label, rows) in enumerate(data.items()):
        style = dict(color=COLOURS[i], marker=MARKERS[i], markersize=7, linewidth=2)
        valid = [r for r in rows if not math.isnan(r[3])]
        ax_a.errorbar([r[0] for r in valid], [r[3] for r in valid],
                      yerr=[r[4] for r in valid], capsize=3, label=label, **style)
        ax_n.plot([r[0] for r in rows], [r[2] for r in rows], label=label, **style)

    blank = next(iter(data.values()))
    ax_n.plot([r[0] for r in blank], [r[1] for r in blank], color="#52514e",
              linestyle="--", marker="o", linewidth=2, label="water blank")
    ax_n.axhline(50, color="#e34948", linewidth=1, linestyle=":")
    ax_n.text(745, 55, "weak threshold (50)", ha="right", va="bottom", fontsize=8)

    ax_a.axhline(0, color="#999999", linewidth=1)
    ax_a.set(title="Absorbance against water (excluded bands omitted)",
             xlabel="Band centre wavelength (nm)", ylabel="Absorbance A")
    ax_n.set(title="Mean net counts per band", xlabel="Band centre wavelength (nm)",
             ylabel="Net counts (log scale)", yscale="log")
    for ax in (ax_a, ax_n):
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    ax_a.legend(frameon=False, fontsize=9, loc="upper left")
    ax_n.legend(frameon=False, fontsize=9, loc="lower center")
    fig.tight_layout()

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    plot_dir = os.path.join(os.path.dirname(os.path.abspath(path)), "plots")
    os.makedirs(plot_dir, exist_ok=True)
    out = os.path.join(plot_dir, f"spectra-plot-{stamp}.png")
    if os.path.exists(out):
        sys.exit(f"{out} already exists; not overwriting.")
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")


if __name__ == "__main__":
    main(sys.argv[1])
