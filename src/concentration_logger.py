"""Concentration series for the AS7343 juice rig.

Takes a blank (water in the cuvette), then one sample at a time. Each sample's
concentration is typed at the prompt. Raw readings and per-band absorbance are
written to CSV with the concentration on every row. Measurement, blank and
absorbance code is imported from spectrometer_logger.py. Each sample's juice name
is asked at the prompt and defaults to the previous sample's juice.

    python concentration_logger.py [--port COMx] [--outdir DIR]
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spectrometer_logger as sl  # noqa: E402

REPEATS = 5   # measurements per blank or sample, all kept (sl.DISCARD = 0 since 14 December 2026)

CONC_COLUMNS = ["timestamp", "sample_index", "juice", "concentration", "concentration_unit",
                "gain", "integration_x", "band", "wavelength_nm",
                "blank_mean_net", "blank_sd", "sample_mean_net", "sample_sd",
                "absorbance", "absorbance_sd", "excluded_reason"]

DEFAULT_OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "spectrometer-data", "concentration-series")


STANDARD_GAIN = "256x"
STANDARD_INTEGRATION = 4   # multiple of the 1x integration


def report_settings(arduino):
    """Print the gain and integration the sketch is using. Does not change them."""
    arduino.measure_once()   # reports the current gain and integration; result not kept
    print(f"Settings in use: gain {arduino.gain}, integration {arduino.integration}x.")
    if (arduino.gain, arduino.integration) != (STANDARD_GAIN, STANDARD_INTEGRATION):
        print(f"Note: the standard is gain {STANDARD_GAIN}, integration {STANDARD_INTEGRATION}x.")


def take_blank(arduino, log):
    input("Place water in the cuvette and press Enter")
    blank = sl.measure_repeats(arduino, log, "blank", "water", REPEATS)
    sl.print_table(blank)
    unstable = [b for b, st in blank["stats"].items()
                if st["mean"] > 0 and st["sd"] / st["mean"] > 0.05]
    if unstable:
        print(f"Warning: relative sd above 5 percent on {unstable}. "
              "The rig is unstable (LED drift or light leak).")
    return blank


def run(arduino, log):
    report_settings(arduino)
    unit = input("Concentration unit (for example %, mg/mL): ").strip()
    juice = ""
    blank = take_blank(arduino, log)
    index = 0

    while True:
        raw = input("Concentration of next sample, 'blank' to re-blank, "
                    "or Enter to finish: ").strip()
        if not raw:
            break
        if raw.lower() == "blank":
            blank = take_blank(arduino, log)
            continue
        try:
            conc = float(raw)
        except ValueError:
            print("Enter a number, 'blank', or press Enter to finish.")
            continue

        prompt = f"Juice for this sample [{juice}]: " if juice else "Juice for this sample: "
        typed = input(prompt).strip()
        if typed:
            juice = typed
        if not juice:
            print("A juice name is needed. Sample not recorded.")
            continue

        try:
            input(f"Place the {juice} {conc:g} {unit} sample in the cuvette and press Enter")
            sample = sl.measure_repeats(arduino, log, "sample", f"{juice} {conc:g}", REPEATS)
        except sl.MeasurementError as e:
            print(f"Measurement failed: {e}. Sample not recorded.")
            continue

        if sample["gain"] != blank["gain"] or sample["integration"] != blank["integration"]:
            print("Gain or integration differs from the blank. Sample not recorded; "
                  "re-blank and measure again.")
            continue

        index += 1
        result = sl.absorbance(blank, sample)
        log.write("concentration-results", CONC_COLUMNS, [
            [sl.now(), index, juice, conc, unit, sample["gain"], sample["integration"],
             band, sl.BANDS[band],
             blank["stats"][band]["mean"], blank["stats"][band]["sd"],
             sample["stats"][band]["mean"], sample["stats"][band]["sd"],
             a, sd_a, reason]
            for band, (a, sd_a, reason) in result.items()])
        print(f"Sample {index}: {juice} {conc:g} {unit} recorded.")
        sl.print_table(sample, result)

    print(f"Finished. {index} samples recorded.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port")
    parser.add_argument("--outdir", default=DEFAULT_OUTDIR)
    args = parser.parse_args()

    arduino = sl.Arduino(args.port or sl.find_port())
    log = sl.Log(args.outdir)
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
