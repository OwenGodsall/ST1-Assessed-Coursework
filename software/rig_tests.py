"""Rig tests for the AS7343 juice rig: range, warmup, leak and reseat.

Session order (also printed by --help):

    python software/rig_tests.py range
    python software/rig_tests.py warmup
    python software/rig_tests.py leak
    python software/rig_tests.py reseat --label "red dye"

Each test writes a raw CSV (rig-test-<test>-STAMP.csv), a summary CSV
(rig-test-<test>-STAMP-summary.csv), prints the summary, and exits. The warm-up
test also writes a PNG. rig_test_report.py regenerates the summary from the raw
CSV alone.

This module imports the serial protocol, the Arduino class and the absorbance
formula from spectrometer_logger.py. It does not edit that file.
"""

import argparse
import csv
import math
import os
import statistics
import time
from datetime import datetime
from pathlib import Path

from spectrometer_logger import (BANDS, DISCARD, RAW_COLUMNS, Arduino, MeasurementError,
                                 absorbance, find_port)

# ---------------------------------------------------------------- settings and thresholds

DEFAULT_OUTDIR = Path(__file__).resolve().parent.parent / "data" / "rig-tests"
GAINS = ["64x", "128x", "256x"]
INTEGRATIONS = [1, 2, 4, 8]
DEFAULT_GAIN = "256x"
DEFAULT_INTEGRATION = 4

# A band is a core band when its mean net counts on water at the test setting
# is above this value. Dim bands are reported but do not decide pass or fail.
CORE_MIN_MEAN = 1000

# Measurement counts below are totals per block. The first DISCARD of each block are
# written with kept = 0; DISCARD is 0 since 14 December 2026 (always-on LED), so
# every measurement is kept. Runs before then took one extra measurement and
# discarded it (6 per leak, range and blank block, 3 per reseat set).

# leak: lights and torch on water. Each step has 5 measurements, all kept.
LEAK_STEPS = ["lights-normal", "torch-seams", "lights-off", "lights-normal-repeat"]
LEAK_MEASUREMENTS = 5
LEAK_MAX_PCT = 0.2             # core-band net change on the torch step, percent
LEAK_MAX_DARK_RISE = 5         # dark count rise on the torch step, counts

# warmup: one reading every interval on water.
WARMUP_MINUTES = 20
WARMUP_INTERVAL_S = 30
WARMUP_PRESOAK_MIN = 5         # minutes the LED must be off beforehand (asked, not measured)
WARMUP_FINAL_WINDOW_S = 300    # final mean is taken over the last 5 minutes
WARMUP_SETTLE_PCT = 0.1        # settled when every core band is within this of the final mean
WARMUP_RATE_WINDOW_S = 600     # drift rate is fitted over the last 10 minutes
WARMUP_LED_NOTE = "held on with 1 between readings; switched off only during each dark read"

# reseat: water blank, N sample sets, closing water blank.
RESEAT_SETS = 5
RESEAT_SET_MEASUREMENTS = 2    # all kept: 2 per set, as before
RESEAT_BLANK_MEASUREMENTS = 5  # all kept
RESEAT_MAX_SD_A = 0.005        # across-reinsertion SD of A on each qualifying core band
RESEAT_A_MIN = 0.1
RESEAT_A_MAX = 1.5

# range: water at each integration, then the optional sample.
RANGE_MEASUREMENTS = 5         # all kept
RANGE_CEILING_COUNTS = 50      # measurable floor used for the absorbance ceiling

SUMMARY_HEADER = ["section", "band", "measure", "value"]
RAW_HEADER = RAW_COLUMNS + ["step"]
WARM_PREFIX = "elapsed-"


class StepSkipped(Exception):
    pass


class StopTest(Exception):
    pass


# ---------------------------------------------------------------- formatting helpers

