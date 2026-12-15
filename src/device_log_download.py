"""Download the measurements stored on the device (sketches/juice_device_logging) and save them as CSV.

    python device_log_download.py [--port COMx] [--outdir DIR]
    python device_log_download.py --replay device-log-dump-STAMP.txt [--outdir DIR]

Sends 'd' to the board and reads the whole log. Writes, with one timestamp (the download time),
never overwriting:

    device-log-dump-STAMP.txt          the board's reply, verbatim (not written with --replay)
    device-log-raw-STAMP.csv           raw-readings columns, one row per band per reading,
                                       plus the device's own fields (see DEVICE_COLUMNS)
    device-log-absorbance-STAMP.csv    absorbance-results columns, one row per band per sample,
                                       each sample divided by the blank recorded with it

The board has no clock, so the timestamp column is empty; the record number (device_seq), the
power-up count (boot) and the milliseconds since power-up identify each record. The label is
device-NNNN (the record number shown on the screen); join it to your notes by that number.
Absorbance uses absorbance() from spectrometer_logger.py over every reading of each set (none
discarded since 14 December 2026, the same rule as the loggers and the sketch).

The log stays on the board. Erase it from the Serial Monitor with E, then YES, only after
checking the CSVs. --replay re-processes a saved dump without the board.
"""

import argparse
import math
import os
import sys
import time

from spectrometer_logger import (ABS_COLUMNS, BANDS, DISCARD, RAW_COLUMNS, Arduino, Log,
                                 absorbance, find_port)

DEFAULT_OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "spectrometer-data", "device-logs")
N_DISCARD = DISCARD    # readings discarded at the start of each set (0), as on the board and in the loggers
WEAK_NET = 50          # same flag rules as the sketches
SATURATED = 65000
DEVICE_COLUMNS = ["device_seq", "boot", "ms_since_boot", "blank_seq", "device_status",
                  "device_result", "crc_ok"]
ABS_DEVICE_COLUMNS = ["device_seq", "boot", "blank_seq", "device_result"]


class DumpError(Exception):
    pass


def read_dump(arduino, idle_timeout=10):
    """Send 'd' and return the reply lines up to and including 'log,end,...'."""
    arduino.send("d")
    lines, last = [], time.monotonic()
    while True:
        line = arduino.readline()
        if line:
            lines.append(line)
            last = time.monotonic()
            if line.startswith("log,end"):
                return lines
        elif time.monotonic() - last > idle_timeout:
            raise DumpError(f"No 'log,end' line after {len(lines)} lines. "
                            "Is juice_device_logging loaded on the board?")


def parse_dump(lines):
    """Return a list of records: dict with the rec fields and 'readings' {index: {band: (dark, lit)}}."""
    records, begin, end = {}, None, None
    for line in lines:
        f = line.split(",")
        if f[:2] == ["log", "begin"]:
            begin = int(f[2])
            continue
        if begin is None or end is not None:
            continue           # anything before log,begin or after log,end is not part of the dump
        if not line or line.startswith("#"):
            continue
        if f[:2] == ["log", "end"]:
            end = int(f[2])
        elif f[0] == "rec":
            if len(f) != 12:
                raise DumpError(f"Garbled record line: {line!r}")
            seq = int(f[1])
            records[seq] = {"seq": seq, "boot": int(f[2]), "ms": int(f[3]), "kind": f[4],
                            "blank_seq": int(f[5]), "status": f[6], "result": f[7],
                            "gain": f[8], "integration": f[9], "n_readings": int(f[10]),
                            "crc_ok": int(f[11]), "readings": {}}
        elif f[0] == "row":
            if len(f) != 6 or f[3] not in BANDS:
                raise DumpError(f"Garbled reading line: {line!r}")
            seq, k = int(f[1]), int(f[2])
            if seq not in records:
                raise DumpError(f"Reading for record {seq} before its record line.")
            records[seq]["readings"].setdefault(k, {})[f[3]] = (int(f[4]), int(f[5]))
        else:
            raise DumpError(f"Unexpected line: {line!r}")

    if begin is None or end is None:
        raise DumpError("Dump has no log,begin or log,end line.")
    if not (begin == end == len(records)):
        raise DumpError(f"Record count mismatch: begin {begin}, end {end}, "
                        f"record lines {len(records)}.")
    for r in records.values():
        if len(r["readings"]) != r["n_readings"] or any(
                len(bands) != len(BANDS) for bands in r["readings"].values()):
            raise DumpError(f"Record {r['seq']} does not have {r['n_readings']} complete readings.")
    return [records[s] for s in sorted(records)]


def integration_x(text):
    return int(text.rstrip("x")) if text.rstrip("x").isdigit() else ""


def flag(dark, lit):
    net = lit - dark
    return "saturated" if lit >= SATURATED else ("weak" if net < WEAK_NET else "ok")


