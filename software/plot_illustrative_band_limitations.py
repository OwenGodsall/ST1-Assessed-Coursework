"""Illustrative figure: how the source spectrum, the filter channel widths and the
true absorbance spectrum combine into the per-band absorbance the rig reports.

Every curve here is modelled, not measured:
- Source: a generic white phosphor LED (blue peak near 450 nm, broad phosphor
  band). The rig LED has no datasheet, so this is a typical shape, not its spectrum.
- Channels: AS7343 typical peak wavelengths and FWHM from the ams OSRAM datasheet
  DS001046 v6-00 (Figure 7), drawn as Gaussians normalised to a peak of 1. Real
  filters are not Gaussian, have different peak responsivities and leak out of band.
- Sample: an illustrative absorbance curve (high in the blue, a steep edge, a
  weak band near 665 nm). It is not one of the measured juices.

The band value is computed the way the logger computes absorbance from net counts:
    A_band = -log10( integral(I0 * R * 10**-A) / integral(I0 * R) )
which is the absorbance of the band-averaged transmittance, weighted by source
times filter.

Run from the project root:
    .venv\\Scripts\\python.exe software/plot_illustrative_band_limitations.py
Writes docs/figures/illustrative-source-filter-absorbance.png and .pdf. Refuses to
overwrite existing files unless --overwrite is given.
Text is set by LaTeX in the SciencePlots style (see report_style.py), so it needs
SciencePlots and a LaTeX installation.
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from report_style import bold, heatmap_ticks, italic, use_report_style  # noqa: F401
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "figures"
STEM = "illustrative-source-filter-absorbance"

WL = np.arange(350.0, 900.0 + 0.25, 0.25)  # nm

# AS7343: channel, typical peak wavelength (nm), typical FWHM (nm).
# Source: ams OSRAM AS7343 datasheet DS001046 v6-00, Figure 7.
CHANNELS = [
    ("F1", 405, 30), ("F2", 425, 22), ("FZ", 450, 55), ("F3", 475, 30),
    ("F4", 515, 40), ("F5", 550, 35), ("FY", 555, 100), ("FXL", 600, 80),
    ("F6", 640, 50), ("F7", 690, 55), ("F8", 745, 60), ("NIR", 855, 54),
]

# Fraction of the brightest channel's mean source intensity below which a
# channel is marked source-limited. Illustrative choice, not the logger's rule
# (the logger excludes a band when net counts fall below 50).
SOURCE_LIMIT = 0.05

FOCAL = "#1f5fa8"
GREY = "#6B6B6B"


def gauss(x, mu, fwhm):
    s = fwhm / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    return np.exp(-0.5 * ((x - mu) / s) ** 2)


def white_led(wl):
    """Generic white phosphor LED: narrow blue pump plus a broad, skewed phosphor band."""
    blue = gauss(wl, 450, 22)
    phosphor = np.where(wl < 565, gauss(wl, 565, 106), gauss(wl, 565, 176))
    s = blue + 0.6 * phosphor
    return s / s.max()


def true_absorbance(wl):
    """Illustrative juice-like absorbance: strong blue absorption, steep edge, weak red band."""
    edge = 2.3 / (1.0 + np.exp((wl - 495.0) / 9.0))
    band = 0.35 * gauss(wl, 665, 90)
    baseline = 0.08 + 0.10 * (900.0 - wl) / 550.0
    return baseline + edge + band


def wavelength_colour(nm):
    """Approximate visible colour of a wavelength, darkened for contrast on white."""
    if nm < 440:
        r, g, b = (440 - nm) / 60, 0.0, 1.0
    elif nm < 490:
        r, g, b = 0.0, (nm - 440) / 50, 1.0
    elif nm < 510:
        r, g, b = 0.0, 1.0, (510 - nm) / 20
    elif nm < 580:
        r, g, b = (nm - 510) / 70, 1.0, 0.0
    elif nm < 645:
        r, g, b = 1.0, (645 - nm) / 65, 0.0
    elif nm <= 780:
        r, g, b = 1.0, 0.0, 0.0
    else:
        return (0.25, 0.25, 0.25)
    k = 0.62  # darken so every colour reaches about 3:1 on white
    return (r * k, g * k, b * k)


def compute():
    i0 = white_led(WL)
    a_true = true_absorbance(WL)
    t_true = 10.0 ** (-a_true)
    rows = []
    for name, centre, fwhm in CHANNELS:
        r = gauss(WL, centre, fwhm)
        blank = np.trapezoid(i0 * r, WL)
        sample = np.trapezoid(i0 * r * t_true, WL)
        a_band = -np.log10(sample / blank)
        mean_source = blank / np.trapezoid(r, WL)
        centroid = np.trapezoid(WL * i0 * r, WL) / blank
        a_at_centre = float(np.interp(centre, WL, a_true))
        rows.append(dict(name=name, centre=centre, fwhm=fwhm, r=r,
                         a_band=a_band, a_centre=a_at_centre,
                         mean_source=mean_source, centroid=centroid))
    top = max(row["mean_source"] for row in rows)
    for row in rows:
        row["rel_source"] = row["mean_source"] / top
        row["limited"] = row["rel_source"] < SOURCE_LIMIT
    return i0, a_true, rows


def draw(i0, a_true, rows):
    use_report_style({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'legend.fontsize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'axes.titlelocation': 'left', 'savefig.dpi': 400})
    fig, axes = plt.subplots(
        5, 1, figsize=(7.2, 9.6), sharex=True,
        gridspec_kw=dict(height_ratios=[1.0, 1.35, 0.95, 1.4, 0.7], hspace=0.42))
    ax_s, ax_d, ax_a, ax_r, ax_e = axes

    # a: source
    ax_s.fill_between(WL, i0, color="0.85", lw=0)
    ax_s.plot(WL, i0, color="k", lw=1.2)
    weak = i0 < SOURCE_LIMIT
    ax_s.fill_between(WL, 0, 1.08, where=weak, color=GREY, alpha=0.12, lw=0)
    ax_s.set_ylim(0, 1.1)
    ax_s.set_ylabel("Relative\nintensity, $I_0$")
    ax_s.set_title("Source: a white LED puts little light below about 420 nm "
                   "or beyond about 750 nm")
    ax_s.annotate("blue LED peak", xy=(455, 0.95), xytext=(475, 0.88), fontsize=8,
                  arrowprops=dict(arrowstyle="-", lw=0.6, color=GREY))
    ax_s.annotate("phosphor emission", xy=(600, 0.52), xytext=(640, 0.82), fontsize=8,
                  arrowprops=dict(arrowstyle="-", lw=0.6, color=GREY))
    ax_s.text(890, 0.35, f"shaded: $I_0 < {SOURCE_LIMIT * 100:.0f}$\\% of peak",
              ha="right", fontsize=8, color=GREY)

    # b: detection, filter alone (line) and source x filter (fill)
    eff_max = max((i0 * row["r"]).max() for row in rows)
    for k, row in enumerate(rows):
        c = wavelength_colour(row["centre"])
        ax_d.plot(WL, row["r"], color=c, lw=0.8)
        ax_d.fill_between(WL, i0 * row["r"] / eff_max, color=c, alpha=0.35, lw=0)
        y = 1.04 if k % 2 == 0 else 1.17
        ax_d.text(row["centre"], y, row["name"], ha="center", fontsize=7, color=c)
    ax_d.set_ylim(0, 1.7)
    ax_d.set_ylabel("Relative\nresponse")
    ax_d.set_title("Detection: each channel sees source × filter, "
                   "not the filter alone")
    ax_d.legend(handles=[Line2D([], [], color="k", lw=0.8),
                         Patch(facecolor="0.6", alpha=0.6)],
                labels=["filter response, $R$ (peak = 1)",
                        "source × filter, $I_0 R$ (shared scale)"],
                loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.02))

    # c: true absorbance
    ax_a.plot(WL, a_true, color="k", lw=1.4)
    ax_a.set_ylim(0, 2.8)
    ax_a.set_ylabel("True\nabsorbance")
    ax_a.set_title("Sample: true absorbance (illustrative) with a steep edge "
                   "near 495 nm and a weak band near 665 nm")

    # d: result
    ax_r.axhspan(2.0, 2.8, color=GREY, alpha=0.10, lw=0)
    ax_r.plot(WL, a_true, color="k", lw=1.2, zorder=1)
    for row in rows:
        lim = row["limited"]
        ax_r.errorbar(row["centre"], row["a_band"], xerr=row["fwhm"] / 2,
                      fmt="o", ms=5, capsize=2, elinewidth=0.9, zorder=3,
                      color=GREY if lim else FOCAL,
                      mfc="white" if lim else FOCAL)
    ax_r.set_ylim(0, 2.8)
    ax_r.set_ylabel("Absorbance")
    ax_r.set_title("Result: band values flatten the edge and are unreliable "
                   "where the source is weak")
    ax_r.legend(handles=[
        Line2D([], [], color="k", lw=1.2),
        Line2D([], [], color=FOCAL, marker="o", ls="", ms=5),
        Line2D([], [], color=GREY, marker="o", mfc="white", ls="", ms=5),
        Patch(facecolor=GREY, alpha=0.2)],
        labels=["true absorbance",
                "band value at nominal centre (bar: FWHM)",
                "band value, source-limited",
                "$A > 2$: under 1 \\% transmitted, near noise floor"],
        loc="center right", bbox_to_anchor=(1.0, 0.45))
    f3 = next(r for r in rows if r["name"] == "F3")
    ax_r.annotate("edge inside the band:\nA biased low",
                  xy=(f3["centre"] + 4, f3["a_band"] - 0.05), xytext=(358, 0.75), fontsize=8,
                  arrowprops=dict(arrowstyle="-", lw=0.6, color=GREY))

    # e: residual
    for row in rows:
        lim = row["limited"]
        d = row["a_band"] - row["a_centre"]
        ax_e.vlines(row["centre"], 0, d, color=GREY if lim else FOCAL, lw=1.4)
        ax_e.plot(row["centre"], d, "o", ms=4, color=GREY if lim else FOCAL,
                  mfc="white" if lim else FOCAL)
    ax_e.axhline(0, color="k", lw=0.6)
    ax_e.set_ylabel("Band − true\nat centre")
    ax_e.set_xlabel("Wavelength (nm)")
    ax_e.set_xlim(WL[0], WL[-1])
    lo = min(r["a_band"] - r["a_centre"] for r in rows)
    hi = max(r["a_band"] - r["a_centre"] for r in rows)
    ax_e.set_ylim(min(lo, 0) * 1.15 - 0.05, max(hi, 0) * 1.15 + 0.05)

    for ax, letter in zip(axes, "abcde"):
        ax.text(-0.1, 1.04, bold(letter), transform=ax.transAxes,
                fontsize=10, va="bottom")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--overwrite", action="store_true",
                        help="replace existing figure files")
    args = parser.parse_args()

    targets = [OUT_DIR / f"{STEM}.png", OUT_DIR / f"{STEM}.pdf"]
    existing = [p for p in targets if p.exists()]
    if existing and not args.overwrite:
        sys.exit("Refusing to overwrite: " + ", ".join(str(p) for p in existing)
                 + ". Pass --overwrite to replace them.")

    i0, a_true, rows = compute()
    print(f"{'band':5}{'centre':>7}{'FWHM':>6}{'rel I0':>8}{'centroid':>10}"
          f"{'A true':>8}{'A band':>8}{'diff':>8}  flag")
    for r in rows:
        print(f"{r['name']:5}{r['centre']:7d}{r['fwhm']:6d}{r['rel_source']:8.3f}"
              f"{r['centroid']:10.1f}{r['a_centre']:8.3f}{r['a_band']:8.3f}"
              f"{r['a_band'] - r['a_centre']:8.3f}  "
              f"{'source-limited' if r['limited'] else ''}")

    fig = draw(i0, a_true, rows)
    OUT_DIR.mkdir(exist_ok=True)
    for p in targets:
        fig.savefig(p)
        print("wrote", p)


if __name__ == "__main__":
    main()
