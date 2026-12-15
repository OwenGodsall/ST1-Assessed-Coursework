"""Labelled cutaway of the final optical setup (report figure 3.2).

Input:  ST1-Principles-of-Sensing-Report/figures/as-found/fig-3-2-optical-setup-v13-cutaway.png
        (OpenSCAD 2021.01 view of hardware/cad/juice-spectrometer-optical-box-v13.scad, cropped).
Output: ST1-Principles-of-Sensing-Report/figures/final/fig-3-2-optical-setup-lettered.png (300 dpi) and .pdf
        (default, --labels letters: parts marked A to G along the light path; tunnels and apertures grouped, named in the caption), or
        fig-3-2-optical-setup.png and .pdf (--labels text: part names written on the figure).
Refuses to overwrite existing outputs unless run with --overwrite.

Part names and sizes are from the comments in the .scad file: 10 mm LED in its bore, tunnel A, 4 mm apertures
either side of the cuvette well, 12 x 12 mm cuvette with a 10 mm path, tunnel B, 6 mm sensor window, AS7343 board
held by posts on the rear cap. Label anchor points are pixel positions in the input image.
Needs numpy and matplotlib.
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "ST1-Principles-of-Sensing-Report" / "figures"
SRC = FIGS / "as-found" / "fig-3-2-optical-setup-v13-cutaway.png"
OUT = {"text": FIGS / "final" / "fig-3-2-optical-setup",
       "letters": FIGS / "final" / "fig-3-2-optical-setup-lettered"}

WIDTH_IN = 6.0  # close to the report text width
FONT_PT = 9

# (label, anchor x, anchor y, text x, text y) in input-image pixels; text may lie outside the image.
# (label, [anchor points], text x, text y) in input-image pixels; text may lie outside the image.
# In order of first encounter along the light path; letters A to G follow this order.
# The two tunnels and the two apertures share one label each.
LABELS = [
    ("White LED, 10 mm",     [(175, 440)],               140, -70),
    ("Tunnels",              [(290, 520), (562, 560)],   430, 1060),
    ("4 mm apertures",       [(368, 478), (512, 500)],   330, -70),
    ("Cuvette, 10 mm path",  [(430, 200)],               560, -70),
    ("6 mm sensor window",   [(607, 540)],               760, 1060),
    ("AS7343 board",         [(690, 650)],               975, 1060),
    ("Support post",         [(860, 548)],               950, -70),
]
LETTERS = "ABCDEFG"


def white_background(img):
    """Replace the flat OpenSCAD background colour with white."""
    rgb = img[..., :3].astype(float)
    if img.dtype.kind != "f":
        rgb = rgb / 255.0
    bg = rgb[2, 2]
    mask = np.abs(rgb - bg).sum(axis=-1) < 0.05
    out = img[..., :3].copy()
    out[mask] = 1.0 if out.dtype.kind == "f" else 255
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--labels", choices=["letters", "text"], default="letters")
    args = ap.parse_args()
    out = OUT[args.labels]
    outs = [out.with_suffix(".png"), out.with_suffix(".pdf")]
    if not args.overwrite and any(p.exists() for p in outs):
        raise SystemExit(f"Output exists; rerun with --overwrite: {[str(p) for p in outs if p.exists()]}")
    out.parent.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "TeX Gyre Termes", "Nimbus Roman", "DejaVu Serif"],
        "font.size": FONT_PT,
        "pdf.fonttype": 42,
    })
    img = white_background(plt.imread(SRC))
    h, w = img.shape[:2]
    top, bottom = 120, 120  # pixel margins for labels
    fig_h = WIDTH_IN * (h + top + bottom) / w
    fig, ax = plt.subplots(figsize=(WIDTH_IN, fig_h))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.imshow(img, interpolation="lanczos")
    ax.set_xlim(0, w)
    ax.set_ylim(h + bottom, -top)
    ax.axis("off")

    for i, (text, anchors, tx, ty) in enumerate(LABELS):
        if args.labels == "letters":
            text = LETTERS[i]
        ax.text(tx, ty, text, ha="center", va="bottom" if ty < 0 else "top",
                fontweight="bold" if args.labels == "letters" else "normal",
                fontsize=FONT_PT + 1 if args.labels == "letters" else FONT_PT)
        for x, y in anchors:
            ax.annotate(
                "", xy=(x, y), xytext=(tx, ty + (6 if ty < 0 else -6)),
                arrowprops=dict(arrowstyle="-", lw=0.7, color="black", shrinkA=0, shrinkB=0,
                                path_effects=[patheffects.withStroke(linewidth=2.0, foreground="white")]),
            )
            ax.plot(x, y, "o", ms=2.5, color="black", mec="white", mew=0.6)

    # direction of light travel, in the top margin between the cuvette and support-post labels
    ax.annotate("", xy=(860, -40), xytext=(660, -40),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color="0.25"))
    ax.text(760, -50, "Light path", ha="center", va="bottom", color="0.25")

    for p in outs:
        fig.savefig(p, dpi=300)
        print("wrote", p)


if __name__ == "__main__":
    main()
