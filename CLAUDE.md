# ST1 juice spectrometer: instructions for Claude

Project: a spectrophotometer that identifies juice samples (AS7343 sensor, Arduino Nano 33 BLE, 3D-printed optical box, Python logger), with a report documenting the process and results. Extension: identify the age of the juices. Owner: Owen.

## Folder layout

- `log/` : the project log and its photos. See "The project log" below.
- `src/` : Python scripts (`spectrometer_logger.py`, `plot_spectra.py`) and `src/spectrometer-data/` (raw readings, absorbance results and plots from each session).
- `sketches/` : Arduino sketches.
- `optical-box-print-parts-v2/`, `optical-box-print-parts-v3/` : STL files for the optical box. v3 is the version that was printed.
- `Claude outputs/` : background notes for agents (`juice-spectrometer-agent-handoff-plan.md`, `spectrometer-logger-claude-code-brief.md`, `data-collection-status-overview.md`). Read-only background. Parts of the status overview are wrong, so check its numbers against the CSVs. The old `juice-spectrometer-project-log-v3.md` in this folder is superseded by `log/`.
- `.venv/` : python environment. Never edit.

## The project log

- The log is `log/juice-spectrometer-project-log.md`. There is one file, with no version suffix. Git tracks its history, so edit it in place. Do not create copies or archive folders.
- Photos, screenshots and video stills go in `log/photos/`. Use lowercase names with dashes and a date prefix when the date is known, for example `2026-11-12-breadboard-as7343-arduino.jpg`. Link them with relative paths (`photos/...` for photos, `../src/spectrometer-data/...` for plots). Videos cannot be embedded: link a still frame to the clip.
- Entries are dated, in date order, newest last. Keep each entry matter of fact: what Owen did, what was measured, what the files show. Do not rewrite earlier entries except to correct an error that Owen has confirmed.
- Do not add risks, design critique, evaluation or speculative next steps unless Owen asks. The "Next steps" section holds only what Owen states.
- Take facts only from the project files or from Owen. If a file does not show something (juice condition, whether a cuvette was refilled, which lamp was used), ask. If Owen cannot answer yet, leave a bracketed gap such as `[Gap: ...]`.
- For results, generate every table by script from the CSVs. Never type numbers by hand. Check every number in the prose against the CSVs before saving. Do not trust `data-collection-status-overview.md`, which contained errors.
- Plot file names carry the time the plot was written, not the session time. Confirm which session a plot shows by its values.
- Keep the photo index table in the log up to date.

## When to update the log

- When Owen says "log today" (or similar), follow the `juice-log-update` skill.
- Before finishing any task that changed files in this folder, offer to add a log entry. Do not add one unasked.
- Do not run `git add`, `git commit` or `git push` unless Owen asks. Leave changes in the working tree for him to review.

## Writing and naming

- British spelling. No contractions in prose. Always write "auryx" in lowercase.
- Be direct and dense. No filler, no restating the question, no closing summary that repeats what was said.
- File names: all lowercase, dashes instead of spaces, no special characters, descriptive. Python module names may use underscores.
- Detailed over brief, structured with short headings, but no padding.

## Guardrails

- Never delete files. Never overwrite in a way that loses contents. Ask before any irreversible action.
- Nothing external-facing: no emails, posts or contact with third parties. Drafts only.
- `src/spectrometer-data/` and the STL folders are read-only unless Owen asks for a change. Do not edit the logger, sketches or data files as part of logging.
- Ask clarifying questions before non-trivial work. Show a plan before any task with more than one or two steps. State assumptions before acting on them.
