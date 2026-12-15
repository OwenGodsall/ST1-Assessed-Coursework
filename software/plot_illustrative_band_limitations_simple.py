"""Simple illustrative figure: three AS7343 channels, a white LED source and an
illustrative absorbance curve, showing how band averaging changes the absorbance
the rig reports.

Every curve is modelled, not measured:
- Source: a generic white phosphor LED (no datasheet for the rig LED).
- Channels F1, F3 and F5 at the AS7343 typical peak and FWHM from datasheet
  DS001046 v6-00 (Figure 7), drawn as Gaussians with peak 1.
- Sample: an illustrative absorbance curve with a steep edge, not a measured juice.
- The vertical bar on F1 is schematic (noise is not modelled); it marks that a
  channel with almost no source light gives few counts and a noisy value.

Band value, computed as the logger does from net counts:
    A_band = -log10( integral(I0 * R * 10**-A) / integral(I0 * R) )

Run from the project root:
    .venv\\Scripts\\python.exe software/plot_illustrative_band_limitations_simple.py
Writes docs/figures/illustrative-source-filter-absorbance-simple.png and .pdf.
Refuses to overwrite existing files unless --overwrite is given.
Text is set by LaTeX in the SciencePlots style (see report_style.py), so it needs
SciencePlots and a LaTeX installation.
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from report_style import bold, heatmap_ticks, italic, use_report_style  # noqa: F401
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "figures"
STEM = "illustrative-source-filter-absorbance-simple"

WL = np.arange(370.0, 650.0 + 0.25, 0.25)  # nm

# name, typical peak (nm), typical FWHM (nm), colour, what the example shows
CHANNELS = [
    ("F1", 405, 30, "#6a3d9a", "weak source:\nfew counts, noisy"),
    ("F3", 475, 30, "#1f78b4", "edge inside band:\nreads low"),
    ("F5", 550, 35, "#2e8b57", "flat region:\nmatches"),
]


def gauss(x, mu, fwhm):
    s = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    return np.exp(-0.5 * ((x - mu) / s) ** 2)


def white_led(wl):
    blue = gauss(wl, 450, 22)
    phosphor = np.where(wl < 565, gauss(wl, 565, 106), gauss(wl, 565, 176))
    s = blue + 0.6 * phosphor
    return s / s.max()


def true_absorbance(wl):
    return 0.15 + 2.3 / (1.0 + np.exp((wl - 480.0) / 9.0))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    targets = [OUT_DIR / f"{STEM}.png", OUT_DIR / f"{STEM}.pdf"]
    existing = [p for p in targets if p.exists()]
    if existing and not args.overwrite:
        sys.exit("Refusing to overwrite: " + ", ".join(map(str, existing))
                 + ". Pass --overwrite to replace them.")

    i0 = white_led(WL)
    a_true = true_absorbance(WL)
    t_true = 10.0 ** (-a_true)

    use_report_style({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 8, 'axes.titlelocation': 'left', 'savefig.dpi': 400})
    fig, (ax_s, ax_d, ax_a, ax_m) = plt.subplots(
        4, 1, figsize=(6.0, 6.4), sharex=True,
        gridspec_kw=dict(hspace=0.45))

    # Source
    ax_s.fill_between(WL, i0, color="0.88", lw=0)
    ax_s.plot(WL, i0, color="k", lw=1.2)
    ax_s.set_title("Source: white LED")
    ax_s.set_ylabel("$I_0$")

    # Detection
    eff_max = max((i0 * gauss(WL, c, w)).max() for _, c, w, _, _ in CHANNELS)
    for name, c, w, col, _ in CHANNELS:
        r = gauss(WL, c, w)
        ax_d.plot(WL, r, color=col, lw=1.0, ls="--")
        ax_d.fill_between(WL, i0 * r / eff_max, color=col, alpha=0.45, lw=0)
        ax_d.text(c, 1.06, name, ha="center", color=col, fontsize=9)
    ax_d.text(405, 0.3, "almost\nno light", ha="center", color="#6a3d9a", fontsize=8)
    ax_d.set_ylim(0, 1.2)
    ax_d.set_title("Detection: filter (dashed) and light it receives (filled)")
    ax_d.set_ylabel("Response")

    # True absorbance
    ax_a.plot(WL, a_true, color="k", lw=1.4)
    ax_a.set_ylim(0, 2.8)
    ax_a.set_title("Sample: true absorbance (illustrative)")
    ax_a.set_ylabel("$A$")

    # Measured
    ax_m.plot(WL, a_true, color="0.6", lw=1.2)
    ax_m.text(640, 0.35, "true", ha="right", color="0.45", fontsize=8)
    print(f"{'band':5}{'A true':>8}{'A band':>8}{'diff':>8}{'rel I0':>8}")
    tops = {}
    for name, c, w, col, note in CHANNELS:
        r = gauss(WL, c, w)
        blank = np.trapezoid(i0 * r, WL)
        a_band = -np.log10(np.trapezoid(i0 * r * t_true, WL) / blank)
        a_c = float(np.interp(c, WL, a_true))
        rel = (blank / np.trapezoid(r, WL))
        tops[name] = rel
        print(f"{name:5}{a_c:8.3f}{a_band:8.3f}{a_band - a_c:8.3f}{rel:8.3f}")
        weak = name == "F1"
        ax_m.errorbar(c, a_band, xerr=w / 2, fmt="o", ms=6, capsize=3,
                      color=col, mfc="white" if weak else col, zorder=3,
                      yerr=0.35 if weak else None)
        xytext = {"F1": (380, 0.9), "F3": (505, 1.9), "F5": (550, 1.05)}[name]
        ax_m.annotate(note, xy=(c, a_band), xytext=xytext,
                      ha="center" if name == "F5" else "left", fontsize=8, color=col,
                      arrowprops=dict(arrowstyle="-", lw=0.6, color=col))
    ax_m.set_ylim(0, 2.8)
    ax_m.set_title("Measured: one value per channel")
    ax_m.set_ylabel("$A$")
    ax_m.set_xlabel("Wavelength (nm)")
    ax_m.set_xlim(WL[0], WL[-1])

    for ax in (ax_s, ax_d, ax_a, ax_m):
        ax.set_yticks([])

    OUT_DIR.mkdir(exist_ok=True)
    for p in targets:
        fig.savefig(p)
        print("wrote", p)


if __name__ == "__main__":
    main()
