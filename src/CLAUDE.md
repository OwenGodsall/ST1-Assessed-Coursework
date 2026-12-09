# src/: code and data map for agents

This file maps everything in `src/`: what each script does, what it reads and writes, and where every data file came from. The project rules in the root `CLAUDE.md` (logging, writing style, file naming, guardrails) apply in full; this file is the detailed reference for the code and data. Written 9 December 2026; last updated 9 December 2026.

Paths below are relative to `src/` unless they start with the project root folder name.

## 1. Before you run anything

- **Python environment.** Use the project `.venv` (Python 3.13, at the project root). Owen installs packages; do not install into it yourself. If an import fails, tell him which package is missing.

| Package (pip name) | Needed by |
|---|---|
| `pyserial` | all loggers, `rig_tests.py` (import name `serial`) |
| `numpy` | `settling_analysis.py`, `export_device_model.py`, both notebooks |
| `matplotlib` | all plotting scripts, both notebooks |
| `pandas` | `settling_analysis.py`, `export_device_model.py`, both notebooks |
| `scipy` | `export_device_model.py`, `juice_pipeline_evaluation.ipynb` |
| `scikit-learn` | `export_device_model.py`, `juice_pipeline_evaluation.ipynb` (import name `sklearn`) |
| `ipykernel` | running either notebook on the `.venv` kernel |
| `ydata-profiling` | section 4 of `juice_pipeline_evaluation.ipynb` only (optional; the rest of the notebook runs without it) |

- As of 9 December 2026, `.venv` held `numpy`, `matplotlib` and `pyserial`; Owen is installing the rest. The notebooks were last saved with a kernel called "Python 3.12 (CW2)" from another environment. Select the `.venv` kernel before running them.
- The loggers, `rig_tests.py`, `rig_test_report.py`, `rig_test_plots.py`, `plot_spectra.py`, `plot_concentration_series.py` and the tests need only the first three packages.
- **Working directory.** Most scripts locate their data from their own file path, so they run from anywhere. Exceptions: `juice_pipeline_evaluation.ipynb` uses `Path("spectrometer-data/concentration-series")`, so it must run with `src/` as the working directory. `calibration-comparison.ipynb` accepts either the project root or `src/`.
- **Tests** (no hardware needed; they write only to a temporary folder):
  `.venv\Scripts\python.exe -m unittest discover -s src/tests -v` from the project root. 16 tests cover `rig_tests.py` and `rig_test_report.py` against `tests/mock_arduino.py`.
- **Hardware.** Every logger needs the Arduino Nano 33 BLE on USB with the right sketch loaded (see section 3). Close the Arduino IDE Serial Monitor first: it holds the port. Agents cannot run hardware sessions; Owen does.

## 2. The measurement in one paragraph

An AS7343 sensor reads 12 channels through a 1 cm cuvette lit by an LED on pin D7. Each measurement is a dark read (LED off) then a lit read (LED on); `net = lit - dark` per band. A band is flagged `weak` if net < 50 counts and `saturated` if lit >= 65000. Each blank or sample is six measurements; the first is discarded (`kept = 0`), five are kept. Absorbance per band is `A = -log10(mean net sample / mean net blank)`, with `absorbance_sd` propagated from the two standard deviations. A band is excluded (A = `nan`, reason in `excluded_reason`) if any kept reading in the blank or the sample was flagged, or a mean is not positive. **The standard setting since 4 December is gain 256x, integration 4x.** `absorbance_sd` reflects only back-to-back readings of one fill; it does not include reseating, refilling or carton variation.

Bands (sensor order, which is also the order of rows in every CSV): `F1_405, F2_425, F3_475, F4_515, F5_550, F6_640, F7_690, F8_745, FZ_450, FY_555, FXL_600, NIR_855`. The suffix is the nominal centre wavelength in nm. Sort by `wavelength_nm` before plotting a spectrum. "Core" bands are those with mean water net counts above 1000 at the test setting; in practice everything except F1_405 and F8_745.

## 3. Code map

### Shared core

