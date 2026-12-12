"""Device spectra against reference spectrophotometer spectra, 9 December batches.

Reads:
  - reference-data.zip: one teaching-lab spectrophotometer scan per sample (400 to 800 nm, 5 nm),
    file names such as A_01-1.TXT (juice letter, concentration code, batch suffix).
  - spectrometer-data/concentration-series/juice-analysis-set-20261212.csv: device absorbance per
    band for every sample, with Owen's batch numbers.

Writes (new, time-stamped names; nothing is overwritten):
  - spectrometer-data/reference-comparison/plots/device-vs-reference-<juice>-STAMP.png
      one figure per juice, 3 rows (batch 1, 2, 3) by 6 columns (concentration)
  - spectrometer-data/reference-comparison/reference-comparison-STAMP.csv
      one row per sample and device band, with the reference value at the same wavelength

Run from any folder:  .venv\\Scripts\\python.exe src\\compare_reference_spectra.py
"""

import csv
import math
import re
import zipfile
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SRC = Path(__file__).resolve().parent
REFERENCE_ZIP = SRC / "reference-data.zip"
ANALYSIS_CSV = SRC / "spectrometer-data" / "concentration-series" / "juice-analysis-set-20261212.csv"
OUT_DIR = SRC / "spectrometer-data" / "reference-comparison"

# Reference file names: <juice letter>_<concentration code>-<batch>.TXT, with batch suffix "-1", "_2", "-3".
JUICE_CODES = {"A": "apple", "B": "blackcurrant", "C": "cranberry", "O": "orange", "P": "pineapple"}
CONCENTRATION_CODES = {
    "005": 5, "01": 10, "015": 15, "02": 20, "03": 30, "035": 35,
    "04": 40, "05": 50, "055": 55, "07": 70, "1": 100,
}
# "C_7-3.TXT" is probably C_07-3.TXT with a missing zero. Mapped to 70 % and reported.
CONCENTRATION_ALIASES = {"7": 70}
NAME_PATTERN = re.compile(r"^([A-Z])_([0-9]+)[-_]([123])\.TXT$", re.IGNORECASE)
BATCH_SUFFIX_TO_LABEL = {"1": "batch 1", "2": "batch 2", "3": "batch 3"}
REFERENCE_RANGE_NM = (400.0, 800.0)
PLOT_JUICE_ORDER = ["apple", "orange", "pineapple", "blackcurrant", "cranberry"]
BATCH_LABELS = ["batch 1", "batch 2", "batch 3"]
SATURATION_ABS = 3.0  # the reference instrument reads 3.000 at its upper limit


def stamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def parse_reference_text(text):
    """Return (wavelengths, absorbance) from one reference scan. Stops at the 'nm,Abs' header."""
    lines = text.lstrip("﻿").splitlines()
    header_index = None
    for i, line in enumerate(lines):
        if line.strip().lower() == "nm,abs":
            header_index = i
            break
    if header_index is None:
        raise ValueError("no 'nm,Abs' header line")
    wavelengths, absorbance = [], []
    for line in lines[header_index + 1:]:
        if not line.strip():
            continue
        nm_text, abs_text = line.split(",")[:2]
        wavelengths.append(float(nm_text))
        absorbance.append(float(abs_text))
    return np.array(wavelengths), np.array(absorbance)


def parse_reference_name(name):
    """Return (juice, concentration_percent, batch_label, note) or None for files that are not scans."""
    base = Path(name).name
    match = NAME_PATTERN.match(base)
    if not match:
        return None
    letter, code, suffix = match.group(1).upper(), match.group(2), match.group(3)
    if letter not in JUICE_CODES:
        raise ValueError(f"{base}: unknown juice letter {letter}")
    note = ""
    if code in CONCENTRATION_CODES:
        concentration = CONCENTRATION_CODES[code]
    elif code in CONCENTRATION_ALIASES:
        concentration = CONCENTRATION_ALIASES[code]
        note = f"{base}: concentration code '{code}' read as {concentration} %"
    else:
        raise ValueError(f"{base}: unknown concentration code {code}")
    return JUICE_CODES[letter], float(concentration), BATCH_SUFFIX_TO_LABEL[suffix], note