def fmt(x, nd=2, sign=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "nan"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def kept(rows, step=None, band=None):
    return [r for r in rows if r["kept"] == 1
            and (step is None or r["step"] == step)
            and (band is None or r["band"] == band)]


def mean(xs):
    return sum(xs) / len(xs) if xs else math.nan


def sd(xs):
    return statistics.stdev(xs) if len(xs) > 1 else math.nan


def slope(xs, ys):
    mx, my = mean(xs), mean(ys)
    den = sum((x - mx) ** 2 for x in xs)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den else math.nan


def core_bands(rows):
    """Bands whose mean kept net count in these (water) rows is above CORE_MIN_MEAN."""
    return [b for b in BANDS if mean([r["net"] for r in kept(rows, band=b)]) > CORE_MIN_MEAN]


def render(res):
    """Console text for an analysis result. rig_tests.py and rig_test_report.py both use this."""
    lines = [res["title"]]
    headers, rows = res["headers"], res["rows"]
    if headers:
        widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]

        def line(cells):
            return "  ".join(c.ljust(w) if i == 0 else c.rjust(w)
                             for i, (c, w) in enumerate(zip(cells, widths)))
        lines.append(line(headers))
        lines += [line(r) for r in rows]
    lines += res["footer"]
    return "\n".join(lines)


def incomplete(test, why):
    return {"test": test, "title": f"{test}: incomplete", "headers": [], "rows": [],
            "footer": [f"INCOMPLETE: {why}"], "series": None,
            "table": [["verdict", "", "result", "INCOMPLETE"], ["verdict", "", "detail", why]],
            "verdict": "INCOMPLETE"}


# ---------------------------------------------------------------- analysis: leak

def analyse_leak(rows):
    steps = LEAK_STEPS
    first, torch = steps[0], steps[1]
    if any(not kept(rows, s) for s in steps):
        return incomplete("leak", "one or more steps have no kept measurements")
    core = core_bands(kept(rows, first))
    if not core:
        return incomplete("leak", "no core bands on the first step")

    net, dark, pct, drise = {}, {}, {}, {}
    for s in steps:
        for b in BANDS:
            rs = kept(rows, s, b)
            net[s, b] = mean([r["net"] for r in rs])
            dark[s, b] = mean([r["dark"] for r in rs])
    for s in steps[1:]:
        for b in BANDS:
            pct[s, b] = 100 * (net[s, b] - net[first, b]) / net[first, b]
            drise[s, b] = dark[s, b] - dark[first, b]

    fails = [f"{b} {fmt(pct[torch, b], 3, True)} percent" for b in core
             if abs(pct[torch, b]) >= LEAK_MAX_PCT]
    fails += [f"{b} dark {fmt(drise[torch, b], 1, True)}" for b in BANDS
              if drise[torch, b] > LEAK_MAX_DARK_RISE]
    verdict = "FAIL" if fails else "PASS"

    headers = (["band", "nm", "core"] + [f"net {s}" for s in steps]
               + [f"{s} %" for s in steps[1:]] + [f"dark {s}" for s in steps])
    table_rows = []
    for b in BANDS:
        table_rows.append([b, str(BANDS[b]), "*" if b in core else ""]
                          + [fmt(net[s, b], 1) for s in steps]
                          + [fmt(pct[s, b], 3, True) for s in steps[1:]]
                          + [fmt(dark[s, b], 1) for s in steps])

    table = []
    for b in BANDS:
        for s in steps:
            table.append(["mean_net", b, s, fmt(net[s, b], 4)])
            table.append(["mean_dark", b, s, fmt(dark[s, b], 4)])
        for s in steps[1:]:
            table.append(["pct_change_vs_first", b, s, fmt(pct[s, b], 6, True)])
            table.append(["dark_rise_vs_first", b, s, fmt(drise[s, b], 4, True)])
    table += [["core", b, "core", "yes" if b in core else "no"] for b in BANDS]
    table.append(["verdict", "", "result", verdict])
    table.append(["verdict", "", "failures", "; ".join(fails) or "none"])

    footer = [f"Pass rule: each core band changes by less than {LEAK_MAX_PCT} percent on the "
              f"torch step, and no band's dark count rises by more than {LEAK_MAX_DARK_RISE}.",
              f"Core bands (*): {', '.join(core)}.",
              f"Result: {verdict}" + (f" ({'; '.join(fails)})" if fails else "")]
    return {"test": "leak", "title": "Light leak test (water in the cuvette)",
            "headers": headers, "rows": table_rows, "footer": footer, "series": None,
            "table": table, "verdict": verdict}


