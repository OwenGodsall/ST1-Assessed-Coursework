# ST1 juice spectrometer: instructions for Claude

Project: a spectrophotometer that identifies juice samples (AS7343 sensor, Arduino Nano 33 BLE, 3D-printed optical box, Python logging and analysis), with a report documenting the process and results. Extension: identify the age of the juices. Owner: Owen.

**Working copy.** Since 14 December 2026 the working copy of the project is `C:\Users\ogods\ST1-Principles-of-Sensing-Coursework`. All new or updated code, data, figures, log entries and report files go here. The OneDrive copy (`...\CDT\ST1 - Principles of Sensing\Assessed Coursework`) is no longer updated: read from it only to recover something missing here, and do not write to it.

This file holds the project-wide rules. **For the code and data, read `software/CLAUDE.md` before working in `software/`, `data/` or `firmware/`.** It maps every script, notebook and data file, says which data files are current, superseded or unexplained, and lists the CSV schemas.

## Folder layout

| Path | Contents |
|---|---|
| `README.md` | Replication documentation (draft, started 12 December). Sections with `[TODO]` or `[CHECK]` are unfinished. Section 2 shows the public layout. |
| `requirements.txt` | Python packages, UTF-8 (re-saved from the UTF-16 `pip freeze` on 15 December 2026; SciencePlots added, unpinned). |
| `software/` | Python loggers, analysis scripts, model export, report-figure scripts, notebooks and tests (was `src/` until 15 December 2026). Mapped in detail in `software/CLAUDE.md`. |
| `data/` | All public measured data (was `src/spectrometer-data/`), plus `reference-data/` and `reference-data.zip`. Mapped in `software/CLAUDE.md`, section 4. |
| `firmware/juice_device_logging/` | The released sketch: button, OLED, SNV decision tree (`tree_params.h`, from `software/export_device_tree.py`), flash log, serial commands. The only public sketch. |
| `hardware/cad/` | OpenSCAD source of the final device: `juice-spectrometer-optical-box-v13.scad` and `-v15.scad`. |
| `hardware/stl/body-v13/`, `hardware/stl/panel-v15/` | STL files and print notes. **The final device (11 December onwards) is a hybrid: the v15 panel and under-plate on the v13 body.** The v13 panel and button plate are in `owen-private/superseded/`. |
| `hardware/wiring/` | Wiring diagram for the final device: `juice-spectrometer-wiring-diagram.svg` (editable source) and `.png`. |
| `docs/images/` | Copies of the 11, 15 and 16 December assembly photos and the Bambu Studio screenshots from the log, for the README. |
| `docs/figures/` | Explanatory figures written by `software/plot_illustrative_band_limitations.py` and `_simple.py`. Not measured data. |
| `ST1-Principles-of-Sensing-Report/` | The LaTeX report (its own git repository; ignored by this one). Chapters in `sections/`. Report figures in `figures/`: `as-found/` holds unedited copies of existing figures gathered on 14 December, listed with their sources in `figure-list.md`; final figures will be made separately. |
| `owen-private/` | **Gitignored.** Owen's working files: `log/` (the project log and photos), `Claude outputs/` (notes for earlier agents; read-only; `data-collection-status-overview.md` contains errors, never take numbers from it), `cache/` (pre-edit copies), `admin/` (coursework brief, purchase order), `superseded/` (old STL versions v2, v3, v10 to v12, v14, other `.scad` files, the other sketches, retired scripts, data not used by the results), `reorganisation-manifest-20261215.csv` (every move of 15 December, `operation,old_path,new_path`), `_to_delete/` (empty folders left by the move). |
| `.venv/` | Python environment for the project. |

## Python environment

- Use `.venv` (Python 3.13). From the project root: `.venv\Scripts\python.exe`.
- Do not install, upgrade or remove packages in `.venv` yourself, and do not edit files inside it. If a package is missing, tell Owen which one and why, and he will install it.
- Required packages and what needs them are listed in `software/CLAUDE.md`, section 1.

## The project log

- The log is `owen-private/log/juice-spectrometer-project-log.md` (moved from `log/` on 15 December 2026). There is one file, with no version suffix. Edit it in place. Do not create copies or archive folders. Since 15 December 2026 `owen-private/` is gitignored, so git no longer tracks the log.
- Photos, screenshots and video stills go in `owen-private/log/photos/`. Use lowercase names with dashes and a date prefix when the date is known, for example `2026-11-12-breadboard-as7343-arduino.jpg`. Link them with relative paths (`photos/...` for photos, `../../data/...` for public data and plots, `../superseded/data/...` for superseded data). Videos cannot be embedded: link a still frame to the clip.
- Entries are dated, in date order, newest last. Keep each entry matter of fact: what Owen did, what was measured, what the files show. Do not rewrite earlier entries except to correct an error that Owen has confirmed.
- Do not add risks, design critique, evaluation or speculative next steps unless Owen asks. The "Next steps" section holds only what Owen states.
- Take facts only from the project files or from Owen. If a file does not show something (juice condition, whether a cuvette was refilled, which lamp was used), ask. If Owen cannot answer yet, leave a bracketed gap such as `[Gap: ...]`.
- For results, generate every table by script from the CSVs. Never type numbers by hand. Check every number in the prose against the CSVs before saving.
- Plot file names carry the time the plot was written, not the session time. Confirm which session a plot shows by its values.
- Log links to pre-reorganisation paths were corrected on 14 December 2026, and again after the 15 December reorganisation. If an old path appears elsewhere (for example in `Claude outputs/`), `owen-private/superseded/data/move-manifest-20261204.csv` maps 4 December paths, and `owen-private/reorganisation-manifest-20261215.csv` maps 15 December paths.
- Keep the photo index table in the log up to date.

## When to update the log

- When Owen says "log today" (or similar), follow the `juice-log-update` skill.
- Before finishing any task that changed files in this folder, offer to add a log entry. Do not add one unasked.
- Do not run `git add`, `git commit` or `git push` unless Owen asks. Leave changes in the working tree for him to review.

## Keeping these instructions current

- If a task adds, moves, renames or retires a script, notebook or data file, update `software/CLAUDE.md` in the same task.
- Change this file only for project-wide rules or top-level layout, and tell Owen when you do.

## Writing and naming

- British spelling. No contractions in prose. Always write "auryx" in lowercase.
- Be direct and dense. No filler, no restating the question, no closing summary that repeats what was said.
- File names: all lowercase, dashes instead of spaces, no special characters, descriptive. Python module names may use underscores.
- Detailed over brief, structured with short headings, but no padding.

## Guardrails

- Never delete files. Never overwrite in a way that loses contents. Ask before any irreversible action.
- Nothing external-facing: no emails, posts or contact with third parties. Drafts only.
- `data/` and `hardware/stl/` (and everything in `owen-private/superseded/`) are read-only unless Owen asks for a change. Do not edit the loggers, sketches or data files as part of logging.
- Scripts that write files (for example `software/export_device_tree.py`, which writes the on-device model `firmware/juice_device_logging/tree_params.h`) are run only when Owen asks.
- Ask clarifying questions before non-trivial work. Show a plan before any task with more than one or two steps. State assumptions before acting on them.