def load_reference():
    """Return {(juice, concentration, batch_label): (wavelengths, absorbance, file_name)} and notes."""
    spectra, notes, skipped = {}, [], []
    with zipfile.ZipFile(REFERENCE_ZIP) as archive:
        for member in archive.namelist():
            if member.endswith("/"):
                continue
            parsed = parse_reference_name(member)
            if parsed is None:
                skipped.append(Path(member).name)
                continue
            juice, concentration, batch, note = parsed
            if note:
                notes.append(note)
            text = archive.read(member).decode("utf-8-sig", errors="replace")
            wavelengths, absorbance = parse_reference_text(text)
            key = (juice, batch, concentration)
            if key in spectra:
                raise ValueError(f"duplicate reference scan for {key}")
            spectra[key] = (wavelengths, absorbance, Path(member).name)
    return spectra, notes, skipped


def to_float(text):
    text = (text or "").strip()
    return float(text) if text else math.nan


def load_device():
    """Return {(juice, batch_label, concentration): [band rows sorted by wavelength]} for batches 1 to 3."""
    grouped = {}
    with open(ANALYSIS_CSV, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["batch"] not in BATCH_LABELS:
                continue
            key = (row["juice"], row["batch"], float(row["concentration"]))
            grouped.setdefault(key, []).append({
                "band": row["band"],
                "wavelength_nm": float(row["wavelength_nm"]),
                "absorbance": to_float(row["absorbance"]),
                "absorbance_sd": to_float(row["absorbance_sd"]),
                "excluded_reason": row["excluded_reason"],
                "source_file": row["source_file"],
                "timestamp": row["timestamp"],
            })
    for key in grouped:
        grouped[key].sort(key=lambda r: r["wavelength_nm"])
    return grouped


def reference_at(wavelengths, absorbance, nm):
    """Reference absorbance at an exact 5 nm grid point, or nan if outside the scan."""
    if not (REFERENCE_RANGE_NM[0] <= nm <= REFERENCE_RANGE_NM[1]):
        return math.nan
    index = np.where(np.isclose(wavelengths, nm))[0]
    return float(absorbance[index[0]]) if index.size else math.nan


def main():
    reference, notes, skipped = load_reference()
    device = load_device()

    print(f"Reference scans parsed: {len(reference)}")
    print(f"Skipped zip entries (not scans): {skipped}")
    for note in notes:
        print(f"NOTE {note}")

    device_keys, reference_keys = set(device), set(reference)
    only_device = sorted(device_keys - reference_keys)
    only_reference = sorted(reference_keys - device_keys)
    print(f"Device samples (batches 1 to 3): {len(device_keys)}")
    print(f"Matched pairs: {len(device_keys & reference_keys)}")
    print(f"Device samples with no reference scan: {only_device}")
    print(f"Reference scans with no device sample: {only_reference}")

    run_stamp = stamp()
    plot_dir = OUT_DIR / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / f"reference-comparison-{run_stamp}.csv"

    csv_rows = []
    summary_lines = []
    for juice in PLOT_JUICE_ORDER:
        concentrations = sorted({k[2] for k in device_keys if k[0] == juice})
        fig, axes = plt.subplots(3, len(concentrations), figsize=(3.0 * len(concentrations), 8.6),
                                 sharex=True, sharey=True, squeeze=False)
        y_top = 0.2
        y_bottom = 0.0
        for row_index, batch in enumerate(BATCH_LABELS):
            for col_index, conc in enumerate(concentrations):
                ax = axes[row_index][col_index]
                key = (juice, batch, conc)
                if key not in device:
                    ax.text(0.5, 0.5, "no sample", ha="center", va="center", transform=ax.transAxes,
                            color="0.5")
                    ax.set_axis_off()
                    ax.set_title(f"{batch} · {conc:g} %", fontsize=9)
                    continue
                if key not in reference:
                    raise ValueError(f"device sample {key} has no reference scan")
                ref_wl, ref_abs, ref_file = reference[key]
                bands = device[key]
                plotted = [b for b in bands if REFERENCE_RANGE_NM[0] <= b["wavelength_nm"] <= REFERENCE_RANGE_NM[1]]
                ax.plot(ref_wl, ref_abs, color="0.25", lw=1.0, label="reference")
                wl = np.array([b["wavelength_nm"] for b in plotted])
                ab = np.array([b["absorbance"] for b in plotted])
                sd = np.array([b["absorbance_sd"] for b in plotted])
                ax.errorbar(wl, ab, yerr=sd, fmt="o", ms=3.5, color="#c0392b", ecolor="#c0392b",
                            elinewidth=0.8, capsize=1.5, label="device")
                if np.nanmax(ref_abs) >= SATURATION_ABS - 1e-9:
                    ax.text(0.98, 0.95, "ref at 3.0", ha="right", va="top", transform=ax.transAxes,
                            fontsize=7, color="0.4")
                finite_top = np.nanmax(np.concatenate([ref_abs[ref_wl <= REFERENCE_RANGE_NM[1]],
                                                       ab + np.nan_to_num(sd)]))
                y_top = max(y_top, float(finite_top) + 0.05)
                y_bottom = min(y_bottom, float(np.nanmin(np.concatenate([ref_abs, ab]))) - 0.05)
                ax.set_title(f"{batch} · {conc:g} %", fontsize=9)
                
                ax.set_xlim(*REFERENCE_RANGE_NM)

                for b in bands:
                    ref_value = reference_at(ref_wl, ref_abs, b["wavelength_nm"])
                    dev = b["absorbance"]
                    csv_rows.append({
                        "juice": juice, "batch": batch, "concentration_percent": f"{conc:g}",
                        "band": b["band"], "wavelength_nm": f"{b['wavelength_nm']:g}",
                        "device_absorbance": "" if math.isnan(dev) else f"{dev:.6f}",
                        "device_absorbance_sd": "" if math.isnan(b["absorbance_sd"]) else f"{b['absorbance_sd']:.6f}",
                        "reference_absorbance": "" if math.isnan(ref_value) else f"{ref_value:.3f}",
                        "device_minus_reference": ("" if (math.isnan(dev) or math.isnan(ref_value))
                                                   else f"{dev - ref_value:.6f}"),
                        "device_excluded_reason": b["excluded_reason"],
                        "device_source_file": b["source_file"],
                        "reference_file": ref_file,
                    })

        for ax in axes[:, 0]:
            ax.set_ylabel("absorbance")
        for ax in axes[-1, :]:
            ax.set_xlabel("wavelength (nm)")
            ax.set_xticks([400, 500, 600, 700, 800])
        for ax in axes.flat:
            ax.set_ylim(y_bottom, y_top)
        handles, labels = axes[0][0].get_legend_handles_labels()
        if not handles:
            for ax in axes.flat:
                if ax.get_legend_handles_labels()[0]:
                    handles, labels = ax.get_legend_handles_labels()
                    break
        fig.legend(handles, labels, loc="upper right", ncol=2, frameon=False, fontsize=9)
        fig.suptitle(f"{juice.capitalize()}: device spectra (points, ±1 SD) over reference spectra (line). "
                     f"NIR_855 is outside the reference range and is not plotted.", fontsize=10, y=0.995)
        fig.tight_layout(rect=(0, 0, 1, 0.95))

        plot_path = plot_dir / f"device-vs-reference-{juice}-{run_stamp}.png"
        if plot_path.exists():
            raise FileExistsError(plot_path)
        fig.savefig(plot_path, dpi=150)
        plt.close(fig)
        print(f"Wrote {plot_path}")

        diffs = [float(r["device_minus_reference"]) for r in csv_rows
                 if r["juice"] == juice and r["device_minus_reference"] != ""]
        if diffs:
            rms = math.sqrt(sum(d * d for d in diffs) / len(diffs))
            summary_lines.append(f"{juice}: {len(diffs)} bands compared, RMS difference {rms:.4f}, "
                                 f"mean difference {sum(diffs) / len(diffs):+.4f}")

    with open(csv_path, "x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)
    print(f"Wrote {csv_path} ({len(csv_rows)} rows)")
    print("Device minus reference, at the device band wavelengths:")
    for line in summary_lines:
        print("  " + line)


if __name__ == "__main__":
    main()