# ---------------------------------------------------------------- analysis: warmup

def elapsed_of(step):
    return int(step[len(WARM_PREFIX):-1])


def analyse_warmup(rows):
    rs = kept(rows)
    times = sorted({elapsed_of(r["step"]) for r in rs})
    if len(times) < 3:
        return incomplete("warmup", "fewer than three readings")
    core = core_bands(rs)
    if not core:
        return incomplete("warmup", "no core bands")

    by_key = {(r["step"], r["band"]): r["net"] for r in rs}
    step_of = {t: f"{WARM_PREFIX}{t:04d}s" for t in times}
    end = times[-1]
    window = [t for t in times if t >= end - WARMUP_FINAL_WINDOW_S]
    final = {b: mean([by_key[step_of[t], b] for t in window]) for b in core}
    pct = {b: {t: 100 * by_key[step_of[t], b] / final[b] for t in times} for b in core}

    ok = {t: all(abs(pct[b][t] - 100) < WARMUP_SETTLE_PCT for b in core) for t in times}
    settled = None
    for t in reversed(times):          # earliest t from which every reading stays within limit
        if not ok[t]:
            break
        settled = t

    rate_times = [t for t in times if t >= end - WARMUP_RATE_WINDOW_S]
    slopes = {b: slope([t / 60 for t in rate_times], [pct[b][t] - 100 for t in rate_times])
              for b in core}
    worst = max(core, key=lambda b: abs(slopes[b]))
    verdict = "PASS" if settled is not None else "FAIL"
    settled_txt = f"{settled / 60:.1f} min" if settled is not None else "not within the run"

    headers = ["elapsed"] + core
    table_rows = []
    for t in times:
        if t % 300 == 0:
            table_rows.append([f"{t // 60} min"] + [fmt(pct[b][t], 3) for b in core])

    table = [["final_mean_net", b, f"last {WARMUP_FINAL_WINDOW_S} s", fmt(final[b], 4)]
             for b in core]
    table += [["pct_of_final", b, f"t{t:04d}s", fmt(pct[b][t], 6)]
              for b in core for t in times]
    table += [["drift_rate_pct_per_min", b, f"last {WARMUP_RATE_WINDOW_S} s", fmt(slopes[b], 6, True)]
              for b in core]
    table += [["settled_s", "", "time", str(settled) if settled is not None else "none"],
              ["led", "", "mode", WARMUP_LED_NOTE],
              ["verdict", "", "result", verdict]]

    footer = [f"Final window: readings from {window[0] / 60:.1f} to {window[-1] / 60:.1f} min "
              f"({len(window)} readings). Core bands: {', '.join(core)}.",
              f"Settled: {settled_txt} (every core band within {WARMUP_SETTLE_PCT} percent of "
              "the final mean from then on).",
              f"Drift over the last {WARMUP_RATE_WINDOW_S // 60} min, worst band {worst}: "
              f"{fmt(slopes[worst], 4, True)} percent per minute.",
              f"LED: {WARMUP_LED_NOTE}.",
              f"Result: {verdict}"]
    series = {"times": times, "core": core,
              "pct": {b: [pct[b][t] for t in times] for b in core}}
    return {"test": "warmup", "title": "LED stability (warm-up) test, water in the cuvette",
            "headers": headers, "rows": table_rows, "footer": footer, "series": series,
            "table": table, "verdict": verdict}


# ---------------------------------------------------------------- analysis: reseat

