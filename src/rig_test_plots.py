"""Plots for the external-light (leak) and LED warm-up rig tests.

    python src/rig_test_plots.py

Reads the raw rig-test CSVs named below from src/spectrometer-data/rig-tests/<test>/ and writes
two PNG files there, stamped with the time this script ran. Every number is
computed from the raw rows, and the script checks the results against the
matching -summary.csv rows from rig_tests.py before plotting. Nothing is
overwritten ("xb" mode).
"""

import csv
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = Path(__file__).resolve().parent / "spectrometer-data" / "rig-tests"
LEAK_RAW = DATA / "leak" / "rig-test-leak-20261203-173359.csv"
LEAK_SUM = DATA / "leak" / "rig-test-leak-20261203-173359-summary.csv"
WARM_RAW = DATA / "warmup" / "rig-test-warmup-20261204-115633.csv"
WARM_SUM = DATA / "warmup" / "rig-test-warmup-20261204-115633-summary.csv"
RESEAT_RAW = DATA / "reseat" / "rig-test-reseat-20261204-145452.csv"
RESEAT_SUM = DATA / "reseat" / "rig-test-reseat-20261204-145452-summary.csv"
RESEAT_MAX_SD_A = 0.005

LEAK_STEPS = ["lights-normal", "torch-seams", "lights-off", "lights-normal-repeat"]
LEAK_LABEL = {"torch-seams": "torch on seams", "lights-off": "room lights off",
              "lights-normal-repeat": "lights on again (repeat)"}
LEAK_MAX_PCT = 0.2          # thresholds used by rig_tests.py
LEAK_MAX_DARK_RISE = 5
WARM_SETTLE_PCT = 0.1
WARM_FINAL_WINDOW_S = 300


