# ST1 juice spectrometer: instructions for Claude

Project: a spectrophotometer that identifies juice samples (AS7343 sensor, Arduino Nano 33 BLE, 3D-printed optical box, Python logging and analysis), with a report documenting the process and results. Extension: identify the age of the juices. Owner: Owen.

**Working copy.** Since 14 December 2026 the working copy of the project is `C:\Users\ogods\ST1-Principles-of-Sensing-Coursework`. All new or updated code, data, figures, log entries and report files go here. The OneDrive copy (`...\CDT\ST1 - Principles of Sensing\Assessed Coursework`) is no longer updated: read from it only to recover something missing here, and do not write to it.

This file holds the project-wide rules. **For the code and data, read `src/CLAUDE.md` before working in `src/` or `sketches/`.** It maps every script, notebook and data file, says which data files are current, superseded or unexplained, and lists the CSV schemas.

## Folder layout

| Path | Contents |
|---|---|
| `src/` | Python loggers, analysis scripts, notebooks, tests, and all measured data in `src/spectrometer-data/`. Mapped in detail in `src/CLAUDE.md`. |
| `sketches/` | Arduino sketches for the rig (serial-command reader, button and OLED reader, on-device classifier, screen test). Summarised in `src/CLAUDE.md`. |
| `log/` | The project log and its photos. See "The project log" below. |
| `optical-box-print-parts-v2/`, `optical-box-print-parts-v3/` | STL files and print notes for the first optical box. v3 is the version that was printed and used up to 10 December. `juice-spectrometer-rig.stl` at the root is the rig model. |
| `optical-box-print-parts-v10/` to `optical-box-print-parts-v15/`, `SCAD_designs/` | STL files and print notes for the self-contained device with the OLED and button panel, and the OpenSCAD sources. **The final device (11 December onwards) is a hybrid of v13 and v15: the v15 panel and under-plate are fitted to the v13 body.** v10 to v12 and v14 are superseded. |
| `Claude outputs/` | Background notes written for earlier agents: `data-collection-status-overview.md` (20 November) and `rig-tests-claude-code-brief.md` (3 December). Read-only. Both predate the 4 December reorganisation of `src/spectrometer-data/`, so their file paths are out of date. The status overview contains errors: never take numbers from it. |
| `spectrometer-data/` (root) | Empty since the 4 December reorganisation. All data is in `src/spectrometer-data/`. |
| `README.md` | Replication documentation (draft, started 12 December). Sections with `[TODO]` or `[CHECK]` are unfinished. |
| `hardware/wiring/` | Wiring diagram for the final device: `juice-spectrometer-wiring-diagram.svg` (editable source) and `.png`. |
| `ST1-Principles-of-Sensing-Report/` | The LaTeX report (its own git repository; ignored by this one). Chapters in `sections/`. Report figures in `figures/`: `as-found/` holds unedited copies of existing figures gathered on 14 December, listed with their sources in `figure-list.md`; final figures will be made separately. |
| `figures/` | Explanatory figures for the report written by scripts in `src/` (first: `illustrative-source-filter-absorbance.png` and `.pdf`, from `src/plot_illustrative_band_limitations.py`; a simpler three-channel version, `illustrative-source-filter-absorbance-simple`, from `src/plot_illustrative_band_limitations_simple.py`). Not measured data. |
| `Sensor_MRes_ST1_Coursework.pdf` | The coursework brief. |
| `PO REQUEST FORM ojg30 7-12-26.xlsx` | Purchase order request. Not part of the analysis. |
| `.venv/` | Python environment for the project. |

## Python environment

- Use `.venv` (Python 3.13). From the project root: `.venv\Scripts\python.exe`.
- Do not install, upgrade or remove packages in `.venv` yourself, and do not edit files inside it. If a package is missing, tell Owen which one and why, and he will install it.
- Required packages and what needs them are listed in `src/CLAUDE.md`, section 1.

## The project log

- The log is `log/juice-spectrometer-project-log.md`. There is one file, with no version suffix. Git tracks its history, so edit it in place. Do not create copies or archive folders.
- Photos, screenshots and video stills go in `log/photos/`. Use lowercase names with dashes and a date prefix when the date is known, for example `2026-11-12-breadboard-as7343-arduino.jpg`. Link them with relative paths (`photos/...` for photos, `../src/spectrometer-data/...` for plots). Videos cannot be embedded: link a still frame to the clip.
- Entries are dated, in date order, newest last. Keep each entry matter of fact: what Owen did, what was measured, what the files show. Do not rewrite earlier entries except to correct an error that Owen has confirmed.
- Do not add risks, design critique, evaluation or speculative next steps unless Owen asks. The "Next steps" section holds only what Owen states.
- Take facts only from the project files or from Owen. If a file does not show something (juice condition, whether a cuvette was refilled, which lamp was used), ask. If Owen cannot answer yet, leave a bracketed gap such as `[Gap: ...]`.
- For results, generate every table by script from the CSVs. Never type numbers by hand. Check every number in the prose against the CSVs before saving.
- Plot file names carry the time the plot was written, not the session time. Confirm which session a plot shows by its values.
- Log links to pre-reorganisation paths were corrected on 14 December 2026. If an old path appears elsewhere (for example in `Claude outputs/`), `src/spectrometer-data/move-manifest-20261204.csv` maps old paths to new ones.
- Keep the photo index table in the log up to date.

## When to update the log

- When Owen says "log today" (or similar), follow the `juice-log-update` skill.
- Before finishing any task that changed files in this folder, offer to add a log entry. Do not add one unasked.
- Do not run `git add`, `git commit` or `git push` unless Owen asks. Leave changes in the working tree for him to review.

## Keeping these instructions current

- If a task adds, moves, renames or retires a script, notebook or data file, update `src/CLAUDE.md` in the same task.
- Change this file only for project-wide rules or top-level layout, and tell Owen when you do.

## Writing and naming

- British spelling. No contractions in prose. Always write "auryx" in lowercase.
- Be direct and dense. No filler, no restating the question, no closing summary that repeats what was said.
- File names: all lowercase, dashes instead of spaces, no special characters, descriptive. Python module names may use underscores.
- Detailed over brief, structured with short headings, but no padding.

## Guardrails

- Never delete files. Never overwrite in a way that loses contents. Ask before any irreversible action.
- Nothing external-facing: no emails, posts or contact with third parties. Drafts only.
- `src/spectrometer-data/` and the STL folders are read-only unless Owen asks for a change. Do not edit the loggers, sketches or data files as part of logging.
- Scripts that write files (for example `src/export_device_model.py`, which overwrites the on-device model) are run only when Owen asks.
- Ask clarifying questions before non-trivial work. Show a plan before any task with more than one or two steps. State assumptions before acting on them.
