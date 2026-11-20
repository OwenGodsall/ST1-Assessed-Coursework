# Brief for Claude Code: spectrometer logger (python)

## Goal

Write one python 3 script, `spectrometer_logger.py`, that controls an Arduino Nano 33 BLE Rev2 over USB serial and turns its readings into absorbance spectra for juice samples. The Arduino already runs a working sketch (`manual_read.ino`) with an LED and a Pimoroni AS7343 sensor. The script must work with that sketch after one small change, described below.

Context: this is a benchtop absorbance rig. The sample sits in a 1 cm cuvette between a 4 mA LED and the sensor. Absorbance per band is A = -log10(net_sample / net_blank), where the blank is water in the same cuvette.

## Constraints

- Windows, python 3, dependencies limited to `pyserial` and the standard library. No pandas, numpy or matplotlib.
- Never delete or overwrite existing files. Every output file name carries a timestamp and is opened with exclusive creation (`"x"` mode) so a clash raises an error rather than overwriting.
- Do not modify the sketch beyond the single change in the next section.
- British spelling in comments and user-facing text. No contractions in user-facing text.
- File names lowercase with dashes. Python module names may use underscores because python requires it.

## The one sketch change

Add `Serial.println("end");` as the final line of `measure()` in `manual_read.ino`, after the band rows have been printed. Apply it only to the successful path. Error paths already print a line starting with `error:` and return.

## Serial protocol (as the sketch behaves)

Port settings: 115200 baud, 8N1, newline-terminated lines.

Commands, single characters with no terminator needed:

| Send | Effect | Reply |
|---|---|---|
| `1` | LED on | `led on` |
| `0` | LED off | `led off` |
| `i` | I2C scan | `device at 0x39` per device, or `no i2c devices found` |
| `g` | Cycle gain 64x, 128x, 256x, back to 64x | `gain 128x` etc. |
| `r` | One measurement: LED off, settle, read; LED on, settle, read; LED off | block below |

Reply to `r` on success:

```
gain,256x
band,dark,lit,net,flag
F1_405,<dark>,<lit>,<net>,<flag>
F2_425,...
F3_475,...
F4_515,...
F5_550,...
F6_640,...
F7_690,...
F8_745,...
end
```

- `flag` is `ok`, `weak` (net below 50 counts) or `saturated` (lit at or above 65000).
- `net` is lit minus dark and may be negative.
- On failure the sketch prints a line beginning `error:` and no `end`.
- At boot the sketch prints either `ready: ...` or `as7343 not found: ...` and then halts.
- Integration time is fixed in the sketch (ATIME 100, ASTEP 999). Gain starts at 256x after every reset. Python must therefore track gain from the `gain,` line in each reply and never assume it.
- A measurement takes roughly one to two seconds. Use a 10 second timeout per `r`.

## Behaviour required

### 1. Connection

- Auto-detect the port with `serial.tools.list_ports`: prefer USB vendor ID 0x2341 (Arduino), then a description containing "Arduino". If several match, list them and ask which to use. Accept `--port COMx` to override.
- After opening, wait up to 5 seconds for a line starting `ready`. If `as7343 not found` arrives, print it and exit with a clear message. Flush the input buffer before every command.
- Handle `SerialException` (port busy, device unplugged) with a plain message. A busy port almost always means the Arduino Serial Monitor is still open, so say so.

### 2. One measurement function

`measure_once()` sends `r`, reads lines until `end`, and returns a dict: timestamp, gain, and for each of the 8 bands the dark, lit, net and flag values. Raise a specific exception on timeout, on an `error:` line, or on a malformed row (wrong field count, non-integer value, band name not in the expected set). Never hang.

### 3. Repeated measurement

`measure_repeats(n)` takes `n + 1` measurements and discards the first as warm-up (default `n = 5`, so 6 taken, 5 kept). Every measurement, including the discarded one, goes to the raw log with a `kept` column of `0` or `1`. If gain differs between repeats, abort the set with an error.