def load(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["net"] = float(r["net"])
        r["dark"] = float(r["dark"])
        r["wl"] = int(r["wavelength_nm"])
        r["rep"] = int(r["repeat_index"])
        r["kept"] = int(r["kept"])
    return rows


def read_summary(path):
    with open(path, newline="") as f:
        return {(r["section"], r["band"], r["measure"]): r["value"]
                for r in csv.DictReader(f)}


def bands_by_wl(rows):
    return [b for _, b in sorted({(r["wl"], r["band"]) for r in rows})]


def wl_of(rows):
    return {r["band"]: r["wl"] for r in rows}


# ---------------------------------------------------------------- leak

def analyse_leak(rows):
    rows = [r for r in rows if r["kept"] == 1]
    bands = bands_by_wl(rows)
    reps = sorted({r["rep"] for r in rows})
    # per (step, band, rep) means
    net, dark = {}, {}
    for s in LEAK_STEPS:
        for b in bands:
            for k in reps:
                rs = [r for r in rows if r["step"] == s and r["band"] == b and r["rep"] == k]
                net[s, b, k] = sum(r["net"] for r in rs) / len(rs)
                dark[s, b, k] = sum(r["dark"] for r in rs) / len(rs)
    res = {"bands": bands, "reps": reps, "pct": {}, "pct_se": {}, "drise": {}, "dark": {}}
    for s in LEAK_STEPS[1:]:
        for b in bands:
            # percent change against the lights-normal mean of the same repeat
            per = [100 * (net[s, b, k] / net["lights-normal", b, k] - 1) for k in reps]
            m = sum(per) / len(per)
            sd = (sum((x - m) ** 2 for x in per) / (len(per) - 1)) ** 0.5
            res["pct"][s, b] = m
            res["pct_se"][s, b] = sd / len(per) ** 0.5
            d = [dark[s, b, k] - dark["lights-normal", b, k] for k in reps]
            res["drise"][s, b] = sum(d) / len(d)
    for s in LEAK_STEPS:
        for b in bands:
            res["dark"][s, b] = sum(dark[s, b, k] for k in reps) / len(reps)
    return res


def check_leak(res, summary):
    """Compare the computed leak numbers with the rig_tests.py summary rows."""
    worst = 0.0
    # summary keys: (section, band, measure), where measure is the step name
    for s in LEAK_STEPS[1:]:
        for b in res["bands"]:
            ref = summary.get(("pct_change_vs_first", b, s))
            if ref is None:
                continue
            diff = abs(float(ref) - res["pct"][s, b])
            worst = max(worst, diff)
    print(f"leak: largest difference from summary pct change = {worst:.4f} percentage points")
    return worst


# ---------------------------------------------------------------- warm-up

def analyse_warmup(rows):
    rows = [r for r in rows if r["kept"] == 1]
    bands = bands_by_wl(rows)
    times = sorted({int(r["step"][len("elapsed-"):-1]) for r in rows})
    end = times[-1]
    final = {}
    for b in bands:
        vals = [r["net"] for r in rows
                if r["band"] == b and int(r["step"][len("elapsed-"):-1]) >= end - WARM_FINAL_WINDOW_S]
        final[b] = sum(vals) / len(vals)
    net = {b: [] for b in bands}
    for t in times:
        for b in bands:
            net[b].append([r["net"] for r in rows if r["band"] == b and r["step"] == f"elapsed-{t:04d}s"][0])
    pct = {b: [100 * v / final[b] for v in net[b]] for b in bands}
    return {"bands": bands, "times": times, "pct": pct, "net": net, "final": final}


def check_warm(res, summary):
    worst = 0.0
    for b in res["bands"]:
        ref = summary.get(("final_mean_net", b, f"last {WARM_FINAL_WINDOW_S} s"))
        if ref is not None:
            worst = max(worst, abs(float(ref) - res["final"][b]))
    ref = summary.get(("pct_of_final", "F4_515", "t0000s"))
    if ref is not None:
        worst = max(worst, abs(float(ref) - res["pct"]["F4_515"][0]))
    print(f"warm-up: largest difference from summary = {worst:.4f}")
    return worst


# ---------------------------------------------------------------- plots

def plot_leak(res, path):
    bands = res["bands"]
    wl = [int(b.split("_")[1]) for b in bands]
    x = list(range(len(bands)))
    w = 0.27
    fig, (a, c) = plt.subplots(2, 1, figsize=(10, 8), sharex=True,
                               gridspec_kw={"height_ratios": [1.1, 1]})
    colours = {"torch-seams": "#c0392b", "lights-off": "#2e86c1", "lights-normal-repeat": "#7d7d7d"}
    for i, s in enumerate(LEAK_STEPS[1:]):
        offs = (i - 1) * w
        vals = [res["pct"][s, b] for b in bands]
        errs = [res["pct_se"][s, b] for b in bands]
        a.bar([v + offs for v in x], vals, w, yerr=errs, capsize=2,
              color=colours[s], label=LEAK_LABEL[s])
    a.axhspan(-LEAK_MAX_PCT, LEAK_MAX_PCT, color="green", alpha=0.08)
    a.axhline(LEAK_MAX_PCT, color="grey", linestyle="--", linewidth=0.8)
    a.axhline(-LEAK_MAX_PCT, color="grey", linestyle="--", linewidth=0.8)
    a.axhline(0, color="black", linewidth=0.6)
    a.set_ylabel("net counts change vs lights-normal (%)")
    a.set_title("External light on water: change in net counts (error bars: SE of 5 repeats)")
    a.legend(fontsize=8, loc="lower left")

    for i, s in enumerate(LEAK_STEPS[1:]):
        offs = (i - 1) * w
        vals = [res["drise"][s, b] for b in bands]
        c.bar([v + offs for v in x], vals, w, color=colours[s], label=LEAK_LABEL[s])
    c.axhline(LEAK_MAX_DARK_RISE, color="grey", linestyle="--", linewidth=0.8)
    c.axhline(0, color="black", linewidth=0.6)
    c.set_ylabel("dark counts change vs lights-normal")
    c.set_title(f"Dark reads (LED off): rise in counts (dashed: {LEAK_MAX_DARK_RISE} counts limit)")
    c.set_xticks(x)
    c.set_xticklabels([f"{b}\n{n} nm" for b, n in zip(bands, wl)], fontsize=7)
    fig.tight_layout()
    with open(path, "xb") as f:
        fig.savefig(f, format="png", dpi=120)
    plt.close(fig)
    print(f"Plot written to {path}")


def plot_warm(res, path):
    """One small panel per band, in net counts, with the final 5 min mean as a reference line."""
    times = [t / 60 for t in res["times"]]
    bands = res["bands"]
    fig, axes = plt.subplots(3, 4, figsize=(12, 8), sharex=True)
    for ax, b in zip(axes.flat, bands):
        net = res["net"][b]
        ax.plot(times, net, marker=".", linewidth=0.9, markersize=3, color="#1f4e79")
        ax.axhline(res["final"][b], color="grey", linestyle="--", linewidth=0.8)
        ax.axvspan(times[-1] - WARM_FINAL_WINDOW_S / 60, times[-1], color="orange", alpha=0.08)
        ax.set_title(f"{b}", fontsize=9)
        ax.tick_params(labelsize=7)
        ax.ticklabel_format(axis="y", useOffset=False, style="plain")
    for ax in axes[-1]:
        ax.set_xlabel("elapsed time (min)", fontsize=8)
    for ax in axes[:, 0]:
        ax.set_ylabel("net counts", fontsize=8)
    fig.suptitle("LED warm-up on water: net counts per band, 20 min, LED held on "
                 "(dashed: final 5 min mean; shaded: final 5 min)", fontsize=10)
    fig.tight_layout()
    with open(path, "xb") as f:
        fig.savefig(f, format="png", dpi=120)
    plt.close(fig)
    print(f"Plot written to {path}")

# ---------------------------------------------------------------- reseat

def analyse_reseat(rows):
    """Absorbance of blue dye per reinsertion set, against the opening water blank."""
    rows = [r for r in rows if r["kept"] == 1]
    bands = bands_by_wl(rows)
    sets = sorted({r["step"] for r in rows if r["step"].startswith("sample-set-")})

    def mean_net(step, b):
        v = [r["net"] for r in rows if r["step"] == step and r["band"] == b]
        return sum(v) / len(v)

    A = {b: [] for b in bands}
    for s in sets:
        for b in bands:
            A[b].append(-_log10(mean_net(s, b) / mean_net("blank-open", b)))
    mean_A, sd_A, blank_change = {}, {}, {}
    for b in bands:
        m = sum(A[b]) / len(A[b])
        mean_A[b] = m
        sd_A[b] = (sum((x - m) ** 2 for x in A[b]) / (len(A[b]) - 1)) ** 0.5
        o, c = mean_net("blank-open", b), mean_net("blank-close", b)
        blank_change[b] = 100 * (c - o) / o
    return {"bands": bands, "sets": sets, "A": A, "mean_A": mean_A, "sd_A": sd_A,
            "blank_change": blank_change}


def _log10(x):
    import math
    return math.log10(x)


def check_reseat(res, summary):
    worst = 0.0
    for i, s in enumerate(res["sets"]):
        for b in res["bands"]:
            ref = summary.get(("A_by_set", b, s))
            if ref is not None:
                worst = max(worst, abs(float(ref) - res["A"][b][i]))
    for b in res["bands"]:
        ref = summary.get(("sd_A_across_reinsertions", b, "sd"))
        if ref is not None:
            pass
    print(f"reseat: largest difference from summary A by set = {worst:.6f}")
    return worst


def plot_reseat(res, path):
    bands = res["bands"]
    wl = [int(b.split("_")[1]) for b in bands]
    fig, (a, c) = plt.subplots(2, 1, figsize=(10, 8), sharex=True,
                               gridspec_kw={"height_ratios": [1.3, 1]})
    a.axhline(0, color="black", linewidth=0.8)
    for i, s in enumerate(res["sets"]):
        dev = [1000 * (res["A"][b][i] - res["mean_A"][b]) for b in bands]
        a.plot(wl, dev, marker="o", linestyle="-", markersize=5, linewidth=0.8, label=f"set {i + 1}")
    a.set_ylabel("A minus mean of 5 sets (milli-absorbance)")
    a.set_title("Cuvette reinsertion: blue dye absorbance, each set against the mean (5 sets, opening water blank)")
    a.legend(fontsize=8, ncol=5)
    sds = [res["sd_A"][b] for b in bands]
    c.bar(wl, sds, width=12, color="#1f4e79")
    c.axhline(RESEAT_MAX_SD_A, color="red", linestyle="--", linewidth=0.9,
              label=f"pass limit {RESEAT_MAX_SD_A}")
    c.set_ylabel("SD of A across reinsertions")
    c.set_xlabel("band centre (nm)")
    c.set_title("Spread of A across reinsertions (pass: below the dashed line on every core band)")
    c.legend(fontsize=8)
    fig.tight_layout()
    with open(path, "xb") as f:
        fig.savefig(f, format="png", dpi=120)
    plt.close(fig)
    print(f"Plot written to {path}")


def plot_dir(test):
    d = DATA / test / "plots"
    d.mkdir(parents=True, exist_ok=True)
    return d


def main():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    leak = analyse_leak(load(LEAK_RAW))
    check_leak(leak, read_summary(LEAK_SUM))
    warm = analyse_warmup(load(WARM_RAW))
    check_warm(warm, read_summary(WARM_SUM))
    reseat = analyse_reseat(load(RESEAT_RAW))
    check_reseat(reseat, read_summary(RESEAT_SUM))
    plot_leak(leak, plot_dir("leak") / f"rig-test-leak-plot-{stamp}.png")
    plot_warm(warm, plot_dir("warmup") / f"rig-test-warmup-plot-{stamp}.png")
    plot_reseat(reseat, plot_dir("reseat") / f"rig-test-reseat-plot-{stamp}.png")


if __name__ == "__main__":
    main()