def analyse_reseat(rows):
    if not rows:
        return incomplete("reseat", "no rows")
    mode = rows[0]["kind"].split("-", 1)[1]
    sets = sorted({r["step"] for r in rows if r["step"].startswith("sample-set-")})
    if not kept(rows, "blank-open") or not kept(rows, "blank-close") or not sets:
        return incomplete("reseat", "opening blank, closing blank or sample sets missing")

    def summary(step, b):
        rs = kept(rows, step, b)
        nets = [r["net"] for r in rs]
        return {"mean": mean(nets), "sd": sd(nets),
                "bad_flags": {r["flag"] for r in rs} - {"ok"}}

    opening = {"stats": {b: summary("blank-open", b) for b in BANDS}}
    core = core_bands(kept(rows, "blank-open"))
    per_set = {s: absorbance(opening, {"stats": {b: summary(s, b) for b in BANDS}})
               for s in sets}

    A, sdA, within, excl, change = {}, {}, {}, {}, {}
    for b in BANDS:
        vals = [per_set[s][b] for s in sets]
        good = [(a, s_a) for a, s_a, reason in vals if not reason]
        excl[b] = [f"{s}: {reason}" for s, (_, _, reason) in zip(sets, vals) if reason]
        A[b] = mean([a for a, _ in good])
        sdA[b] = sd([a for a, _ in good])
        within[b] = mean([s_a for _, s_a in good])
        o, c = summary("blank-open", b)["mean"], summary("blank-close", b)["mean"]
        change[b] = 100 * (c - o) / o if o else math.nan

    qualifying = [b for b in core if not excl[b] and not math.isnan(A[b])
                  and RESEAT_A_MIN <= A[b] <= RESEAT_A_MAX]
    if not qualifying:
        return incomplete("reseat", "no core band with A between "
                          f"{RESEAT_A_MIN} and {RESEAT_A_MAX} and no excluded sets")
    handling = statistics.median([sdA[b] for b in qualifying])
    worst = max(qualifying, key=lambda b: sdA[b])
    failing = [b for b in qualifying if sdA[b] >= RESEAT_MAX_SD_A]
    verdict = "FAIL" if failing else "PASS"

    def status(b):
        if excl[b]:
            return "excluded"
        if b not in core:
            return "not core"
        if b not in qualifying:
            return "A outside range"
        return "FAIL" if b in failing else "ok"

    headers = ["band", "nm", "core", "mean A", "SD A", "within-set SD A", "blank change %", "status"]
    table_rows = [[b, str(BANDS[b]), "*" if b in core else "", fmt(A[b], 4), fmt(sdA[b], 4),
                   fmt(within[b], 4), fmt(change[b], 3, True), status(b)] for b in BANDS]

    table = []
    for s in sets:
        for b in BANDS:
            table.append(["A_by_set", b, s, fmt(per_set[s][b][0], 6)])
    for b in BANDS:
        table += [["mean_A", b, "mean", fmt(A[b], 6)],
                  ["sd_A_across_reinsertions", b, "sd", fmt(sdA[b], 6)],
                  ["sd_A_within_set_logger", b, "mean_sd_A", fmt(within[b], 6)],
                  ["blank_change_pct", b, "closing_vs_opening", fmt(change[b], 4, True)],
                  ["core", b, "core", "yes" if b in core else "no"]]
    table += [["handling_sd", "", f"median_of_{len(qualifying)}_core_bands", fmt(handling, 6)],
              ["handling_sd", "", "largest", f"{worst} {fmt(sdA[worst], 6)}"],
              ["mode", "", "fill", mode],
              ["verdict", "", "result", verdict],
              ["verdict", "", "failures", ", ".join(failing) or "none"]]

    footer = [f"HANDLING SD OF A (across {len(sets)} reinsertions, median of "
              f"{len(qualifying)} qualifying core bands): {fmt(handling, 4)}. "
              f"Largest: {worst} {fmt(sdA[worst], 4)}.",
              f"Fill mode: {mode}. Pass rule: SD of A below {RESEAT_MAX_SD_A} on every core band "
              f"with mean A between {RESEAT_A_MIN} and {RESEAT_A_MAX}.",
              "Blank change is closing minus opening water blank, percent of the opening blank.",
              f"Result: {verdict}" + (f" (failing: {', '.join(failing)})" if failing else "")]
    return {"test": "reseat", "title": f"Cuvette handling test (fill mode: {mode})",
            "headers": headers, "rows": table_rows, "footer": footer, "series": None,
            "table": table, "verdict": verdict}


# ---------------------------------------------------------------- analysis: range

