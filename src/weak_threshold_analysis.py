"""Noise floor and absorbance limits behind the weak-count threshold.

Reads the 4x raw readings and prints Markdown tables for the project log.
Writes nothing. Needs numpy only (standard csv module for reading).

Inputs (relative to this file):
  spectrometer-data/concentration-series/raw-readings-*.csv
  spectrometer-data/juice-sessions/raw-readings-*.csv
  spectrometer-data/rig-tests/reseat/rig-test-reseat-*.csv
Only rows with integration_x == 4 and kept == 1 are used. The 19 November
files have no integration_x column (1x) and are skipped.

A "set" is one blank or sample measurement: the rows of one band that start
at repeat_index 0 and run until the next repeat_index 0 in the same file.
Noise is the standard deviation of net counts within a set (ddof = 1).

Usage: python weak_threshold_analysis.py
"""

import csv
import glob
import os
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "spectrometer-data")
PATTERNS = [
    "concentration-series/raw-readings-*.csv",
    "juice-sessions/raw-readings-*.csv",
    "rig-tests/reseat/rig-test-reseat-*.csv",
]
INTEGRATION = 4
MIN_KEPT = 4                      # sets with fewer kept readings are not used for noise
LOW_SIGNAL = 100                  # pooled noise is taken over sets with mean net below this
THRESHOLDS = [10, 20, 30, 50]     # candidate weak thresholds, net counts
BINS = [0, 25, 50, 100, 200, 500, 1000, 5000, 70000]
BLANK_FILE = "juice-sessions/raw-readings-20261202-115338.csv"   # 2 December 4x water blank
WEAK_NOW = 50                     # current WEAK_NET in the sketches


def band_order(rows):
    seen = {}
    for r in rows:
        seen[r["band"]] = int(r["wavelength_nm"])
    return sorted(seen, key=seen.get)


def load():
    files = []
    for p in PATTERNS:
        files += sorted(glob.glob(os.path.join(DATA, p)))
    sets = []       # dicts: file, label, kind, band, net (array), dark (array)
    all_rows = []
    for f in files:
        rel = os.path.relpath(f, DATA).replace(os.sep, "/")
        with open(f, newline="") as fh:
            rows = list(csv.DictReader(fh))
        if not rows or "integration_x" not in rows[0]:
            continue
        counter = defaultdict(int)
        current = {}
        for r in rows:
            band = r["band"]
            if r["repeat_index"] == "0":
                counter[band] += 1
            key = (band, counter[band])
            if key not in current:
                current[key] = {"file": rel, "label": r["label"], "kind": r["kind"],
                                "step": r.get("step", ""), "band": band,
                                "integration": r["integration_x"], "net": [], "dark": []}
            if r["integration_x"] == str(INTEGRATION) and r["kept"] == "1":
                current[key]["net"].append(int(r["net"]))
                current[key]["dark"].append(int(r["dark"]))
                all_rows.append(r)
        for s in current.values():
            if s["net"]:
                s["net"] = np.array(s["net"], float)
                s["dark"] = np.array(s["dark"], float)
                sets.append(s)
    return files, sets, all_rows


def fmt(x, nd=2):
    return f"{x:.{nd}f}"


def main():
    files, sets, rows = load()
    used_files = sorted({s["file"] for s in sets})
    order = band_order(rows)
    print(f"Files with 4x kept rows: {len(used_files)}")
    for f in used_files:
        print(f"  {f}")
    print(f"Kept 4x rows: {len(rows)}; sets: {len(sets)}")

    noise_sets = [s for s in sets if len(s["net"]) >= MIN_KEPT]
    print(f"Sets with at least {MIN_KEPT} kept readings: {len(noise_sets)}\n")

    # Table 1: noise by signal level
    print("| Mean net counts of set | Sets | Median SD | 90th percentile SD | Largest SD | Largest dark SD |")
    print("|---|---|---|---|---|---|")
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        b = [s for s in noise_sets if lo < s["net"].mean() <= hi]
        if not b:
            continue
        sd = np.array([s["net"].std(ddof=1) for s in b])
        dsd = np.array([s["dark"].std(ddof=1) for s in b])
        print(f"| {lo} to {hi} | {len(b)} | {fmt(np.median(sd))} | {fmt(np.quantile(sd, 0.9))} "
              f"| {fmt(sd.max())} | {fmt(dsd.max())} |")

    low = [s for s in noise_sets if s["net"].mean() < LOW_SIGNAL]
    var = np.array([s["net"].var(ddof=1) for s in low])
    dof = np.array([len(s["net"]) - 1 for s in low])
    pooled = float(np.sqrt((var * dof).sum() / dof.sum()))
    print(f"\nPooled SD of net counts, sets with mean below {LOW_SIGNAL}: {fmt(pooled, 3)} "
          f"({len(low)} sets, {int(dof.sum())} degrees of freedom)\n")

    # Table 2: absorbance cost of rounding and noise at each threshold
    print("| Net counts | Absorbance change for 1 count | Absorbance SD from noise |")
    print("|---|---|---|")
    for n in THRESHOLDS:
        print(f"| {n} | {fmt(np.log10(n / (n - 1)), 4)} | {fmt(0.4343 * pooled / n, 4)} |")

    # Dark counts per band
    dark = defaultdict(list)
    for r in rows:
        dark[r["band"]].append(int(r["dark"]))
    print("\n| Band | Centre (nm) | Mean dark | Largest dark |")
    print("|---|---|---|---|")
    wl = {r["band"]: r["wavelength_nm"] for r in rows}
    for b in order:
        d = np.array(dark[b])
        print(f"| {b.split('_')[0]} | {wl[b]} | {fmt(d.mean())} | {int(d.max())} |")

    # Table 3: absorbance ceiling against the 2 December 4x water blank
    blank = {s["band"]: s["net"].mean() for s in sets
             if s["file"] == BLANK_FILE and s["kind"] == "blank"}
    print(f"\nWater blank: {BLANK_FILE}, 4x, kept readings")
    print("| Band | Centre (nm) | Water net counts | " + " | ".join(f"Ceiling at {t}" for t in THRESHOLDS) + " |")
    print("|---|---|---|" + "---|" * len(THRESHOLDS))
    for b in order:
        cells = " | ".join(fmt(np.log10(blank[b] / t)) for t in THRESHOLDS)
        print(f"| {b.split('_')[0]} | {wl[b]} | {fmt(blank[b], 1)} | {cells} |")

    # Lowest set means observed, with flags below the current threshold
    print(f"\nSets with mean net counts below {WEAK_NOW}:")
    print("| File | Label | Band | Kept | Mean net | SD |")
    print("|---|---|---|---|---|---|")
    below = sorted([s for s in sets if s["net"].mean() < WEAK_NOW], key=lambda s: s["net"].mean())
    for s in below:
        sd = s["net"].std(ddof=1) if len(s["net"]) > 1 else float("nan")
        print(f"| {os.path.basename(s['file'])} | {s['label']} | {s['band'].split('_')[0]} "
              f"| {len(s['net'])} | {fmt(s['net'].mean(), 1)} | {fmt(sd)} |")


if __name__ == "__main__":
    main()
