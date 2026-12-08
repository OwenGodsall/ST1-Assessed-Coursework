# Brief for a Claude Code agent: rig test scripts

Date: 3 December 2026. Owner: Owen. Written for an agent working in the `Assessed Coursework` folder.

## Purpose

Owen measures pre-prepared orange and apple dilutions in the lab on 4 December. Before then, he needs four rig tests run on the AS7343 spectrometer, each producing a clear pass or fail and a CSV. Build scripts that guide him through each test at the bench and summarise the results. Today's goal is working scripts, tested against a mock. Owen runs them on the rig himself.

## Read first

1. `CLAUDE.md` (folder rules: these override anything here).
2. `log/juice-spectrometer-project-log.md`, especially 20 November (sketch and logger changes) and 2 December (water repeatability and integration test).
3. `src/spectrometer_logger.py` (serial protocol, `Arduino` class, CSV columns, flag rules).
4. `sketches/manual_read/manual_read.ino` (commands `x`, `t`, `g`, `1`, `0`, reply format).
5. `spectrometer-data/raw-readings-20261202-115338.csv` (real 12-band data, useful for building the mock).

## Hard constraints

- Do not edit `spectrometer_logger.py`, `plot_spectra.py`, any sketch, any data file or the STL folders. Import from the logger instead. If an import is impossible without a change, stop and ask Owen.
- Never delete or overwrite files. Output files must be opened with mode `"x"`, as the logger does.
- Do not touch `.venv/`. Use only packages already installed there (pyserial and matplotlib are known to be present). Check before using numpy or pandas, and ask before installing anything.
- Do not run git commands.
- British spelling, no contractions in prose and comments. File names in lowercase with dashes. Python modules may use underscores.
- Write all output to `src/spectrometer-data/`. Pass it as an explicit default, not relative to the current directory. On 2 December the logger wrote to the wrong folder for this reason.

## Fixed settings

- Gain 256x, integration 4x, all 12 bands (`x` command), unless Owen overrides on the command line.
- At startup, set gain and integration explicitly by cycling, then confirm from the reply line. Do not assume the sketch's power-on state.
- Weak below 50 net counts, saturated at 65000 or above, as in the sketch. A flagged band is reported, never silently dropped.
- Report all bands, but compute pass or fail on the "core" bands: every band whose water mean at 4x is above 1000 counts (on 2 December data this excludes F1 405, F8 745 and NIR 855). Report the dim bands separately.

## Scripts to create

### `src/rig_tests.py`