def analyse_range(rows):
    if any(not kept(rows, f"water-{n}x") for n in INTEGRATIONS):
        return incomplete("range", "water not measured at every integration")

    net, ceil, flags = {}, {}, {}
    sat = {}
    for n in INTEGRATIONS:
        step = f"water-{n}x"
        sat[n] = [b for b in BANDS if any(r["flag"] == "saturated" for r in kept(rows, step, b))]
        for b in BANDS:
            rs = kept(rows, step, b)
            net[n, b] = mean([r["net"] for r in rs])
            ceil[n, b] = math.log10(net[n, b] / RANGE_CEILING_COUNTS) if net[n, b] > 0 else math.nan
            flags[n, b] = sorted({f"{r['flag']}" for r in rs} - {"ok"})

    safe = [n for n in INTEGRATIONS if not sat[n]]
    rec = max(safe) if safe else None
    verdict = f"RECOMMEND {rec}x" if rec else "NONE SAFE"

    headers = ["band", "nm"] + [f"net {n}x" for n in INTEGRATIONS] \
        + [f"ceiling {n}x" for n in INTEGRATIONS] + ["flags"]
    table_rows = []
    for b in BANDS:
        fl = [f"{n}x {'/'.join(flags[n, b])}" for n in INTEGRATIONS if flags[n, b]]
        table_rows.append([b, str(BANDS[b])] + [fmt(net[n, b], 0) for n in INTEGRATIONS]
                          + [fmt(ceil[n, b], 3) for n in INTEGRATIONS] + [", ".join(fl)])

    table = []
    for n in INTEGRATIONS:
        for b in BANDS:
            table += [["water_mean_net", b, f"{n}x", fmt(net[n, b], 4)],
                      ["absorbance_ceiling", b, f"{n}x", fmt(ceil[n, b], 6)],
                      ["flags", b, f"{n}x", "/".join(flags[n, b]) or "none"]]
    for n in INTEGRATIONS:
        table.append(["saturated_on_water", "", f"{n}x", ", ".join(sat[n]) or "none"])
    sample_steps = [f"sample-{n}x" for n in INTEGRATIONS if kept(rows, f"sample-{n}x")]
    for step in sample_steps:
        n = int(step.split("-")[1].rstrip("x"))
        for b in BANDS:
            rs = kept(rows, step, b)
            table.append(["sample_mean_net", b, f"{n}x", fmt(mean([r["net"] for r in rs]), 4)])
    table += [["recommended", "", "integration", f"{rec}x" if rec else "none"],
              ["verdict", "", "result", verdict]]

    footer = ["Saturated on water: " + "; ".join(
        f"{n}x: {', '.join(sat[n]) or 'none'}" for n in INTEGRATIONS),
        f"Ceiling = log10(water mean / {RANGE_CEILING_COUNTS}): the largest absorbance "
        "measurable at that setting.",
        f"Recommended integration (highest with no band saturated on water): "
        f"{rec}x" if rec else "No integration is free of saturation on water.",
        f"Result: {verdict}"]
    return {"test": "range", "title": "Integration and saturation test (water)",
            "headers": headers, "rows": table_rows, "footer": footer, "series": None,
            "table": table, "verdict": verdict}


ANALYSERS = {"leak": analyse_leak, "warmup": analyse_warmup,
             "reseat": analyse_reseat, "range": analyse_range}


# ---------------------------------------------------------------- session and output

