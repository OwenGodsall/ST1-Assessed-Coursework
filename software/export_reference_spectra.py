"""Export the 9 December reference spectra to one long-format CSV.

Uses the same parsing as compare_reference_spectra.py (file name -> juice, concentration, batch;
'nm,Abs' table -> wavelength and absorbance) on the unzipped folder data/reference-data/.

Writes (new, time-stamped; never overwrites):
  data/reference-spectra/reference-spectra-STAMP.csv
  columns: juice, batch, concentration_percent, reference_file, wavelength_nm, reference_absorbance

Run from any folder:  .venv\\Scripts\\python.exe software\\export_reference_spectra.py
"""

import csv
import sys
from datetime import datetime
from pathlib import Path

SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from compare_reference_spectra import parse_reference_name, parse_reference_text  # noqa: E402

REFERENCE_DIR = SRC.parent / "data" / "reference-data" / "09dec_juices_batches_shared_files"
OUT_DIR = SRC.parent / "data" / "reference-spectra"


def main():
    rows, skipped, notes = [], [], []
    for path in sorted(REFERENCE_DIR.glob("*.TXT")):
        parsed = parse_reference_name(path.name)
        if parsed is None:
            skipped.append(path.name)
            continue
        juice, concentration, batch, note = parsed
        if note:
            notes.append(note)
        text = path.read_bytes().decode("utf-8-sig", errors="replace")
        wavelengths, absorbance = parse_reference_text(text)
        for nm, value in zip(wavelengths, absorbance):
            rows.append({
                "juice": juice,
                "batch": batch,
                "concentration_percent": f"{concentration:g}",
                "reference_file": path.name,
                "wavelength_nm": f"{nm:g}",
                "reference_absorbance": f"{value:.3f}",
            })

    run_stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"reference-spectra-{run_stamp}.csv"
    with open(out_path, "x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    scans = len({r["reference_file"] for r in rows})
    print(f"Scans exported: {scans}, rows: {len(rows)}")
    print(f"Skipped (not scans): {skipped}")
    for note in notes:
        print(f"NOTE {note}")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
