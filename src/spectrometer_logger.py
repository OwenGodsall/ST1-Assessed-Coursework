"""Absorbance logger for the AS7343 juice rig (Arduino running manual_read.ino).

    python spectrometer_logger.py [--port COMx] [--outdir DIR]
"""

import argparse
import csv
import math
import os
import time
from datetime import datetime

import serial
from serial.tools import list_ports

BANDS = {"F1_405": 405, "F2_425": 425, "F3_475": 475, "F4_515": 515,
         "F5_550": 550, "F6_640": 640, "F7_690": 690, "F8_745": 745}
GAINS = ["64x", "128x", "256x"]

RAW_COLUMNS = ["timestamp", "kind", "label", "repeat_index", "kept", "gain",
               "band", "wavelength_nm", "dark", "lit", "net", "flag"]
ABS_COLUMNS = ["timestamp", "label", "gain", "band", "wavelength_nm",
               "blank_mean_net", "blank_sd", "sample_mean_net", "sample_sd",
               "absorbance", "absorbance_sd", "excluded_reason"]


class MeasurementError(Exception):
    pass


def now():
    return datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- device

def find_port():
    ports = list_ports.comports()
    matches = ([p for p in ports if p.vid == 0x2341]
               or [p for p in ports if "arduino" in (p.description or "").lower()])
    if not matches:
        raise SystemExit("No Arduino found. Use --port COMx.")
    if len(matches) == 1:
        return matches[0].device
    for i, p in enumerate(matches):
        print(f"{i}: {p.device} ({p.description})")
    return matches[int(input("Which port? "))].device


class Arduino:
    def __init__(self, port):
        try:
            self.ser = serial.Serial(port, 115200, timeout=0.2)
        except serial.SerialException as e:
            raise SystemExit(f"Could not open {port} ({e}). "
                             "Is the Arduino Serial Monitor still open?")
        self.port = port
        self.gain = None
        self.wait_for_ready()

    def readline(self):
        return self.ser.readline().decode(errors="replace").strip()

    def wait_for_ready(self, timeout=5):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            line = self.readline()
            if line.startswith("as7343 not found"):
                raise SystemExit(line)
            if line.startswith("ready"):
                return
        # The Nano 33 BLE does not reset when the port opens, so this is normal.
        print("No 'ready' line received; assuming the sketch is already running.")

    def send(self, char):
        self.ser.reset_input_buffer()
        self.ser.write(char.encode())

    def reply(self, char, timeout=2):
        """Send a command and return the first non-empty reply line."""
        self.send(char)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            line = self.readline()
            if line:
                return line
        raise MeasurementError(f"No reply to '{char}'.")

    def led(self, on):
        return self.reply("1" if on else "0")

    def scan(self):
        self.send("i")
        lines, deadline = [], time.monotonic() + 2
        while time.monotonic() < deadline:
            line = self.readline()
            if line:
                lines.append(line)
        return lines

    def cycle_gain(self):
        line = self.reply("g")  # "gain 128x"
        self.gain = line.split()[1]
        return self.gain

    def measure_once(self, timeout=10):
        """One dark/lit measurement: {"timestamp", "gain", "bands": {band: row}}."""
        self.send("r")
        lines, deadline = [], time.monotonic() + timeout
        while not lines or lines[-1] != "end":
            if time.monotonic() > deadline:
                raise MeasurementError("Timed out waiting for 'end'.")
            line = self.readline()
            if line.startswith("error:"):
                raise MeasurementError(line)
            if line:
                lines.append(line)

        # Expected: gain line, header, 8 band rows, end.
        if len(lines) != 11 or not lines[0].startswith("gain,"):
            raise MeasurementError(f"Unexpected reply: {lines}")
        gain = lines[0].split(",")[1]
        bands = {}
        for row in lines[2:-1]:
            fields = row.split(",")
            if len(fields) != 5 or fields[0] not in BANDS:
                raise MeasurementError(f"Garbled row: {row!r}")
            band, dark, lit, net, flag = fields
            try:
                bands[band] = {"dark": int(dark), "lit": int(lit),
                               "net": int(net), "flag": flag}
            except ValueError:
                raise MeasurementError(f"Non-integer value in row: {row!r}")
        if len(bands) != len(BANDS):
            raise MeasurementError("Reply is missing bands.")

        self.gain = gain
        return {"timestamp": now(), "gain": gain, "bands": bands}


# ---------------------------------------------------------------- logging

class Log:
    """Raw and absorbance CSVs, created on first write and never overwritten."""

    def __init__(self, outdir):
        self.outdir = outdir
        self.stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.files = {}

    def write(self, name, columns, rows):
        if name not in self.files:
            os.makedirs(self.outdir, exist_ok=True)
            path = os.path.join(self.outdir, f"{name}-{self.stamp}.csv")
            f = open(path, "x", newline="")
            csv.writer(f).writerow(columns)
            self.files[name] = f
            print(f"Logging to {path}")
        f = self.files[name]
        csv.writer(f).writerows(rows)
        f.flush()

    def close(self):
        for f in self.files.values():
            f.close()


# ---------------------------------------------------------------- analysis