class Session:
    """One test run: the rig, the output files and the rows written so far."""

    def __init__(self, test, outdir, ask, clock, sleep):
        self.test = test
        self.outdir = Path(outdir)
        self.ask = ask
        self.clock = clock
        self.sleep = sleep
        self.stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.ard = None
        self.gain = None
        self.integration = None
        self.rows = []
        self.raw_path = None
        self._raw = None

    def path(self, suffix):
        return self.outdir / f"rig-test-{self.test}-{self.stamp}{suffix}"

    def plot_path(self):
        plots = self.outdir / "plots"
        plots.mkdir(parents=True, exist_ok=True)
        return plots / f"rig-test-{self.test}-{self.stamp}.png"

    def write_rows(self, rows):
        if self._raw is None:
            self.outdir.mkdir(parents=True, exist_ok=True)
            self.raw_path = self.path(".csv")
            self._raw = open(self.raw_path, "x", newline="")
            csv.writer(self._raw).writerow(RAW_HEADER)
            print(f"Logging to {self.raw_path}")
        csv.writer(self._raw).writerows([[r[c] for c in RAW_HEADER] for r in rows])
        self._raw.flush()
        self.rows.extend(rows)

    def close(self):
        if self._raw is not None:
            self._raw.close()
            self._raw = None

    def write_measurement(self, m, step, label, kind, index, kept_flag):
        self.write_rows([{
            "timestamp": m["timestamp"], "kind": kind, "label": label,
            "repeat_index": index, "kept": kept_flag, "gain": m["gain"],
            "integration_x": m["integration"], "band": band,
            "wavelength_nm": BANDS[band], "dark": r["dark"], "lit": r["lit"],
            "net": r["net"], "flag": r["flag"], "step": step}
            for band, r in m["bands"].items()])

    def measure_one(self, step):
        """One measurement with one retry, then ask Owen. Raises StepSkipped or StopTest."""
        while True:
            for attempt in (1, 2):
                try:
                    m = self.ard.measure_once()
                except MeasurementError as e:
                    print(f"Measurement failed at {step} (attempt {attempt}): {e}")
                    continue
                if m["gain"] != self.gain or m["integration"] != self.integration:
                    print(f"Measurement at {step} came back at {m['gain']} and "
                          f"{m['integration']}x; expected {self.gain} and {self.integration}x.")
                    continue
                return m
            answer = ""
            while answer not in ("r", "s", "q"):
                answer = self.ask(f"Measurement failed twice at {step}. Type r to retry, "
                                  "s to skip this step, or q to stop: ").strip().lower()
            if answer == "r":
                continue
            if answer == "s":
                raise StepSkipped(step)
            raise StopTest(f"Stopped at {step}. Partial data is in {self.raw_path}.")

    def measure_block(self, step, label, kind, n, discard=DISCARD):
        """n measurements in total; the first `discard` are written with kept = 0."""
        for i in range(n):
            m = self.measure_one(step)
            self.write_measurement(m, step, label, kind, i, 0 if i < discard else 1)

    def write_summary(self, res):
        path = self.path("-summary.csv")
        with open(path, "x", newline="") as f:
            w = csv.writer(f)
            w.writerow(SUMMARY_HEADER)
            w.writerows(res["table"])
        print(f"Summary written to {path}")


