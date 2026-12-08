"""Regenerate rig-test summaries from raw rig-test CSV files.

    python src/rig_test_report.py src/spectrometer-data/rig-tests/leak/rig-test-leak-20261204-101500.csv
    python src/rig_test_report.py src/spectrometer-data/rig-tests/*/rig-test-*.csv

For each raw file this reruns the analysis in rig_tests.py, prints the same
table, and compares the regenerated summary rows with the sibling
-summary.csv written by rig_tests.py. Nothing is written. The report reads the
raw data alone, so the results can be checked later.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

import rig_tests as rt

RAW_NAME = re.compile(r"^rig-test-(leak|warmup|reseat|range)-\d{8}-\d{6}\.csv$")
INT_FIELDS = ["repeat_index", "kept", "integration_x", "wavelength_nm", "dark", "lit", "net"]


def read_raw(path):
    """Read a raw CSV into the same row shape that rig_tests.py keeps in memory."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in INT_FIELDS:
            r[k] = int(r[k])
    return rows


def check(path):
    m = RAW_NAME.match(path.name)
    if not m:
        print(f"Skipped {path.name}: not a raw rig-test file.")
        return False
    res = rt.ANALYSERS[m.group(1)](read_raw(path))
    print(rt.render(res))

    summary = path.with_name(path.stem + "-summary.csv")
    if not summary.exists():
        print(f"\nNo summary file next to {path.name}; printed only.")
        return True
    with open(summary, newline="") as f:
        saved = list(csv.reader(f))
    regenerated = [rt.SUMMARY_HEADER] + res["table"]
    if saved == regenerated:
        print(f"\nReproduced {summary.name}: {len(res['table'])} rows identical.")
        return True
    print(f"\nDIFFERS from {summary.name}:")
    for i, (a, b) in enumerate(zip(saved, regenerated)):
        if a != b:
            print(f"  row {i}: saved {a} regenerated {b}")
            break
    print(f"  saved {len(saved)} rows, regenerated {len(regenerated)} rows")
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("files", nargs="+", type=Path, help="raw rig-test-*.csv files")
    args = parser.parse_args(argv)
    ok = True
    for i, path in enumerate(args.files):
        if i:
            print("\n" + "=" * 72 + "\n")
        ok = check(path) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
