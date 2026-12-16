"""Report figure: mean absorbance against concentration, 9 December batches 1 to 3, one panel per juice.

Reads data/concentration-series/juice-analysis-set-20261212.csv. Band sets follow
software/juice_concentration_regression.ipynb (section 3): all 12 bands for apple, blackcurrant and
cranberry; the 10 bands without F1_405 and F2_425 for orange and pineapple. A sample's mean absorbance
is the mean over its juice's bands; samples with a weak-flagged (missing) band are left out, as in the
notebook. Each panel shows the three batches (marker shape) and one least-squares line; R^2 is printed, not drawn (16 December 2026). Device points carry +/- 1 SD error
bars over the five readings (mean of the band SDs), smaller than the markers.

--source device (default) writes ST1-Principles-of-Sensing-Report/figures/final/fig-4-10-mean-absorbance-concentration.pdf.
--source reference: the same samples, measured on the teaching-lab reference spectrophotometer, read at the
device band centres (data/reference-comparison/reference-comparison-20261212-220515.csv) and
averaged over the same band sets less NIR_855 (outside the 400 to 800 nm reference range). A scan that reaches
the instrument's 3.0 limit in any of those bands is drawn as a grey cross and left out of the fit. Reference runs in REFERENCE_EXCLUDE (apple batch 3) are left out entirely. Writes
ST1-Principles-of-Sensing-Report/figures/final/fig-4-11-mean-absorbance-concentration-reference.pdf.
Refuses to overwrite unless --overwrite; --outdir writes elsewhere. Needs numpy, pandas, scipy, matplotlib, SciencePlots and LaTeX (see report_style.py).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from report_style import bold, heatmap_ticks, italic, three_two_axes, use_report_style  # noqa: F401
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "concentration-series" / "juice-analysis-set-20261212.csv"
FINAL = ROOT / "ST1-Principles-of-Sensing-Report" / "figures" / "final"
OUT = {"device": FINAL / "fig-4-10-mean-absorbance-concentration.pdf",
       "reference": FINAL / "fig-4-11-mean-absorbance-concentration-reference.pdf"}
REFERENCE = ROOT / "data" / "reference-comparison" / "reference-comparison-20261212-220515.csv"
REF_LIMIT = 3.0
# Reference runs left out of the analysis (Owen, 15 December 2026). Apple batch 3: its own line has R^2 0.53 on the
# reference against 0.991 on the device for the same samples, so the reference scans, not the samples, are taken as faulty.
REFERENCE_EXCLUDE = [("apple", "batch 3")]
JUICES = ["apple", "orange", "pineapple", "blackcurrant", "cranberry"]
DROP_FOR = {"orange": ["F1_405", "F2_425"], "pineapple": ["F1_405", "F2_425"]}
BATCHES = ["batch 1", "batch 2", "batch 3"]
MARKERS = {"batch 1": "o", "batch 2": "s", "batch 3": "^"}
JUICE_COLOURS = {"apple": "#6B7F2A", "orange": "#D55E00", "pineapple": "#B8860B",
                 "blackcurrant": "#5B2A86", "cranberry": "#C2185B"}
KEY = ["source_file", "sample_index", "timestamp"]


def mean_absorbance():
    d = pd.read_csv(DATA)
    d = d[d["batch"].isin(BATCHES)]
    rows, dropped = [], {}
    for juice in JUICES:
        dj = d[(d["juice"] == juice) & ~d["band"].isin(DROP_FOR.get(juice, []))]
        piv = dj.pivot_table(index=KEY + ["batch", "concentration"], columns="band", values="absorbance", aggfunc="first")
        n_bands = dj["band"].nunique()
        complete = piv.notna().sum(axis=1) == n_bands
        dropped[juice] = int((~complete).sum())
        p = piv[complete]
        # SD of the mean absorbance over the five readings: mean of the band SDs (upper bound, band errors taken as
        # fully correlated; the same bound as section 3 of juice_concentration_linear_fit.ipynb)
        sd = dj.pivot_table(index=KEY + ["batch", "concentration"], columns="band", values="absorbance_sd", aggfunc="first").loc[p.index]
        rows.append(pd.DataFrame({"juice": juice, "batch": p.index.get_level_values("batch"),
                                  "concentration": p.index.get_level_values("concentration").astype(float),
                                  "mean_absorbance": p.mean(axis=1).to_numpy(),
                                  "mean_absorbance_sd": sd.mean(axis=1).to_numpy(), "n_bands": n_bands}))
    return pd.concat(rows, ignore_index=True), dropped


def reference_mean_absorbance(device_df):
    """Reference mean absorbance for the samples in device_df, over the same bands less NIR_855."""
    r = pd.read_csv(REFERENCE)
    r = r[r["band"] != "NIR_855"]
    rows = []
    for juice in JUICES:
        rj = r[(r["juice"] == juice) & ~r["band"].isin(DROP_FOR.get(juice, []))]
        piv = rj.pivot_table(index=["batch", "concentration_percent"], columns="band", values="reference_absorbance")
        for d in device_df[device_df["juice"] == juice].itertuples():
            if (juice, d.batch) in REFERENCE_EXCLUDE:
                continue
            vals = piv.loc[(d.batch, d.concentration)]
            assert vals.notna().all(), (juice, d.batch, d.concentration)
            rows.append({"juice": juice, "batch": d.batch, "concentration": d.concentration,
                         "mean_absorbance": float(vals.mean()), "n_bands": int(vals.size),
                         "saturated": bool((vals >= REF_LIMIT - 1e-9).any())})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--outdir", type=Path)
    ap.add_argument("--source", choices=["device", "reference"], default="device")
    args = ap.parse_args()
    out = args.outdir / OUT[args.source].name if args.outdir else OUT[args.source]
    if out.exists() and not args.overwrite:
        raise SystemExit(f"Output exists; rerun with --overwrite: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    df, dropped = mean_absorbance()
    df["saturated"] = False
    if args.source == "reference":
        df = reference_mean_absorbance(df)
    use_report_style({'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 9, 'axes.titlelocation': 'left', 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 8})
    fig = plt.figure(figsize=(6.0, 3.9))
    axs = three_two_axes(fig, hspace=0.55, wspace=0.38)  # three panels on top, two centred below
    for ax, juice in zip(axs, JUICES):
        dj = df[df["juice"] == juice]
        sat = dj[dj["saturated"]]
        if len(sat):
            ax.plot(sat["concentration"], sat["mean_absorbance"], "x", ms=4, color="0.55", mew=1.0, ls="none")
        dj = dj[~dj["saturated"]]
        for b in BATCHES:
            db = dj[dj["batch"] == b]
            if "mean_absorbance_sd" in db:  # device only: +/- 1 SD over the five readings (smaller than the markers)
                ax.errorbar(db["concentration"], db["mean_absorbance"], yerr=db["mean_absorbance_sd"], fmt="none",
                            ecolor=JUICE_COLOURS[juice], elinewidth=0.8, capsize=1.5, zorder=3)
            ax.plot(db["concentration"], db["mean_absorbance"], MARKERS[b], ms=4, mfc="none" if b != "batch 1" else JUICE_COLOURS[juice],
                    mec=JUICE_COLOURS[juice], mew=1.0, ls="none", label=b.capitalize(), zorder=4)
        x, y = dj["concentration"].to_numpy(), dj["mean_absorbance"].to_numpy()
        line = stats.linregress(x, y)
        k, c0, r2 = line.slope, line.intercept, line.rvalue ** 2
        xx = np.array([0, x.max()])
        ax.plot(xx, k * xx + c0, color="black", lw=0.9, zorder=0)
        ax.set_title(juice.capitalize())
        ax.set_xlim(0, None); ax.set_ylim(0, None)
        ax.set_xlabel(r"Concentration (\% juice)")
        ax.set_ylabel("Mean absorbance")
        if "mean_absorbance_sd" in dj:
            print(f"  {juice}: SD of mean absorbance over five readings, median {dj['mean_absorbance_sd'].median():.5f}, max {dj['mean_absorbance_sd'].max():.5f}")
        print(f"{args.source} {juice}: {len(dj)} samples in fit, {len(sat)} at the reference limit, {dropped[juice]} left out (weak device band); slope {k:.5f} per %, intercept {c0:.4f}, R2 {r2:.3f}")
    # no legend: Owen describes markers and lines in the caption (16 December 2026)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    main()