def plot_warmup(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    times = [t / 60 for t in res["series"]["times"]]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for b in res["series"]["core"]:
        ax.plot(times, res["series"]["pct"][b], marker=".", linewidth=1, label=b)
    ax.axhline(100 + WARMUP_SETTLE_PCT, color="grey", linestyle="--", linewidth=0.8)
    ax.axhline(100 - WARMUP_SETTLE_PCT, color="grey", linestyle="--", linewidth=0.8)
    ax.set_xlabel("elapsed time (min)")
    ax.set_ylabel("net counts, percent of final 5 min mean")
    ax.set_title(f"Warm-up on water: {res['verdict']} (dashed lines at +/-{WARMUP_SETTLE_PCT} %)")
    ax.legend(fontsize=7, ncol=3)
    fig.tight_layout()
    with open(path, "xb") as f:   # "xb" never overwrites
        fig.savefig(f, format="png", dpi=120)
    plt.close(fig)
    print(f"Plot written to {path}")


# ---------------------------------------------------------------- rig setup

def set_gain(ard, target):
    for _ in range(len(GAINS)):
        if ard.cycle_gain() == target:
            return
    raise SystemExit(f"Could not set gain to {target}; the sketch replied {ard.gain}.")


def set_integration(ard, target):
    for _ in range(len(INTEGRATIONS)):
        if ard.cycle_integration() == target:
            return
    raise SystemExit(f"Could not set integration to {target}x; "
                     f"the sketch replied {ard.integration}x.")


def connect(args):
    """Open the rig and set gain and integration explicitly. Power-on state is not assumed."""
    ard = Arduino(args.port or find_port())
    set_gain(ard, args.gain)
    set_integration(ard, args.integration)
    ard.led(False)
    print(f"Rig set: gain {ard.gain}, integration {ard.integration}x "
          "(confirmed from the sketch replies).")
    return ard


# ---------------------------------------------------------------- the four tests

def run_range(s, sample_label):
    try:
        for n in INTEGRATIONS:
            set_integration(s.ard, n)
            s.integration = n
            prompt = ("Fill the cuvette with water and place it in the holder. "
                      if n == INTEGRATIONS[0] else "Water is still in the cuvette. ")
            s.ask(f"{prompt}Press Enter to measure at {n}x.")
            s.measure_block(f"water-{n}x", "water", "range", RANGE_MEASUREMENTS)
        if sample_label:
            for n in INTEGRATIONS:
                set_integration(s.ard, n)
                s.integration = n
                prompt = (f"Empty the cuvette, fill it with the sample ({sample_label}) and place "
                          "it in the holder. " if n == INTEGRATIONS[0]
                          else "The sample is still in the cuvette. ")
                s.ask(f"{prompt}Press Enter to measure at {n}x.")
                s.measure_block(f"sample-{n}x", sample_label, "range", RANGE_MEASUREMENTS)
    finally:
        set_integration(s.ard, DEFAULT_INTEGRATION)
        s.integration = DEFAULT_INTEGRATION
        print(f"Integration returned to {DEFAULT_INTEGRATION}x.")


def run_warmup(s, minutes, interval):
    n = minutes * 60 // interval + 1
    s.ask(f"Fill the cuvette with water and place it in the holder. The LED must have been "
          f"off for at least {WARMUP_PRESOAK_MIN} minutes. Press Enter to start the "
          f"{minutes}-minute run.")
    s.ard.led(True)   # held on for the whole run; the sketch restores it after each reading
    t0 = s.clock()
    for k in range(n):
        wait = k * interval - (s.clock() - t0)
        if wait > 0:
            s.sleep(wait)
        elapsed = int(round(s.clock() - t0))
        step = f"{WARM_PREFIX}{elapsed:04d}s"
        m = s.measure_one(step)
        s.write_measurement(m, step, "water", "warmup", 0, 1)
        if k % 5 == 0:
            print(f"Reading {k + 1} of {n} at {elapsed // 60} min {elapsed % 60:02d} s")


def run_leak(s):
    prompts = {
        "lights-normal": "Fill the cuvette with water and place it in the holder. Set the room "
                         "lights as they will be in the lab. Press Enter to measure.",
        "torch-seams": "Shine the phone torch over every seam, the lid and the cable slot while "
                       "it measures. Press Enter to start.",
        "lights-off": "Make the room as dark as possible. Press Enter to measure.",
        "lights-normal-repeat": "Set the room lights back to the lab setting. Press Enter to measure.",
    }
    for step in LEAK_STEPS:
        s.ask(prompts[step])
        try:
            s.measure_block(step, "water", "leak", LEAK_MEASUREMENTS)
        except StepSkipped:
            print(f"Step {step} skipped.")


def run_reseat(s, label, sets, refill):
    kind = "reseat-refill" if refill else "reseat-reinsert"
    s.ask("Fill the cuvette with water and place it in the holder. Press Enter to measure "
          "the opening blank.")
    s.measure_block("blank-open", "water", kind, RESEAT_BLANK_MEASUREMENTS)
    for i in range(1, sets + 1):
        swap = (f"Empty the water and fill the cuvette with the sample ({label}). "
                if i == 1 else "")
        if refill:
            action = (f"Empty the cuvette, lift it fully out, refill it with the sample "
                      f"({label}) and reinsert it in the same orientation. ")
        else:
            action = ("Lift the cuvette fully out and reinsert it in the same orientation. ")
        s.ask(f"{swap}{action}Press Enter to measure set {i} of {sets}.")
        s.measure_block(f"sample-set-{i:02d}", label, kind, RESEAT_SET_MEASUREMENTS)
    s.ask("Empty the sample and fill the cuvette with water. Press Enter to measure the "
          "closing blank.")
    s.measure_block("blank-close", "water", kind, RESEAT_BLANK_MEASUREMENTS)


# ---------------------------------------------------------------- command line

SESSION_ORDER = ("Session order: range first (confirms the 4x choice), then warmup, "
                 "then leak, then reseat.")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Rig tests for the AS7343 juice rig. Each test writes a raw CSV and a "
                    "summary CSV to the output folder.",
        epilog=SESSION_ORDER + "\n\nExamples:\n"
               "  python software/rig_tests.py range --sample-label \"red dye\"\n"
               "  python software/rig_tests.py warmup --minutes 20 --interval 30\n"
               "  python software/rig_tests.py leak\n"
               "  python software/rig_tests.py reseat --label \"red dye\" --sets 5 --refill",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="test", required=True, metavar="{range,warmup,leak,reseat}")

    tests = {
        "range": "1. integration and saturation check (run first)",
        "warmup": "2. LED stability over time on water",
        "leak": "3. light leak with the torch over the seams",
        "reseat": "4. cuvette reinsertion and refill error on a coloured sample",
    }
    for name, text in tests.items():
        p = sub.add_parser(name, help=text, description=text,
                           formatter_class=argparse.RawDescriptionHelpFormatter)
        p.add_argument("--port", help="serial port, for example COM5 (default: auto-detect)")
        p.add_argument("--outdir", default=None,
                       help=f"output folder (default: {DEFAULT_OUTDIR / name})")
        p.add_argument("--gain", default=DEFAULT_GAIN, help="64x, 128x or 256x (default 256x)")
        p.add_argument("--integration", type=int, default=DEFAULT_INTEGRATION,
                       help="1, 2, 4 or 8 (default 4)")
        if name == "range":
            p.add_argument("--sample-label", default=None,
                           help="darkest sample to measure after water (optional)")
        if name == "warmup":
            p.add_argument("--minutes", type=int, default=WARMUP_MINUTES)
            p.add_argument("--interval", type=int, default=WARMUP_INTERVAL_S,
                           help="seconds between readings")
        if name == "reseat":
            p.add_argument("--label", required=True, help="name of the coloured liquid")
            p.add_argument("--sets", type=int, default=RESEAT_SETS, help="sample sets (default 5)")
            p.add_argument("--refill", action="store_true",
                           help="empty and refill between sets (fill-to-fill error)")
    return parser