def raw_rows(r):
    rows = []
    label = f"device-{r['seq']:04d}"
    extra = [r["seq"], r["boot"], r["ms"], r["blank_seq"], r["status"], r["result"], r["crc_ok"]]
    for k in sorted(r["readings"]):
        for band in BANDS:                       # sensor order, as in the other raw files
            dark, lit = r["readings"][k][band]
            rows.append(["", r["kind"], label, k, int(k >= N_DISCARD), r["gain"],
                         integration_x(r["integration"]), band, BANDS[band],
                         dark, lit, lit - dark, flag(dark, lit)] + extra)
    if not r["readings"]:                         # keep a trace of records with no readings
        rows.append(["", r["kind"], label, "", "", r["gain"], integration_x(r["integration"]),
                     "", "", "", "", "", ""] + extra)
    return rows


def stats(r):
    """Per-band mean, sd and bad flags over the kept readings, as measure_repeats() returns."""
    kept = [r["readings"][k] for k in sorted(r["readings"]) if k >= N_DISCARD]
    out = {}
    for band in BANDS:
        nets = [lit - dark for dark, lit in (m[band] for m in kept)]
        mean = sum(nets) / len(nets)
        sd = (math.sqrt(sum((x - mean) ** 2 for x in nets) / (len(nets) - 1))
              if len(nets) > 1 else math.nan)
        bad = {flag(*m[band]) for m in kept} - {"ok"}
        out[band] = {"mean": mean, "sd": sd, "bad_flags": bad}
    return {"gain": r["gain"], "integration": integration_x(r["integration"]), "stats": out}


def usable(r):
    return r is not None and r["crc_ok"] == 1 and len(r["readings"]) >= N_DISCARD + 2


def process(lines, log):
    records = parse_dump(lines)
    by_seq = {r["seq"]: r for r in records}
    for r in records:
        log.write("device-log-raw", RAW_COLUMNS + DEVICE_COLUMNS, raw_rows(r))

    n_abs, skipped = 0, []
    for r in records:
        if r["kind"] != "sample":
            continue
        blank = by_seq.get(r["blank_seq"])
        if not usable(r):
            skipped.append(f"{r['seq']} (sample unreadable or incomplete)")
            continue
        if not usable(blank) or blank["kind"] != "blank":
            skipped.append(f"{r['seq']} (blank {r['blank_seq']} not stored or unreadable)")
            continue
        if (blank["gain"], blank["integration"]) != (r["gain"], r["integration"]):
            skipped.append(f"{r['seq']} (setting differs from blank {blank['seq']})")
            continue
        b, s = stats(blank), stats(r)
        a = absorbance(b, s)
        log.write("device-log-absorbance", ABS_COLUMNS + ABS_DEVICE_COLUMNS, [
            ["", f"device-{r['seq']:04d}", r["gain"], s["integration"], band, BANDS[band],
             b["stats"][band]["mean"], b["stats"][band]["sd"],
             s["stats"][band]["mean"], s["stats"][band]["sd"],
             a[band][0], a[band][1], a[band][2],
             r["seq"], r["boot"], blank["seq"], r["result"]]
            for band in BANDS])
        n_abs += 1

    kinds = [r["kind"] for r in records]
    print(f"{len(records)} records: {kinds.count('blank')} blanks, {kinds.count('sample')} samples, "
          f"{kinds.count('unknown')} unreadable (CRC failed).")
    print(f"Absorbance written for {n_abs} samples.")
    if skipped:
        print("No absorbance for samples: " + "; ".join(skipped))


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--port")
    p.add_argument("--outdir", default=DEFAULT_OUTDIR)
    p.add_argument("--replay", help="re-process a saved device-log-dump-*.txt without the board")
    args = p.parse_args()

    log = Log(args.outdir)
    try:
        if args.replay:
            with open(args.replay, encoding="utf-8") as f:
                lines = [line.strip() for line in f]
        else:
            arduino = Arduino(args.port or find_port())
            lines = read_dump(arduino)
            os.makedirs(args.outdir, exist_ok=True)
            dump_path = os.path.join(args.outdir, f"device-log-dump-{log.stamp}.txt")
            with open(dump_path, "x", encoding="utf-8") as f:   # saved before parsing
                f.write("\n".join(lines) + "\n")
            print(f"Saved the board's reply to {dump_path}")
        process(lines, log)
    except DumpError as e:
        sys.exit(f"Download not processed: {e}")
    except FileExistsError as e:
        sys.exit(f"Not overwriting {e.filename}; run again in a second.")
    finally:
        log.close()
    if not args.replay:
        print("The log is still on the board. Erase it (E, then YES, in the Serial Monitor) "
              "only after checking the CSVs.")


if __name__ == "__main__":
    main()