| File | What it does |
|---|---|
| `spectrometer_logger.py` | Interactive absorbance logger for `sketches/manual_read`. Commands at the `>` prompt: `blank`, `sample <label>`, `gain`, `t` (integration), `led on/off`, `scan`, `status`, `repeats`, `quit`. Defines the shared pieces other scripts import: `BANDS`, `RAW_COLUMNS`, `ABS_COLUMNS`, `Arduino` (serial protocol), `Log` (CSV writer that opens files in `"x"` mode, so it never overwrites), `measure_repeats`, `absorbance`, `print_table`, `find_port`. Writes `raw-readings-STAMP.csv` and `absorbance-results-STAMP.csv` to `spectrometer-data/juice-sessions/`. |

Do not change the signatures or behaviour of the shared pieces without checking every importer: `button_logger.py`, `concentration_logger.py`, `rig_tests.py` (and through it `rig_test_report.py` and the tests).

Serial protocol of `manual_read.ino` (115200 baud): `x` returns `gain,256x,int_4x`, a header line, 12 band rows `band,dark,lit,net,flag`, then `end`. `r` is the older 8-band reply. `g` cycles gain (64x, 128x, 256x), `t` cycles integration (1x, 2x, 4x, 8x; about 281 ms per cycle at 1x), `1`/`0` hold the LED on/off, `i` is an I2C scan. Power-on state is 256x, 1x, LED off, so every script must set 4x itself or report it.

### Data collection (need the rig)

| File | Sketch | Purpose | Writes to |
|---|---|---|---|
| `concentration_logger.py` | `manual_read` | Concentration series: unit, one water blank, then concentration and juice name per sample; `blank` at the prompt re-blanks. Warns if the setting is not 256x/4x but does not change it. Every juice dataset since 4 December was taken with this. | `spectrometer-data/concentration-series/`: `raw-readings-STAMP.csv`, `concentration-results-STAMP.csv` |
| `rig_tests.py` | `manual_read` | Rig validation, one test per run: `range`, `warmup`, `leak`, `reseat --label ...`. Sets gain and integration itself (default 256x, 4x). Contains the pass/fail thresholds and the analysis functions (`ANALYSERS`). | `spectrometer-data/rig-tests/<test>/`: `rig-test-<test>-STAMP.csv`, `...-summary.csv`; warm-up also a PNG in `plots/` |
| `button_logger.py` | `button_read` | Receives readings taken with the button on the device and logs them in the logger's CSV format; absorbance written on Ctrl+C. Requires `--label`. | `spectrometer-data/juice-sessions/` |
| `capture-serial.ps1` | `button_read` | PowerShell alternative to `button_logger.py`. Saves every serial line to a text file and rebuilds the CSVs. Its absorbance CSV has an extra `sample_reading` column. `-ReplayFile` replays a saved capture. | `spectrometer-data/serial-captures/device-<label>-STAMP.txt`, plus CSVs in `juice-sessions/` |

### Analysis and plotting (no rig needed)