def main(argv=None, ask=input, clock=time.monotonic, sleep=time.sleep):
    parser = build_parser()
    args = parser.parse_args(argv)
    args.gain = args.gain.lower().rstrip("x") + "x"
    if args.gain not in GAINS:
        parser.error("gain must be 64, 128 or 256")
    if args.integration not in INTEGRATIONS:
        parser.error("integration must be 1, 2, 4 or 8")
    if args.test == "warmup" and (args.minutes * 60) % args.interval:
        parser.error("minutes x 60 must be a multiple of the interval")
    if args.test == "reseat" and args.sets < 1:
        parser.error("--sets must be at least 1")

    s = Session(args.test, args.outdir or DEFAULT_OUTDIR / args.test, ask, clock, sleep)
    res = None
    try:
        s.ard = connect(args)
        s.gain, s.integration = args.gain, args.integration
        if args.test != "warmup":        # warm-up turns the LED on after its pre-soak prompt
            s.ard.led(True)
        if args.test == "range":
            run_range(s, args.sample_label)
        elif args.test == "warmup":
            run_warmup(s, args.minutes, args.interval)
        elif args.test == "leak":
            run_leak(s)
        else:
            run_reseat(s, args.label, args.sets, args.refill)
        res = ANALYSERS[args.test](s.rows)
    except (KeyboardInterrupt, EOFError):
        print(f"\nStopped. Partial data is in {s.raw_path}. No summary written.")
    except StopTest as e:
        print(e)
    finally:
        if s.ard is not None:
            try:
                s.ard.led(False)
            except Exception:
                print("Could not confirm the LED is off.")
        s.close()

    if res is None:
        return 1
    print()
    print(render(res))
    s.write_summary(res)
    if args.test == "warmup":
        plot_warmup(res, s.plot_path())
    print(f"\nRaw data: {s.raw_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
