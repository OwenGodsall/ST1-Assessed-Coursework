"""Settling-over-time test on the AS7343 juice rig.

Reads the four rig_tests.py warmup-mode runs of the settling test (opening water
blank, juice settling run, re-mix check, closing water blank) and writes:

    settling-absorbance-STAMP.csv   absorbance per band and time, raw and drift-corrected
    settling-summary-STAMP.csv      per-band plateau mean, end mean and drop
    settling-fit-STAMP.csv          plateau-then-decline fit on the core-band mean
    plots/settling-plot-STAMP.png   absorbance against time

Absorbance: A = -log10(net / blank). The blank for each reading is interpolated
linearly in time between the opening and closing blank means (lamp drift
correction). Raw A uses the opening blank only.

    python src/settling_analysis.py BLANK_OPEN.csv JUICE.csv REMIX.csv BLANK_CLOSE.csv [--outdir DIR]
"""

import argparse
import os
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Core bands: mean water net counts above 1000 (same rule as rig_tests.py).
CORE = ["F2_425", "FZ_450", "F3_475", "F4_515", "F5_550", "FY_555",
        "FXL_600", "F6_640", "F7_690", "NIR_855"]
PLATEAU = (60, 300)   # s, plateau window after the first reading
END = 840             # s, readings from here on are the end window


def load(path):
    d = pd.read_csv(path)
    d["t"] = d["step"].str.extract(r"(\d+)")[0].astype(int)
    d["ts"] = pd.to_datetime(d["timestamp"])
    return d


def add_absorbance(d, bo, bc, to, tc):
    f = ((d["ts"] - to) / (tc - to)).clip(0, 1)
    blank = d["band"].map(bo) * (1 - f) + d["band"].map(bc) * f
    d["A_raw"] = -np.log10(d["net"] / d["band"].map(bo))
    d["A_corr"] = -np.log10(d["net"] / blank)
    return d


def piecewise(t, y):
    """Flat until breakpoint b, then linear. Returns (b, plateau, slope, sse)."""
    best = None
    for b in t[2:-3]:
        X = np.c_[np.ones_like(t), np.clip(t - b, 0, None)]
        c = np.linalg.lstsq(X, y, rcond=None)[0]
        sse = float(((y - X @ c) ** 2).sum())
        if best is None or sse < best[3]:
            best = (float(b), float(c[0]), float(c[1]), sse)
    return best


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("blank_open"); p.add_argument("juice")
    p.add_argument("remix"); p.add_argument("blank_close")
    p.add_argument("--outdir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "spectrometer-data", "rig-tests", "settling-analysis"))
    a = p.parse_args()
    bo_d, j, rm, bc_d = map(load, (a.blank_open, a.juice, a.remix, a.blank_close))
    bo, bc = bo_d.groupby("band")["net"].mean(), bc_d.groupby("band")["net"].mean()
    to, tc = bo_d["ts"].mean(), bc_d["ts"].mean()
    j = add_absorbance(j, bo, bc, to, tc); rm = add_absorbance(rm, bo, bc, to, tc)
    j["run"], rm["run"] = "settling", "remix"
    wl = j.drop_duplicates("band").set_index("band")["wavelength_nm"].sort_values()

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(os.path.join(a.outdir, "plots"), exist_ok=True)
    out = lambda n: os.path.join(a.outdir, n)

    cols = ["run", "timestamp", "t", "band", "wavelength_nm", "net", "A_raw", "A_corr"]
    pd.concat([j, rm])[cols].to_csv(out(f"settling-absorbance-{stamp}.csv"), index=False)

    pl = j[(j.t >= PLATEAU[0]) & (j.t <= PLATEAU[1])].groupby("band")["A_corr"]
    en = j[j.t >= END].groupby("band")["A_corr"].mean()
    summ = pd.DataFrame({"wavelength_nm": wl, "core": pd.Series(wl.index.isin(CORE), index=wl.index),
                         "plateau_mean": pl.mean(), "plateau_sd": pl.std(),
                         "end_mean": en, "drop": en - pl.mean(),
                         "remix_mean": rm.groupby("band")["A_corr"].mean(),
                         "blank_change_pct": (bc / bo - 1) * 100}).loc[wl.index]
    summ.round(5).to_csv(out(f"settling-summary-{stamp}.csv"), index_label="band")

    m = j[j.band.isin(CORE)].groupby("t")["A_corr"].mean()
    t, y = m.index.values.astype(float), m.values
    b, plat, slope, sse = piecewise(t, y)
    lin = np.polyfit(t, y, 1); sse_lin = float(((y - np.polyval(lin, t)) ** 2).sum())
    fit = pd.DataFrame([{"breakpoint_s": b, "plateau_A": plat, "slope_A_per_min": slope * 60,
                         "sse_piecewise": sse, "sse_single_line": sse_lin,
                         "first_reading_A": y[0], "end_A": y[-1]}])
    fit.round(6).to_csv(out(f"settling-fit-{stamp}.csv"), index=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [3, 2]})
    cmap = plt.get_cmap("viridis")
    for i, band in enumerate(wl.index):
        s = j[j.band == band].sort_values("t")
        ax1.plot(s.t / 60, s.A_corr - summ.loc[band, "plateau_mean"], lw=1,
                 color=cmap(i / (len(wl) - 1)), label=f"{wl[band]} nm")
    ax1.axhline(0, color="0.6", lw=0.8)
    ax1.set_xlabel("Time after start of settling run (min)")
    ax1.set_ylabel("A minus plateau mean (60–300 s)")
    ax1.set_title("Change in absorbance per band (drift-corrected)")
    ax1.legend(fontsize=7, ncol=2, frameon=False)
    ax2.plot(t / 60, y, "o", ms=3, color="#b9d62a", label="Settling run, core-band mean")
    tt = np.linspace(t.min(), t.max(), 200)
    ax2.plot(tt / 60, plat + slope * np.clip(tt - b, 0, None), color="0.3", lw=1,
             label=f"Fit: flat to {b/60:.0f} min, then {slope*60:+.4f} per min")
    mr = rm[rm.band.isin(CORE)].groupby("t")["A_corr"].mean()
    ax2.plot((t.max() + 120 + mr.index.values) / 60, mr.values, "s", ms=3, color="#d95f02",
             label="After re-mix")
    ax2.set_xlabel("Time (min)"); ax2.set_ylabel("Mean absorbance, core bands")
    ax2.set_title("Core-band mean and fit"); ax2.legend(fontsize=7, frameon=False)
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    png = out(f"plots/settling-plot-{stamp}.png")
    fig.savefig(png, dpi=150); plt.close(fig)

    print(fit.round(4).to_string(index=False))
    print(summ[["wavelength_nm", "plateau_sd", "drop", "remix_mean", "blank_change_pct"]].round(4).to_string())
    print("Saved", png)


if __name__ == "__main__":
    main()