| File | Inputs | Outputs | Notes |
|---|---|---|---|
| `plot_spectra.py` | one `absorbance-results-*.csv` (command-line argument) | spectra PNG next to the input's folder | Absorbance with error bars, and net counts. For the 19 November style files. |
| `plot_concentration_series.py` | one or more `concentration-results-*.csv` | `concentration-series/plots/concentration-plot-STAMP.png` | One line per concentration; opacity rises with concentration. |
| `rig_test_report.py` | raw `rig-test-*.csv` files (arguments) | nothing written; prints | Re-runs the `rig_tests.py` analysis from the raw CSV and checks it against the sibling `-summary.csv`. Use it to verify any rig-test number. |
| `rig_test_plots.py` | **hard-coded** paths to the leak, warmup and reseat runs of 3 and 4 December | PNGs in each test's `plots/`, stamped with the run time | Checks its numbers against the summary CSVs before plotting. Edit the constants at the top to point at other runs. |
| `settling_analysis.py` | four warm-up-mode runs: opening blank, juice, re-mix, closing blank (arguments) | `rig-tests/settling-analysis/`: `settling-absorbance-`, `settling-summary-`, `settling-fit-STAMP.csv`, `plots/settling-plot-STAMP.png` | Blank interpolated linearly in time between opening and closing blanks (drift correction). Core band list is hard-coded. |
| `juice_pipeline_evaluation.ipynb` | concentration-results CSVs listed in `CSV_PATHS` (section 2): apple `164119`, orange `190106`, pineapple combined, blackcurrant `164524` | inline figures and tables | Sections: load and checks (3), ydata profile (4), spectra (5), shape features: centroid, peak, width, slope, area, spectral entropy (6), leave-one-out classifier comparison (7), effect of dropping F1_405 and F2_425 (8), 80:20 split (9), 5-fold CV and bootstrap on the reduced set (10), linear SVM against multinomial logistic regression (11). `RANDOM_SEED = 42`. The SVM is linear (changed from RBF on 8 December after seeing RBF results, so its scores are optimistic). |
| `juice-pipeline-profile.html` | | | ydata-profiling report, about 6.8 MB. The `to_file` line in the notebook is commented out, so this file is from an earlier run. |
| `calibration-comparison.ipynb` | `spectrometer-data/calibration_data/` | inline | Device absorbance against teaching-lab reference spectra for four coloured samples: agreement metrics (nominal wavelength and +/-10 nm window), rank order per channel, plots. |
| `export_device_model.py` | the four concentration-results CSVs in its `CSV_PATHS` (same files as the notebook) | `../sketches/juice_classifier/model_params.h`, `device_model/test_vectors.csv` | Refits the section 10 model (StandardScaler + linear SVC, C = 1.0, five shape features, F1_405 and F2_425 dropped) on all complete spectra (38 in the 8 December export), checks the one-vs-one vote against scikit-learn, then writes. Overwrites both outputs on every run: ask before running. |

### Tests

| File | What it is |
|---|---|
| `tests/mock_arduino.py` | Fake rig that answers the `manual_read` commands, with simulated time and fault hooks (light leak, warm-up drift, linear drift, reinsertion noise, light scale). Base counts are the 4x water means from `juice-sessions/raw-readings-20261202-115338.csv`. |
| `tests/test_rig_tests.py` | Unit tests for `rig_tests.py` and `rig_test_report.py`. |

### Generated, do not edit by hand

- `../sketches/juice_classifier/model_params.h` and `device_model/test_vectors.csv` (from `export_device_model.py`). `test_vectors.csv` holds 38 rows: per-band absorbance, the five features, the predicted juice and per-juice confidence that the board code must reproduce.
- Every CSV and PNG under `spectrometer-data/`.

## 4. Data map: `spectrometer-data/`

All timestamps in file names are `YYYYMMDD-HHMMSS`. For logger CSVs the stamp is when the session started. **For plots the stamp is when the plot was written, not the session time**: confirm which session a plot shows from its values or from the log.

### 4.1 `juice-sessions/`: first neat-juice runs and the integration test

| File | Contents | Status |
|---|---|---|
| `raw-readings-` / `absorbance-results-20261119-174523.csv` | Session 1, 19 Nov: water blank, then neat apple, blackcurrant, pineapple, orange, one fill each. 8 bands only, **no `integration_x` column** (1x). | Pilot data, older format |
| `raw-readings-` / `absorbance-results-20261119-192902.csv` | Session 2, 19 Nov: same fills re-measured, same format. | Pilot data, older format |
| `raw-readings-20261202-115338.csv` | Water blank at 1x, 2x, 4x and 8x, 12 bands. Blanks only, no absorbance file. | Integration test; basis of the mock rig |
| `plots/spectra-plot-20261119-192355.png` | Session 1 spectra. | Current |
| `plots/spectra-plot-20261119-174523.png` | Session 1, earlier version with the legend over a point. | Superseded |
| `plots/spectra-plot-20261119-193716.png` | Probably session 2, not confirmed. | Unconfirmed |

### 4.2 `concentration-series/`: dilution series (gain 256x; integration as stated)

Concentration is percent juice by volume in water (stated by Owen for pineapple; not recorded for apple).