def measure_repeats(arduino, log, kind, label, n):
    """Take n + 1 measurements, discard the first, return per-band mean, sd and flags."""
    kept = []
    for i in range(n + 1):
        m = arduino.measure_once()
        log.write("raw-readings", RAW_COLUMNS, [
            [m["timestamp"], kind, label, i, int(i > 0), m["gain"], band,
             BANDS[band], r["dark"], r["lit"], r["net"], r["flag"]]
            for band, r in m["bands"].items()])
        if i > 0:
            kept.append(m)

    gains = {m["gain"] for m in kept}
    if len(gains) > 1:
        raise MeasurementError(f"Gain changed during the set: {gains}.")

    stats = {}
    for band in BANDS:
        nets = [m["bands"][band]["net"] for m in kept]
        mean = sum(nets) / len(nets)
        sd = (math.sqrt(sum((x - mean) ** 2 for x in nets) / (len(nets) - 1))
              if len(nets) > 1 else math.nan)
        bad = {m["bands"][band]["flag"] for m in kept} - {"ok"}
        stats[band] = {"mean": mean, "sd": sd, "bad_flags": bad}
    return {"gain": gains.pop(), "stats": stats}


def absorbance(blank, sample):
    """Per band: (A, sd_A, excluded_reason)."""
    out = {}
    for band in BANDS:
        b, s = blank["stats"][band], sample["stats"][band]
        reason = ""
        if b["bad_flags"] or s["bad_flags"]:
            reason = "flagged " + "/".join(sorted(b["bad_flags"] | s["bad_flags"]))
        elif b["mean"] <= 0 or s["mean"] <= 0:
            reason = "mean net not positive"
        if reason:
            out[band] = (math.nan, math.nan, reason)
            continue
        a = -math.log10(s["mean"] / b["mean"])
        sd_a = math.hypot(s["sd"] / s["mean"], b["sd"] / b["mean"]) / math.log(10)
        out[band] = (a, sd_a, "")
    return out


def print_table(result, absorbances=None):
    print(f"\n{'band':<8}{'nm':>5}{'mean net':>10}{'sd':>8}{'rsd %':>7}"
          + (f"{'A':>8}{'sd A':>8}" if absorbances else ""))
    for band, st in result["stats"].items():
        rsd = 100 * st["sd"] / st["mean"] if st["mean"] > 0 else math.nan
        line = f"{band:<8}{BANDS[band]:>5}{st['mean']:>10.0f}{st['sd']:>8.1f}{rsd:>7.2f}"
        if absorbances:
            a, sd_a, reason = absorbances[band]
            line += f"{a:>8.3f}{sd_a:>8.3f}  {reason}"
        elif st["bad_flags"]:
            line += "  flagged " + "/".join(sorted(st["bad_flags"]))
        print(line)
    print()


# ---------------------------------------------------------------- command loop

HELP = """blank | sample <label> | gain [64|128|256] | led on|off | scan
status | repeats <n> | help | quit"""


def run(arduino, log):
    blank = None
    repeats = 5
    n_samples = 0

    while True:
        cmd, _, arg = input("> ").strip().partition(" ")
        arg = arg.strip()
        try:
            if cmd == "quit":
                return

            elif cmd == "blank":
                input("Place water in the cuvette and press Enter")
                blank = None
                blank = measure_repeats(arduino, log, "blank", "water", repeats)
                print_table(blank)
                unstable = [b for b, st in blank["stats"].items()
                            if st["mean"] > 0 and st["sd"] / st["mean"] > 0.05]
                if unstable:
                    print(f"Warning: relative sd above 5 percent on {unstable}. "
                          "The rig is unstable (LED drift or light leak).")

            elif cmd == "sample":
                if not arg:
                    print("Usage: sample <label>")
                elif blank is None:
                    print("No blank held. Run 'blank' first.")
                elif arduino.gain != blank["gain"]:
                    print("Gain differs from the blank. Re-run the blank at the new gain.")
                else:
                    input(f"Place {arg} in the cuvette and press Enter")
                    sample = measure_repeats(arduino, log, "sample", arg, repeats)
                    if sample["gain"] != blank["gain"]:
                        print("Gain differs from the blank. Re-run the blank at the new gain.")
                        continue
                    result = absorbance(blank, sample)
                    log.write("absorbance-results", ABS_COLUMNS, [
                        [now(), arg, sample["gain"], band, BANDS[band],
                         blank["stats"][band]["mean"], blank["stats"][band]["sd"],
                         sample["stats"][band]["mean"], sample["stats"][band]["sd"],
                         a, sd_a, reason]
                        for band, (a, sd_a, reason) in result.items()])
                    n_samples += 1
                    print_table(sample, result)

            elif cmd == "gain":
                target = arg.rstrip("x") + "x" if arg else None
                if target and target not in GAINS:
                    print("Gain must be 64, 128 or 256.")
                    continue
                for _ in range(3):
                    if arduino.cycle_gain() == target or target is None:
                        break
                print(f"Gain is {arduino.gain}. Blank cleared; run 'blank' again.")
                blank = None

            elif cmd == "led" and arg in ("on", "off"):
                print(arduino.led(arg == "on"))

            elif cmd == "scan":
                print("\n".join(arduino.scan()))

            elif cmd == "status":
                print(f"port {arduino.port}, gain {arduino.gain or 'unknown'}, "
                      f"blank {'held' if blank else 'none'}, "
                      f"{n_samples} samples, {repeats} repeats")

            elif cmd == "repeats" and arg.isdigit() and int(arg) > 0:
                repeats = int(arg)

            else:
                print(HELP)

        except MeasurementError as e:
            print(f"Measurement failed: {e}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port")
    parser.add_argument("--outdir", default="spectrometer-data")
    args = parser.parse_args()

    arduino = Arduino(args.port or find_port())
    log = Log(args.outdir)
    try:
        run(arduino, log)
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        try:
            arduino.led(False)
        except Exception:
            print("Could not confirm the LED is off.")
        arduino.ser.close()
        log.close()


if __name__ == "__main__":
    main()
