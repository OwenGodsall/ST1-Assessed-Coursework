"""Logger for the button-driven rig (Arduino running sketches/button_read/button_read.ino).

Readings are taken on the device: tap the button to read, hold and release to switch
between BLANK and SAMPLE. This script receives each reading over USB and writes it to
the same CSV files as spectrometer_logger.py.

    python button_logger.py --label apple [--port COMx] [--outdir DIR]

Blank readings are labelled "water". Sample readings use --label. The first reading of
each run of the same kind is logged with kept=0 and left out of the statistics, as
spectrometer_logger.py does with its first measurement. Absorbance is calculated from
the kept readings and written when you stop with Ctrl+C.
"""

import argparse
import math
import time

from spectrometer_logger import (ABS_COLUMNS, BANDS, DEFAULT_OUTDIR, RAW_COLUMNS, Arduino, Log,
                                 MeasurementError, absorbance, find_port, now, print_table)

BLANK_LABEL = "water"
BLOCK_TIMEOUT = 15   # seconds to wait for the 'end' line after a reading


def read_block(arduino):
    """Lines after a 'reading,' line, up to but not including 'end'."""
    lines, deadline = [], time.monotonic() + BLOCK_TIMEOUT
    while time.monotonic() < deadline:
        line = arduino.readline()
        if line == "end":
            return lines
        if line:
            lines.append(line)
    raise MeasurementError("Timed out waiting for 'end'.")


def parse_block(lines):
    """Gain line, band header, then one row per band."""
    if len(lines) != len(BANDS) + 2 or not lines[0].startswith("gain,"):
        raise MeasurementError(f"Unexpected reply: {lines}")
    head = lines[0].split(",")   # gain,256x,int_1x
    if (len(head) != 3 or not head[2].startswith("int_")
            or not head[2].endswith("x") or not head[2][4:-1].isdigit()):
        raise MeasurementError(f"Garbled gain line: {lines[0]!r}")
    bands = {}
    for row in lines[2:]:
        fields = row.split(",")
        if len(fields) != 5 or fields[0] not in BANDS:
            raise MeasurementError(f"Garbled row: {row!r}")
        band, dark, lit, net, flag = fields
        try:
            bands[band] = {"dark": int(dark), "lit": int(lit),
                           "net": int(net), "flag": flag}
        except ValueError:
            raise MeasurementError(f"Non-integer value in row: {row!r}")
    return {"gain": head[1], "integration": int(head[2][4:-1]), "bands": bands}


def summarise(readings):
    """Per-band mean, sd and flags over a list of readings, in the shape absorbance() expects."""
    stats = {}
    for band in BANDS:
        nets = [r["bands"][band]["net"] for r in readings]
        mean = sum(nets) / len(nets)
        sd = (math.sqrt(sum((x - mean) ** 2 for x in nets) / (len(nets) - 1))
              if len(nets) > 1 else math.nan)
        bad = {r["bands"][band]["flag"] for r in readings} - {"ok"}
        stats[band] = {"mean": mean, "sd": sd, "bad_flags": bad}
    return {"stats": stats}


def settings_of(readings):
    return {(r["gain"], r["integration"]) for r in readings}


def run(arduino, log, label, kept):
    last_kind = None
    print("Ready. Tap the button on the device to read. Ctrl+C to stop.")
    while True:
        line = arduino.readline()
        if line.startswith("error:"):
            print(line)
            continue
        if line.startswith("mode,"):
            print(f"Device screen: {line.split(',', 1)[1]}")
            continue
        if not line.startswith("reading,"):
            continue

        try:
            _, kind, index = line.split(",")
            reading = parse_block(read_block(arduino))
        except (ValueError, MeasurementError) as e:
            print(f"Reading discarded: {e}")
            continue

        is_kept = kind == last_kind
        last_kind = kind
        reading_label = BLANK_LABEL if kind == "blank" else label
        log.write("raw-readings", RAW_COLUMNS, [
            [now(), kind, reading_label, int(index) - 1, int(is_kept), reading["gain"],
             reading["integration"], band, BANDS[band], r["dark"], r["lit"], r["net"], r["flag"]]
            for band, r in reading["bands"].items()])

        if not is_kept:
            print(f"{kind} {index}: first reading of this run, not kept for statistics.")
            continue

        kept[kind].append(reading)
        single = summarise([reading])
        if kind == "sample" and kept["blank"]:
            if settings_of(kept["blank"]) | settings_of([reading]) != settings_of(kept["blank"]):
                print("Gain or integration differs from the blank. Not calculated.")
                print_table(single)
            else:
                print_table(single, absorbance(summarise(kept["blank"]), single))
        else:
            print_table(single)


def write_absorbance(log, label, kept):
    if not kept["blank"] or not kept["sample"]:
        print("No absorbance written: need at least one kept blank and one kept sample.")
        return
    settings = settings_of(kept["blank"]) | settings_of(kept["sample"])
    if len(settings) > 1:
        print(f"Gain or integration differs between readings {sorted(settings)}. "
              "No absorbance written.")
        return
    gain, integration = settings.pop()
    blank = summarise(kept["blank"])
    sample = summarise(kept["sample"])
    result = absorbance(blank, sample)
    log.write("absorbance-results", ABS_COLUMNS, [
        [now(), label, gain, integration, band, BANDS[band],
         blank["stats"][band]["mean"], blank["stats"][band]["sd"],
         sample["stats"][band]["mean"], sample["stats"][band]["sd"],
         a, sd_a, reason]
        for band, (a, sd_a, reason) in result.items()])
    print(f"\nAbsorbance for {label} ({len(kept['blank'])} blank, "
          f"{len(kept['sample'])} sample readings kept):")
    print_table(sample, result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True, help="sample label, for example apple")
    parser.add_argument("--port")
    parser.add_argument("--outdir", default=DEFAULT_OUTDIR)
    args = parser.parse_args()

    arduino = Arduino(args.port or find_port())
    log = Log(args.outdir)
    kept = {"blank": [], "sample": []}
    try:
        run(arduino, log, args.label, kept)
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        try:
            write_absorbance(log, args.label, kept)
        finally:
            arduino.ser.close()
            log.close()


if __name__ == "__main__":
    main()