| Stamp | Juice | Int. | Concentrations | Status |
|---|---|---|---|---|
| `20261204-164119` | apple | 4x | 10 to 100 (measured out of order) | Used by the notebook and the export. **No `juice` column; raw labels are bare numbers** (`10`, `100`). The closing blank in the raw file is not used in any absorbance. |
| `20261204-190106` | orange | 4x | 10 to 100 | Used by the notebook and the export |
| `20261204-192844` | orange | **8x** | 30 to 100 | Not used; not described in the log. Ask Owen before using. |
| `20261208-120157` | pineapple | 4x | 100 down to 10 | First run. Owen kept 10 to 80 % from it; its 90 and 100 % are superseded. The current `model_params.h` was trained on this file (see below). |
| `20261208-124222` | pineapple | 4x | 80 (fresh dilution) | Not used (Owen's decision) |
| `20261208-125409` | pineapple | 4x | 90, 100 (same mixtures) | Kept for 90 and 100 % |
| `20261208-pineapple-combined` | pineapple | 4x | 10 to 100 | **Owen's kept pineapple series**: 10 to 80 from `120157`, 90 and 100 from `125409`, rows copied unchanged, plus a `source_file` column. No raw file of its own. Used by the notebook and the export since 9 December. |
| `20261208-164225` | (water only) | 1x | none | Raw file only: one blank at 1x, no results file. Not in the log. |
| `20261208-164524` | blackcurrant | 4x | 10 to 100 | Used by the notebook and the export |
| `20261208-170836` | orange | 4x | 10, 20, 30 | Not used; not described in the log. Ask Owen before using. |
| `20261208-180103` (raw only here) | pink, yellow, blue, green dyes | 4x | 100 | Raw readings for the calibration samples. **Its results file is in `calibration_data/`, not here.** |

**Board model out of date:** on 9 December the pineapple input of both `juice_pipeline_evaluation.ipynb` and `export_device_model.py` was switched to the combined file, and the notebook was re-run. The export has not been re-run, so `../sketches/juice_classifier/model_params.h` and `device_model/test_vectors.csv` are still the 8 December versions, trained with the superseded 90 and 100 % pineapple readings from `120157`. Owen runs the export when he decides to; do not run it unasked.

Plots in `concentration-series/plots/`: the log identifies `concentration-plot-20261204-174312.png` as the apple series and `concentration-plot-20261208-130439.png` as the pineapple combined series. The other four (`20261204-192321`, `-195909`, `-200002`, `20261208-123415`) are not identified in the log.

### 4.3 `calibration_data/`: device against reference spectrophotometer

| File | Contents |
|---|---|
| `concentration-results-20261208-180103.csv` | Device absorbance for pink, yellow, blue, green samples (`juice` column holds the colour, `concentration` = 100), 12 bands, 256x, 4x. |
| `P.TXT`, `Y.TXT`, `B.TXT`, `G.TXT` | Reference absorbance, 400 to 800 nm at 5 nm, from the teaching-lab spectrophotometer. Metadata header, then a `nm,Abs` table. The header Cal and Run date fields read 14/01/00; the real acquisition date is not recorded in the files. NIR_855 is outside the reference range. |

### 4.4 `rig-tests/`: rig validation (all on water unless stated; 256x, 4x)

| Folder | Run | What it is |
|---|---|---|
| `leak/` | `20261203-173359` | External light: lights normal, torch on seams, lights off, lights normal again. |
| `warmup/` | `20261204-115633` | LED warm-up, 20 min, one reading every 30 s. |
| `reseat/` | `20261204-145452` | Cuvette reinsertion, blue dye (label `blue_dye`), 5 sets, opening and closing water blanks. Verdict PASS. |
| `settling-blank-warmup/` | `20261208-140027` | 10 min LED warm-up before the settling test. |
| `settling-blank-open/` | `20261208-141559` | Opening water blank for the settling test. |
| `settling-juice/` | `20261208-142026` | 50 % pineapple left untouched for 15 min. |
| `settling-remix/` | `20261208-144003` | Same fill, mixed and reinserted. |
| `settling-blank-close/` | `20261208-144535` | Closing water blank. |
| `settling-analysis/` | `20261208-153706` | **Use these outputs.** The `20261208-152941` outputs marked the wrong bands as core in the summary (fit and plot were unaffected). |

- Each test folder holds the raw CSV, its `-summary.csv` (long format: `section, band, measure, value`) and a `plots/` folder. No `range` test data exists.
- The settling runs were taken with `rig_tests.py warmup`, which labels every row `water` and `kind = warmup`, **including the juice and re-mix runs**. Identify the contents by folder, not by the `label` column.
- `warmup/plots/` and `leak/plots/` hold several versions from repeated runs of `rig_test_plots.py` (stamps `20261204-143653`, `-144715`, `-150832`, `-150843`). The log uses the `150843` versions. `rig-test-warmup-20261204-115633.png` in `warmup/plots/` is the one `rig_tests.py` wrote itself.

### 4.5 Other

- `serial-captures/device-red-20261203-*.txt`: five button-sketch captures labelled `red` from 3 December. The log still says they are in the root `spectrometer-data/` folder; that folder is now empty and they live here. What `red` refers to is an open gap in the log.
- `move-manifest-20261204.csv`: `old_path,new_path` record of the 4 December reorganisation into subfolders. Use it to resolve old paths in the log or in `Claude outputs/` (several log image links still point at pre-move paths).

## 5. CSV schemas

| File type | Columns |
|---|---|
| `raw-readings-*` | `timestamp, kind (blank/sample), label, repeat_index, kept (0/1), gain, integration_x, band, wavelength_nm, dark, lit, net, flag (ok/weak/saturated)`. The 19 Nov files lack `integration_x`. |
| `absorbance-results-*` | `timestamp, label, gain, integration_x, band, wavelength_nm, blank_mean_net, blank_sd, sample_mean_net, sample_sd, absorbance, absorbance_sd, excluded_reason`. 19 Nov files lack `integration_x`; `capture-serial.ps1` adds `sample_reading`. |
| `concentration-results-*` | `timestamp, sample_index, juice, concentration, concentration_unit, gain, integration_x, band, wavelength_nm, blank_mean_net, blank_sd, sample_mean_net, sample_sd, absorbance, absorbance_sd, excluded_reason`. Apple `164119` lacks `juice`; the pineapple combined file adds `source_file`. One row per sample per band (12 rows per spectrum). |
| `rig-test-<test>-*.csv` | raw-readings columns plus `step` (for example `torch-seams`, `sample-set-03`, `elapsed-0330s`). |
| `rig-test-*-summary.csv` | `section, band, measure, value` (long format; includes a `verdict` section). |
| `settling-absorbance-*` | `run, timestamp, t, band, wavelength_nm, net, A_raw, A_corr` |
| `settling-summary-*` | `band, wavelength_nm, core, plateau_mean, plateau_sd, end_mean, drop, remix_mean, blank_change_pct` |
| `settling-fit-*` | `breakpoint_s, plateau_A, slope_A_per_min, sse_piecewise, sse_single_line, first_reading_A, end_A` |

## 6. Sketches (in `../sketches/`, for context)

| Sketch | Used with | Notes |
|---|---|---|
| `manual_read` | all Python loggers and `rig_tests.py` | Serial-command sketch described in section 3. |
| `button_read` | `button_logger.py`, `capture-serial.ps1` | Button and OLED; absorbance on the device; fixed 256x, 4x. Tap to read, hold 1.5 to 4 s to switch blank/sample, hold 4 s or more to reset. |
| `juice_classifier` | `model_params.h` from `export_device_model.py` | On-device linear SVM. Its header comment says "not compiled or run on the board yet", but the log (8 December) records that Owen compiled, flashed and ran it. The log is the newer account. |
| `oled_screen_test` | none | Display and button test only. |

## 7. Rules for work in `src/`

- Read-only unless Owen asks otherwise: everything under `spectrometer-data/`, `device_model/`, and the loggers and sketches. New analysis goes in a new script or notebook; new outputs get new, time-stamped file names and never replace existing files.
- Take every number from the CSVs by script. Do not copy numbers from `Claude outputs/data-collection-status-overview.md`, which has errors and predates the folder reorganisation.
- When choosing data for an analysis, state which files you used and why, and check them against the status columns in section 4. Ask Owen about any file marked "not used", "not described in the log" or "unconfirmed".
- Do not run `export_device_model.py`, `rig_test_plots.py` or `settling_analysis.py` just to look: they write files. `rig_test_report.py` is safe (prints only).
- Keep the 12-band order, the column names and the `-log10(sample / blank)` definition consistent with `spectrometer_logger.py`, so new outputs can be combined with old ones.
- If you add, move or retire a script or data file, update this file in the same task and tell Owen.