Per band, from the kept repeats, compute mean net, sample standard deviation of net (n - 1, report `nan` if fewer than 2 repeats), and the count of repeats whose flag was not `ok`.

### 4. Blank and samples

- `blank`: runs `measure_repeats`, stores the result in memory as the reference, and logs it.
- `sample <label>`: runs `measure_repeats`, requires a blank, and computes absorbance per band.
- Refuse to compute absorbance, with a clear message, if the sample gain differs from the blank gain. Tell the user to re-run the blank at the new gain.
- A band is excluded (absorbance `nan`) if in either the blank or the sample any kept repeat was flagged `weak` or `saturated`, or if either mean net is zero or negative.
- Otherwise A = -log10(mean_net_sample / mean_net_blank). Propagate uncertainty as sd_A = (1 / ln 10) * sqrt((sd_s / m_s)^2 + (sd_b / m_b)^2), where m and sd are the mean net and standard deviation for sample (s) and blank (b).
- After each blank or sample, print a compact table to the terminal: band, centre wavelength, mean net, sd, relative sd as a percentage, and for samples the absorbance and its sd. List excluded bands with the reason. If any band has a relative sd above 5 percent on a blank, print a warning that the rig is unstable (LED drift or light leak).

### 5. Command loop

Prompt `> `. Commands:

- `blank`
- `sample <label>` (label may contain spaces; sanitise to lowercase letters, digits and dashes for any file name, keep the original in the CSV)
- `gain` with no argument cycles once; `gain 64`, `gain 128` or `gain 256` sends `g` until the reply matches, with a maximum of 3 sends. After any gain change, print a notice that the blank is invalid and clear the stored blank.
- `led on`, `led off`, `scan`, `status` (port, gain, whether a blank is held, number of samples this session)
- `repeats <n>` to change the repeat count
- `help`, `quit` (turn the LED off before exiting; also do so on Ctrl+C and on any unhandled exception)

Between `blank` and `sample`, the user swaps cuvettes by hand, so print `Place <water|label> in the cuvette and press Enter` and wait before measuring.

### 6. Logging

Create the output folder on first use (default `./spectrometer-data`, overridable with `--outdir`). Two files per session, created with `"x"` mode and flushed after every row:

- `raw-readings-YYYYMMDD-HHMMSS.csv`: timestamp, kind (`blank` or `sample`), label, repeat index, kept, gain, band, wavelength_nm, dark, lit, net, flag. One row per band per measurement.
- `absorbance-results-YYYYMMDD-HHMMSS.csv`: timestamp, label, gain, band, wavelength_nm, blank_mean_net, blank_sd, sample_mean_net, sample_sd, absorbance, absorbance_sd, excluded_reason. One row per band per sample.

Band centre wavelengths: F1 405, F2 425, F3 475, F4 515, F5 550, F6 640, F7 690, F8 745 nm. Use the band names in the serial output as keys.

## Simulation mode

Add `--simulate` so the script can be tested with no hardware. Replace the serial object with a fake that emulates the protocol above, including the `ready` line, gain cycling, the `end` terminator, noise on the counts, and occasionally a weak or saturated flag. Provide a fake sample that attenuates the bands by a known factor so the absorbance output can be checked by hand.

## Acceptance checks

1. `python spectrometer_logger.py --simulate` runs, accepts `blank`, then `sample juice-a`, and prints absorbance matching the known attenuation to within the simulated noise.
2. Running `sample` before `blank` gives a clear refusal.
3. Changing gain after a blank clears the blank and a following `sample` is refused.
4. A simulated `error:` reply, a missing `end` and a garbled row each produce a clear message and leave the loop running.
5. Two CSV files appear in the output folder, with the columns above, and no existing file is touched on a second run.
6. Ctrl+C turns the LED off and exits cleanly.
7. With hardware: `i`-style `scan` shows 0x39, and a water blank followed by a second water sample gives absorbance near zero (within about 0.05) on every band that is not excluded.

## Out of scope for this version

Plotting, baseline correction beyond the water blank, BLE, and any change to the sketch beyond the one line. A plotting step will come once the numbers look sensible.