One entry point with a subcommand per test, for example `python src/rig_tests.py leak`. Shared options: `--port`, `--outdir` (default `src/spectrometer-data` resolved from the script's own location), `--gain`, `--integration`.

Every test writes one raw CSV named `rig-test-<test>-YYYYMMDD-HHMMSS.csv`, with the logger's `RAW_COLUMNS` plus a `step` column naming the condition (for example `lights-normal`, `torch-seams`). It prints a summary table at the end and writes a short `rig-test-<test>-YYYYMMDD-HHMMSS-summary.csv` with the computed figures and the pass or fail verdict.

All thresholds are named constants at the top of the file, so Owen can change them.

#### Test 1: `leak` (light leak)

Steps, each prompted with Enter and each 6 measurements with the first discarded, water in the cuvette:
1. `lights-normal`: room lights as they will be in the lab.
2. `torch-seams`: Owen shines a phone torch over every seam, lid and cable slot while it measures.
3. `lights-off`: room as dark as possible, LED still on.
4. `lights-normal-repeat`: as step 1, to separate drift from leakage.

Report per band: mean net and dark counts for each step, percentage change from step 1, and the mean dark count. Pass if the torch step changes net counts on every core band by less than 0.2 percent and the dark counts rise by no more than 5 above step 1. Fail lists the bands and the size of the change.

#### Test 2: `warmup` (LED stability)

Water in the cuvette. Owen leaves the LED off for at least 5 minutes beforehand (prompt him). One measurement every 30 s for 20 minutes by default (`--minutes`, `--interval`), with the LED left on between readings. The sketch switches the LED per measurement, so state in the output whether the LED was held on with the `1` command or switched per reading. Read the sketch to find out, and ask Owen if it is unclear.

Report: each core band's net counts as a percentage of the final 5 minutes' mean, against elapsed time. Settled time is the first time after which every core band stays within 0.1 percent of the final mean. Also write a PNG plot, `rig-test-warmup-YYYYMMDD-HHMMSS.png`. Pass if it settles within the run; otherwise report the drift rate per minute.

#### Test 3: `reseat` (cuvette handling error)

Owen fills the cuvette with a coloured liquid (squash at about 1:40), labelled with `--label`.
1. Take a water blank (6 measurements, first discarded).
2. Swap to the sample. Take N sample sets (default 5, 3 measurements each, first discarded). Before each set, prompt Owen to lift the cuvette fully out and reinsert it in the same orientation.
3. Swap back to water and take one closing blank.

Compute absorbance per set against the opening blank, using the same formula as the logger. Report per band: mean A, standard deviation of A across reinsertions, and, for comparison, the within-set electronic SD the logger would report. Also report the change between the opening and closing blank. Pass if the across-reinsertion SD of A is below 0.005 on every core band with A between 0.1 and 1.5. This SD is the figure Owen will quote as handling uncertainty, so print it prominently.

Option `--refill`: also prompt for emptying and refilling between sets, which gives the fill-to-fill error. Record which mode was used in the CSV.

#### Test 4: `range` (integration and saturation check)

Water, then optionally the darkest sample Owen expects (`--sample-label`). For each integration of 1x, 2x, 4x and 8x, take 6 measurements (first discarded). Report mean net per band, flags, and the measurable absorbance ceiling log10(water mean / 50) at each setting. Recommend the highest integration at which no band is saturated on water. On 2 December data this should be 4x, because FY 555 saturates at 8x. Return the instrument to 4x at the end.

### `src/rig_test_report.py`

Takes one or more `rig-test-*.csv` files and regenerates the summaries from the raw data alone, so results can be checked later and the tables in the log come from a script, as CLAUDE.md requires. It must reproduce exactly what `rig_tests.py` printed.

## Session order Owen will follow

`range` first (confirms the 4x choice), then `warmup`, then `leak`, then `reseat`. Print this order in `--help`.

## Robustness

- Catch the logger's `MeasurementError`. Retry a failed measurement once, then ask Owen whether to retry, skip the step or stop. Rows already written stay on disk.
- On Ctrl+C, turn the LED off, close the files, and print where the partial data is.
- Do not hold a blank across tests. Each test takes its own.
- Record the sketch reply line (gain and integration) on every row.

## Testing before handover

- Build a mock Arduino (fake the serial object) that replays realistic 12-band values taken from `raw-readings-20261202-115338.csv`. Add hooks for: a 1 percent leak on the torch step, a 0.5 percent exponential warm-up drift, reinsertion noise in A of about 0.003, and FY saturation at 8x.
- Show that each test passes on clean mock data and fails on the faulted data for the right reason.
- Show that `rig_test_report.py` reproduces every summary from the raw CSV.
- Put the mock and tests in `src/tests/`. Write mock output to a temporary folder, never to `src/spectrometer-data/`.
- Do not claim anything works on the rig. It has only been run against the mock.

## Handover

Report to Owen:
- Files created, and the exact command for each test.
- Approximate time for each test at 4x, measured from the mock's timing model, stated as an estimate.
- Every assumption made, in particular how the LED is held during `warmup`.
- Anything in the existing scripts that blocked or complicated the work, with no edits made.
- An offer to add a log entry. Do not add one unasked.

## Questions to ask Owen before starting if not answered here

1. Should the pass thresholds above (0.2 percent leak, 0.1 percent settling, 0.005 A handling SD) stand, or does he want different values?
2. Is 20 minutes acceptable for the warm-up test today?
3. Which coloured liquid will he use for `reseat`?
