# Juice spectrometer: project log

Goal: measure juice samples optically using an AS7343 spectral sensor, a controllable lamp and a 3D-printed housing, with readings taken from a laptop.

Items in square brackets are gaps to fill.

---

## 12 November 2026

### Sensor bring-up
- Soldered header pins to the Arduino and to the AS7343 breakout.
- Wired the AS7343 to the Arduino on a breadboard.
- Downloaded the Adafruit library.
- Ran the example sketch successfully and obtained basic spectral readings.

![Soldering header pins to the Arduino](photos/2026-11-12-soldering-arduino-pins.jpg)

![Breadboard with AS7343 and Arduino](photos/2026-11-12-breadboard-as7343-arduino.jpg)

### Lamp control circuit
- Built a switching circuit for an LED using the Arduino, resistors, an LED and a MOSFET.
- Purpose: allow a higher-powered lamp to be driven later, with the Arduino pin only switching the gate.
- Tested with a basic LED only, not the final lamp.
- Result: LED flashes under Arduino control.

Video of the MOSFET LED circuit (click the still to play):

[![MOSFET LED circuit on the breadboard](photos/2026-11-12-mosfet-led-circuit-still.jpg)](photos/2026-11-12-mosfet-led-circuit.mov)

---

## 12 to 18 November 2026

### Housing design in OpenSCAD
- First iteration of the housing drafted in OpenSCAD (design notes dated 12 November).
- Design iterated up to the print. The third version (v3) was the one printed.
- Design summary (v3 as printed): an optical box with the light path lamp, then cuvette, then sensor, in a line. The LED and the AS7343 each have a separate cap, and there is a lid over the cuvette well. There is no diffuser slot, and the sensor cannot be swapped for a diffraction grating.

OpenSCAD model of the optical box in assembly view with the section cut on. The screenshot is of the v2 source file, which is similar to the printed v3.

![OpenSCAD assembly view of the optical box](photos/openscad-optical-box-assembly-v2.png)

---

## 18 November 2026

- Printed the spectrophotometer housing (v3).
- Parts printed: five of the CAD files in the `optical-box-print-parts-v3` folder (`01-fit-coupon`, `02-box`, `03-led-cap`, `04-sensor-cap`, `05-lid`). The shim (`06-shim`) is not used.
- Tested the fits with trial prints before printing the housing.
- Printed with no supports. The slicer warned of floating regions on `02-box.stl`. Nothing failed.

#### Print settings
Sliced in Bambu Studio, with the default preset and no changes made.

| Setting | Value |
|---|---|
| Printer | Bambu Lab A1 |
| Build plate | Textured PEI plate |
| Nozzle | 0.4 mm, standard flow |
| Filament | PLA Basic |
| Process preset | 0.20mm Standard @BBL A1 |
| Layer height | 0.2 mm (initial layer 0.2 mm) |
| Seam position | Aligned |
| Supports | None |
| Plate | One plate, 5 objects, 289 layers |

![Bambu Studio prepare view of 02-box and the other parts](photos/bambu-studio-02-box-prepare.png)

![Bambu Studio slice preview showing the floating-regions warning](photos/bambu-studio-02-box-preview.png)

[Photo: printed parts]

---

## 19 November 2026

### Assembly
- Fitted the LED and the AS7343 into the housing.
- Arduino and resistors sit outside the housing for now.

### Software
- Wrote a Python script to control measurement from the laptop.

### First results

#### Samples
Four juices, each measured against a water blank: apple, blackcurrant, pineapple and orange. This was an initial trial to check that the rig worked as expected, so the condition of the juices was not recorded.

#### Method
- Light source: the 4 mA test LED, switched on and off by the Arduino. The higher-powered lamp was not used.
- Sample in a 1 cm cuvette in the housing, measured in transmission by the AS7343 on 8 bands: F1 to F8, centred at 405, 425, 475, 515, 550, 640, 690 and 745 nm.
- Sensor gain 256x on every measurement. Integration settings in the Arduino sketch: ATIME 100, ASTEP 999.
- Each measurement is one dark reading (LED off) and one lit reading (LED on), each taken after a 200 ms settle. Net counts are lit minus dark.
- Each water blank and each sample: 6 measurements, the first discarded, 5 kept. The script reports the mean and sample standard deviation of net counts per band.
- Absorbance per band: A = -log10(mean net counts of sample / mean net counts of blank).
- A band is excluded if any kept reading was flagged weak (net counts below 50).
- Dark counts were 0 or 1 on every reading.
- Two sessions, both on 19 November, each with one water blank followed by apple, blackcurrant, pineapple and orange in that order. Session 1 ran from 17:45:35 to 17:51:54 and session 2 from 19:30:20 to 19:33:27. The same cuvette fills were measured in both sessions and were not refilled in between.

#### Absorbance results
Each cell shows session 1 / session 2. "excl." marks a band excluded as weak.

| Band (nm) | Apple | Blackcurrant | Pineapple | Orange |
|---|---|---|---|---|
| 405 | 0.121 / 0.117 | excl. / excl. | excl. / excl. | excl. / excl. |
| 425 | 0.297 / 0.297 | 0.923 / 0.921 | 0.897 / 0.893 | excl. / excl. |
| 475 | 0.223 / 0.222 | 1.062 / 1.062 | 0.787 / 0.781 | excl. / excl. |
| 515 | 0.085 / 0.083 | 1.170 / 1.168 | 0.583 / 0.579 | excl. / excl. |
| 550 | 0.052 / 0.049 | 0.936 / 0.935 | 0.521 / 0.516 | excl. / excl. |
| 640 | -0.004 / -0.007 | 0.103 / 0.100 | 0.383 / 0.379 | 1.650 / 1.634 |
| 690 | -0.014 / -0.017 | 0.044 / 0.041 | 0.342 / 0.338 | excl. / excl. |
| 745 | -0.009 / -0.011 | 0.049 / 0.045 | 0.320 / 0.314 | excl. / excl. |

Water blank mean net counts per band:

| Band (nm) | Session 1 | Session 2 | Change |
|---|---|---|---|
| 405 | 104 | 102 | -2.3% |
| 425 | 1089 | 1071 | -1.6% |
| 475 | 3474 | 3408 | -1.9% |
| 515 | 5592 | 5526 | -1.2% |
| 550 | 2323 | 2295 | -1.2% |
| 640 | 3618 | 3573 | -1.2% |
| 690 | 1644 | 1620 | -1.5% |
| 745 | 184 | 181 | -1.6% |

#### Plots
Each plot has two panels. Left: absorbance against water by band centre wavelength, with excluded bands omitted. Right: mean net counts per band on a log scale, with the water blank as a dashed line and the weak threshold (50 counts) as a dotted line.

Session 1:

![Session 1 absorbance spectra and net counts](../src/spectrometer-data/juice-sessions/plots/spectra-plot-20261119-192355.png)

Session 2:

![Session 2 absorbance spectra and net counts](../src/spectrometer-data/juice-sessions/plots/spectra-plot-20261119-193716.png)

#### What the plots show
- Blackcurrant: absorbance 0.923 to 1.170 from 425 to 550 nm, with the maximum of 1.170 at 515 nm. It falls to 0.103 at 640 nm and 0.044 to 0.049 at 690 and 745 nm. 405 nm is excluded.
- Pineapple: absorbance falls steadily from 0.897 at 425 nm to 0.320 at 745 nm. 405 nm is excluded.
- Apple: absorbance is at most 0.297 (425 nm), is 0.121 at 405 nm and 0.052 at 550 nm, and is between -0.004 and -0.014 from 640 nm upwards.
- Orange: only the 640 nm band is valid, at 1.650. The other seven bands are excluded as weak. Its mean net counts at 640 nm are 81 in session 1 and 83 in session 2.
- Session 2 against session 1: all 23 valid bands are lower in session 2. The differences range from 0.0002 to 0.0062, except orange at 640 nm, which is 0.016 lower.
- Water blank counts in session 2 are 1.2 to 2.3 percent lower than in session 1 on every band.

#### Data files
All files are in `src/spectrometer-data`.

| File | Contents |
|---|---|
| `raw-readings-20261119-174523.csv` | Session 1: every reading (dark, lit, net, flag), including the discarded first measurement |
| `absorbance-results-20261119-174523.csv` | Session 1: per juice and band, blank and sample means and standard deviations, absorbance and exclusion reason |
| `raw-readings-20261119-192902.csv` | Session 2: as above |
| `absorbance-results-20261119-192902.csv` | Session 2: as above |
| `spectra-plot-20261119-192355.png` | Session 1 plot (embedded above) |
| `spectra-plot-20261119-193716.png` | Session 2 plot (embedded above) |
| `spectra-plot-20261119-174523.png` | Session 1 data, earlier plot with the legend covering the orange point. Superseded, not embedded |

[Photo: assembled rig]

---

## 20 November 2026

### Software
- Updated the Arduino sketch and the Python logger with a Claude Code agent. The changes are in the working tree and not committed. The setup was not touched today.

#### Sketch (`sketches/manual_read/manual_read.ino`)
- New `t` command cycles integration through four presets. ATIME stays at 100 and ASTEP changes. The sketch starts at 1x, which matches the 19 November settings.

| Setting | ASTEP | Integration per cycle (ms) | Logger timeout per measurement (s) |
|---|---|---|---|
| 1x | 999 | 281 | 10 |
| 2x | 1999 | 562 | 10 |
| 4x | 3999 | 1123 | 20 |
| 8x | 7999 | 2246 | 40 |

- Integration per cycle is (ATIME + 1) x (ASTEP + 1) x 2.78 us.
- New `x` command takes the same dark and lit measurement and reports 12 bands. `r` still reports 8 bands.

| Band | Centre (nm) | Reported by `r` | Reported by `x` |
|---|---|---|---|
| F1 | 405 | yes | yes |
| F2 | 425 | yes | yes |
| F3 | 475 | yes | yes |
| F4 | 515 | yes | yes |
| F5 | 550 | yes | yes |
| F6 | 640 | yes | yes |
| F7 | 690 | yes | yes |
| F8 | 745 | yes | yes |
| FZ | 450 | no | yes |
| FY | 555 | no | yes |
| FXL | 600 | no | yes |
| NIR | 855 | no | yes |

- The first reply line now carries the integration multiple, for example `gain,256x,int_1x`.
- Flag rules are unchanged: weak below 50 net counts, saturated at 65000 or above.
- The call to `readAllChannels` from the Adafruit AS7343 library is replaced by a read routine in the sketch. The library routine waits at most 1000 ms for data, which was checked in the library source on GitHub. The agent estimated one 18-channel read at about 843 ms at 1x, assuming three integration cycles. The library source does not state the cycle count. The new routine starts a measurement, polls for data ready with a wait that scales with the integration time, reads the channels and stops the measurement. It does not clear the status register before starting, which the library routine does.
- The sketch has not been compiled. [Gap: result of compiling and flashing the new sketch, planned for next week.]

#### Logger (`src/spectrometer_logger.py`)
- Measures with `x`, so all 12 bands are recorded.
- New `t` command at the prompt (`t`, `t 1`, `t 2`, `t 4`, `t 8` or `integration`). Changing the integration clears the stored blank, so a new blank has to be taken.
- Both CSVs have a new `integration_x` column after `gain`. Files written from now on have 12 bands and this column. The two sessions of 19 November have 8 bands and no such column.
- The logger raises an error if the integration multiple changes within a measurement set, and refuses to compare a sample with a blank taken at a different integration.
- The timeout per measurement scales with the integration, as in the presets table. It is 10 s at 1x and 2x and rises in proportion above that, and 40 s is used if the integration is not yet known.
- The agent tested the logger against a mock Arduino with the serial module faked: blank, sample, `t` cycling, both integration checks, both CSV outputs and a syntax compile all passed. The logger has not been run on the rig. [Gap: result of running the new logger on the rig.]
- `src/plot_spectra.py` was not changed. In the mock test it ran on a synthetic 12-band CSV with the new column.
- Existing data files were not changed.

### Hardware
- Owen confirmed that the MOSFET stage was removed on 19 November. It had been used only when testing the Arduino and was never part of the sensor setup.
- LED: white, 150 ohm resistor, 4 mA, 3.3 V supply. No further information about the LED is available. [Gap: how the LED is switched now that there is no MOSFET. The sketch still switches pin D7.]

### Decisions stated by Owen
- Read all 12 bands.
- Integration presets 1x, 2x, 4x and 8x.
- Change the logger timeout only as far as needed for the longer integration times.
- Pulp is not removed from the juices. It is factored in.
- There is no date yet for the lab spectrophotometer. Owen expects it to be flexible.

---

## 2 December 2026

### Setup
- Moved the rig to a different room with much more natural lighting.
- Changed the cuvette and filled it with fresh water.
- LED: driven directly from pin D7 in series with the 150 ohm resistor. There is no MOSFET.
- Compiled and flashed the sketch from 20 November (`sketches/manual_read/manual_read.ino`) with no edits, and ran the updated logger (`src/spectrometer_logger.py`). The `x` command returned 12 bands.
- Gain 256x. Water only: no juice samples were measured.

### Water repeatability at 1x
Water blank at 1x integration, 5 kept readings (the first discarded). Net counts are lit minus dark.

| Band | Centre (nm) | Mean net | SD | RSD (%) |
|---|---|---|---|---|
| F1 | 405 | 114 | 0.0 | 0.00 |
| F2 | 425 | 1219 | 0.4 | 0.04 |
| F3 | 475 | 3718 | 0.9 | 0.02 |
| F4 | 515 | 6267 | 1.6 | 0.03 |
| F5 | 550 | 2613 | 0.8 | 0.03 |
| F6 | 640 | 4049 | 1.6 | 0.04 |
| F7 | 690 | 1813 | 0.5 | 0.03 |
| F8 | 745 | 201 | 0.0 | 0.00 |
| FZ | 450 | 5454 | 0.9 | 0.02 |
| FY | 555 | 8694 | 1.5 | 0.02 |
| FXL | 600 | 6767 | 2.0 | 0.03 |
| NIR | 855 | 289 | 0.5 | 0.19 |

### Comparison with the 19 November water blanks
Mean net counts of the 1x water blank on F1 to F8, against the water blanks of the two sessions on 19 November. The room, cuvette and water differ from 19 November.

| Band | Centre (nm) | 2 Dec | 19 Nov session 1 | 19 Nov session 2 | Ratio to session 1 | Ratio to session 2 |
|---|---|---|---|---|---|---|
| F1 | 405 | 114 | 104 | 102 | 1.092 | 1.118 |
| F2 | 425 | 1219 | 1089 | 1071 | 1.120 | 1.138 |
| F3 | 475 | 3718 | 3474 | 3408 | 1.070 | 1.091 |
| F4 | 515 | 6267 | 5592 | 5526 | 1.121 | 1.134 |
| F5 | 550 | 2613 | 2323 | 2295 | 1.125 | 1.138 |
| F6 | 640 | 4049 | 3618 | 3573 | 1.119 | 1.133 |
| F7 | 690 | 1813 | 1644 | 1620 | 1.103 | 1.120 |
| F8 | 745 | 201 | 184 | 181 | 1.092 | 1.110 |

- All 8 bands are higher on 2 December. The ratios range from 1.070 to 1.138.
- [Gap: cause of the difference. The room, cuvette and water all changed, so a single run cannot separate them.]

### Integration test on water
One water blank at each of 1x, 2x, 4x and 8x, nothing moved between them, 5 kept readings each. The table gives mean net counts, and the ratio of 8x to 1x.

| Band | Centre (nm) | 1x | 2x | 4x | 8x | 8x / 1x |
|---|---|---|---|---|---|---|
| F1 | 405 | 114 | 229 | 459 | 916 | 8.03 |
| F2 | 425 | 1219 | 2437 | 4877 | 9753 | 8.00 |
| F3 | 475 | 3718 | 7438 | 14884 | 29780 | 8.01 |
| F4 | 515 | 6267 | 12531 | 25051 | 50076 | 7.99 |
| F5 | 550 | 2613 | 5223 | 10442 | 20882 | 7.99 |
| F6 | 640 | 4049 | 8094 | 16186 | 32364 | 7.99 |
| F7 | 690 | 1813 | 3624 | 7249 | 14496 | 7.99 |
| F8 | 745 | 201 | 402 | 804 | 1608 | 8.00 |
| FZ | 450 | 5454 | 10909 | 21825 | 43641 | 8.00 |
| FY | 555 | 8694 | 17381 | 34754 | 65525 | 7.54 |
| FXL | 600 | 6767 | 13531 | 27047 | 54077 | 7.99 |
| NIR | 855 | 289 | 578 | 1155 | 2311 | 8.01 |

- Counts scale with the integration multiple. 2x / 1x is 2.00 to 2.01 and 4x / 1x is 4.00 to 4.02 on all 12 bands. 8x / 1x is 7.99 to 8.03 on the 11 bands other than FY.
- FY (555 nm) is flagged saturated at 8x on all 6 readings, including the discarded first. The raw lit reading is 65535 on every one, and net counts are 65525 or 65526 after the dark reading is subtracted. Its 8x / 1x ratio is 7.54. No other band is flagged at any setting.
- Highest dark count across all bands: 5 at 1x, 8 at 2x, 17 at 4x and 36 at 8x.

#### Data file
The logger wrote this file to `spectrometer-data/` at the project root, not to `src/spectrometer-data/`.

| File | Contents |
|---|---|
| `../spectrometer-data/raw-readings-20261202-115338.csv` | Every reading from the session: water blank at 1x, 2x, 4x and 8x, dark, lit, net and flag, including the discarded first measurement. Blanks only, so there is no absorbance file. |

### OLED and button
- The Seeed Grove Beginner Kit has a 0.96 inch OLED display and a button on its board. Owen plans to use them for an on-device measurement option.
- Wrote a display test sketch with a Claude agent: `sketches/oled_screen_test/oled_screen_test.ino`. Each press of a button on pin D6 steps through three screens: blank, sample and a "detected" screen. It is a display test only. It takes no sensor reading and does no classification, and the juice name on the "detected" screen is a placeholder (`Apple`).
- The sketch drives a 128 x 64 SSD1306 OLED at I2C address 0x3C with the Adafruit SSD1306 and Adafruit GFX libraries. The button is read as active low with the internal pull-up (`BUTTON_ACTIVE_LOW = true`).
- The sketch has not been compiled or run. [Run successfully after a change to the button logic: see 3 December.] Owen will continue the OLED work with a separate agent.
- Cut and soldered Grove cables. [Gap: whether the joints were checked for continuity.]
- No change was made to the AS7343 wiring, and no measurements were taken after the water tests above.

Photo of the Grove Beginner Kit (foreground) beside the breadboard with the Arduino and the optical box (file name `20261202_124124`, so taken at 12:41 on 2 December):

![Grove Beginner Kit beside the rig](photos/2026-12-02-grove-beginner-kit-and-rig.jpg)

---

## 3 December 2026

### Planning for data collection
- Reviewed the project log, `src/spectrometer_logger.py` and `src/plot_spectra.py` with a Claude agent to plan how to build a dataset. No measurements were taken.
- Equipment available for sample preparation: a 1 mL pipette.
- Pre-prepared dilutions are available in the lab for 4 December. They were prepared by Zoey. [Gap: which juices, dilution factors and preparation date.]

### Decisions stated by Owen
- Integration 4x is the current setting for the dataset. On 2 December, FY (555 nm) was flagged saturated on water at 8x, and no band was flagged at 4x.
- Owen expects to compare 4x and 8x himself.

### Rig test brief
- Wrote a brief for a Claude Code agent: `Claude outputs/rig-tests-claude-code-brief.md`. It specifies `src/rig_tests.py` with four tests (integration range, LED warm-up, light leak and cuvette reseating) and `src/rig_test_report.py` to regenerate the summaries from the raw CSVs.
- The scripts have not been written. [Gap: result of the agent work and of running the tests on the rig.]

### OLED sketch
- The button logic in `sketches/oled_screen_test/oled_screen_test.ino` was changed after the 2 December entry was written (file modified at 21:19 on 2 December).
- Owen ran the OLED sketch successfully.

## 4 December 2026

### Leak test (external light) on water
- Water in the cuvette, 4x integration, gain 256x. The LED was held on for the whole run and switched off only during each dark read.
- The LED was cold at the start. It had not been warmed up before the test.
- Steps, in run order, with the first and last reading time of each: lights normal 17:34:25 to 17:35:01, torch on seams 17:35:37 to 17:36:14, room lights off 17:37:02 to 17:37:38, lights on again 17:39:26 to 17:40:02.
- Six measurements per step, the first discarded, five kept. Changes are against the lights-normal step of the same repeat.
- The script's verdict is FAIL. Dark counts rise by more than the 5-count limit on the torch step in FY (+6.2) and FXL (+6.6). No core band changes by more than the 0.2% limit.
- Averaged over the 12 bands, net counts change by -0.049% on the torch step, -0.089% on the lights-off step and -0.138% on the lights-on step. The three steps follow the order of the run.

| Band | Centre (nm) | Torch on seams | Room lights off | Lights on again | Dark rise, torch (counts) |
|---|---|---|---|---|---|
| F1 | 405 | -0.097 ± 0.059 | -0.048 ± 0.048 | -0.097 ± 0.059 | +0.0 |
| F2 | 425 | -0.041 ± 0.045 | -0.063 ± 0.013 | -0.095 ± 0.013 | +0.6 |
| FZ | 450 | -0.039 ± 0.018 | -0.048 ± 0.015 | -0.080 ± 0.015 | +3.2 |
| F3 | 475 | +0.022 ± 0.021 | -0.013 ± 0.011 | -0.029 ± 0.007 | +1.8 |
| F4 | 515 | -0.056 ± 0.016 | -0.118 ± 0.008 | -0.182 ± 0.015 | +2.6 |
| F5 | 550 | -0.078 ± 0.028 | -0.136 ± 0.020 | -0.182 ± 0.018 | +1.6 |
| FY | 555 | -0.075 ± 0.019 | -0.093 ± 0.015 | -0.178 ± 0.015 | +6.2 |
| FXL | 600 | -0.085 ± 0.020 | -0.113 ± 0.009 | -0.193 ± 0.013 | +6.6 |
| F6 | 640 | -0.037 ± 0.059 | -0.135 ± 0.013 | -0.174 ± 0.018 | +4.6 |
| F7 | 690 | -0.063 ± 0.034 | -0.103 ± 0.011 | -0.175 ± 0.008 | +3.6 |
| F8 | 745 | +0.000 ± 0.043 | -0.081 ± 0.033 | -0.135 ± 0.043 | +0.4 |
| NIR | 855 | -0.038 ± 0.038 | -0.114 ± 0.036 | -0.133 ± 0.038 | +0.4 |

Values are percent change in net counts against lights-normal, ± the standard error of the five repeats. Dark rise is the change in mean dark counts against lights-normal, in counts.

![Leak test: change in net counts and dark rise by band](../src/spectrometer-data/rig-tests/leak/plots/rig-test-leak-plot-20261204-144715.png)

### LED warm-up on water
- One reading every 30 s for 20 minutes on water, 4x integration, gain 256x. The LED was off for 5 minutes before the start and held on for the run, switched off only during each dark read.
- The final mean is the mean of the last 5 minutes (15 to 20 minutes).
- The script's verdict is FAIL. The core bands (mean above 1000 counts) leave the ±0.1% band after 10 minutes at NIR (855 nm) at 10, 11.5, 18.5 and 20 minutes, and at F2 (425 nm) at 14 minutes. The NIR band has about 1050 counts, so 0.1% is about one count. F1 (405 nm) and F8 (745 nm) are below the core threshold and are not in the verdict.
- Averaged over the 12 bands, counts are 0.28% above the final mean at the start and 0.06% above it at 3 minutes. Most of the fall happens in the first 5 minutes.
- The drift over the last 10 minutes is at most 0.006% per minute in any core band.

| Band | Centre (nm) | Final 5 min mean net counts | Drift, last 10 min (% per min) |
|---|---|---|---|
| F1 | 405 | 412.6 | not in summary |
| F2 | 425 | 4,430.8 | +0.0008 |
| FZ | 450 | 19,907.0 | +0.0004 |
| F3 | 475 | 13,661.2 | +0.0062 |
| F4 | 515 | 22,706.3 | -0.0052 |
| F5 | 550 | 9,494.1 | -0.0039 |
| FY | 555 | 31,573.6 | -0.0035 |
| FXL | 600 | 24,596.4 | -0.0054 |
| F6 | 640 | 14,719.8 | -0.0047 |
| F7 | 690 | 6,604.2 | -0.0011 |
| F8 | 745 | 738.5 | not in summary |
| NIR | 855 | 1,047.8 | -0.0057 |

Final means for F1 and F8 are calculated by the same method as the summary, which omits them. Drift is from the summary, so it is not given for those two bands.

![Warm-up: net counts per band against time](../src/spectrometer-data/rig-tests/warmup/plots/rig-test-warmup-plot-20261204-144715.png)

### Comparison of the two tests
- The leak test ran from cold, during the first 6 minutes after the LED was switched on. In that window the warm-up counts fall by about 0.2%. The leak test's drift of about 0.14% over the same time is consistent with this.
- The room lights and the torch cannot be separated from the drift in this test, because the drift is larger than the step between lights normal and lights off.
- The dark rises on the torch step in FY and FXL were recorded in the same cold window. The data cannot show whether they come from the torch or from the warm-up.
- A second leak test is needed, with the LED warmed up before the readings. See Next steps.

### Device logging (button and screen)
- A working procedure is in place for logging spectrophotometer readings on the device, using the screen and button. This is separate from the data collection work.
- Five capture files labelled `red` from 3 December are in `spectrometer-data/` at the project root (`device-red-20261203-170818.txt` to `device-red-20261203-172925.txt`). The last one holds a sample reading at 4x integration. [Gap: what `red` refers to.]

### Cuvette reinsertion test (blue dye)
- Blue dye in the cuvette, 4x integration, gain 256x. Fill mode recorded as reinsert, with no refill between sets.
- Opening water blank 14:56:30 to 14:57:06, then five sample sets: set 1 14:57:41 to 14:57:56, set 2 14:58:39 to 14:58:53, set 3 14:59:23 to 14:59:38, set 4 15:00:14 to 15:00:29, set 5 15:00:51 to 15:01:06. Closing water blank 15:05:19 to 15:05:55.
- Blank measurements: six per blank, the first discarded. Sample sets: three per set, the first discarded, so two kept per set.
- Absorbance per set: A = -log10(mean net counts of the set / mean net counts of the opening water blank). Mean and SD are across the five sets.
- Pass rule from the script: SD of A below 0.005 on every core band with mean A between 0.1 and 1.5. Core bands are those with mean water net counts above 1000. F1 (405 nm) and F8 (745 nm) are not core.
- The script's verdict is PASS, with no failures.
- The median SD of A across the 10 core bands is 0.000842. The largest is FXL (600 nm) at 0.000956.
- The change from opening to closing water blank is +0.02% to +0.27% across the 12 bands.

| Band | Centre (nm) | Core | Mean A | SD A across 5 sets | Within-set SD A (logger) | Blank change (%) |
|---|---|---|---|---|---|---|
| F1 | 405 | no | 0.3726 | 0.0011 | 0.0011 | +0.266 |
| F2 | 425 | yes | 0.1504 | 0.0008 | 0.0001 | +0.216 |
| FZ | 450 | yes | 0.1170 | 0.0008 | 0.0001 | +0.192 |
| F3 | 475 | yes | 0.1158 | 0.0008 | 0.0002 | +0.195 |
| F4 | 515 | yes | 0.3467 | 0.0009 | 0.0001 | +0.094 |
| F5 | 550 | yes | 0.6492 | 0.0009 | 0.0002 | +0.027 |
| FY | 555 | yes | 0.6615 | 0.0009 | 0.0001 | +0.059 |
| FXL | 600 | yes | 0.9916 | 0.0010 | 0.0003 | +0.050 |
| F6 | 640 | yes | 0.6652 | 0.0008 | 0.0002 | +0.018 |
| F7 | 690 | yes | 0.1014 | 0.0008 | 0.0002 | +0.110 |
| F8 | 745 | no | 0.0772 | 0.0006 | 0.0004 | +0.124 |
| NIR | 855 | yes | 0.2939 | 0.0007 | 0.0003 | +0.106 |

Mean A and SD A are across the five sets. Within-set SD A is the mean of the logger's SD across the two kept readings in each set. Blank change is closing minus opening water blank, in percent of the opening blank.

![Cuvette reinsertion: each set against the mean, and SD across sets](../src/spectrometer-data/rig-tests/reseat/plots/rig-test-reseat-plot-20261204-150843.png)

### Concentration series logger
- Wrote `src/concentration_logger.py` with a Claude Code agent, at Owen's request, for measuring juices at several concentrations. The script reuses the measurement, blank and absorbance functions of `src/spectrometer_logger.py`.
- Sequence: enter the concentration unit, measure a water blank, then for each sample enter its concentration, place it in the cuvette and measure. Entering `blank` at the concentration prompt takes a new blank. Pressing Enter finishes the run.
- Each sample is written to `concentration-results-<timestamp>.csv` in `spectrometer-data/`, with the concentration and unit on every row, alongside the blank and sample means, standard deviations, absorbance, absorbance standard deviation and exclusion reason. Raw readings go to `raw-readings-<timestamp>.csv`, as in the logger.
- A sample is not recorded if its gain or integration differs from the blank. Its raw readings are still written.
- Tested with a mock Arduino before the rig run. A blank of 1000 counts and a sample of 500 counts gave A = 0.301, which is -log10(0.5).

#### Concentration run on the rig
- Run from 16:41 to 17:07 on 4 December, at gain 256x and 4x integration. Unit recorded as %.
- Opening water blank 16:41:48 to 16:42:24, six readings, first discarded. Its mean net count at 425 nm was 4812.8.
- Ten samples, 10 to 100 %, measured in the order 10, 100, 20, 90, 30, 40, 50, 80, 60, 70 %. The table is in the order of concentration.
- A second water blank was taken from 17:07:06 to 17:07:42, after the last sample. No sample followed it, so it is not used in any absorbance value.
- Output: `src/spectrometer-data/concentration-results-20261204-164119.csv` (absorbance) and `raw-readings-20261204-164119.csv` (raw readings).

| Concentration (%) | First reading | Peak A | Peak band (nm) | A at 515 nm | A at 745 nm |
|---|---|---|---|---|---|
| 10 | 16:44:25 | 0.042 | 425 | 0.009 | -0.002 |
| 20 | 16:50:03 | 0.109 | 425 | 0.031 | 0.006 |
| 30 | 16:54:28 | 0.129 | 425 | 0.041 | 0.013 |
| 40 | 16:55:40 | 0.169 | 425 | 0.047 | 0.008 |
| 50 | 16:59:01 | 0.213 | 425 | 0.063 | 0.014 |
| 60 | 17:03:50 | 0.241 | 425 | 0.068 | 0.011 |
| 70 | 17:05:48 | 0.287 | 425 | 0.085 | 0.018 |
| 80 | 17:01:12 | 0.329 | 425 | 0.099 | 0.021 |
| 90 | 16:51:34 | 0.367 | 425 | 0.114 | 0.028 |
| 100 | 16:48:11 | 0.399 | 425 | 0.122 | 0.027 |

Absorbance against the opening blank, one line per concentration. Line opacity increases with concentration.

![Absorbance spectra by concentration, 4 December run](../src/spectrometer-data/concentration-series/plots/concentration-plot-20261204-174312.png)

- Juice: apple.
- [Gap: what the percentage concentration refers to (volume fraction, dilution factor).]
- [Gap: how the samples were prepared, and by whom.]

## 8 December 2026

### Pineapple concentration series
- Juice: pineapple. Concentration is the volume fraction of juice in water. [Gap: age of the pineapple juice is unknown.]
- All sessions at gain 256x and 4x integration, run with `src/concentration_logger.py`. Each blank and sample has six readings, first discarded. Each session took its own opening water blank, and absorbance in each session is against that blank.

#### First run (12:01 session)
- Opening water blank 12:03:50 to 12:04:26. Ten samples measured from 100 % down to 10 %, 12:06:56 to 12:23:16. A closing water blank was taken from 12:24:21 to 12:24:58; no sample followed it, so it is not used in any absorbance value.
- Output: `concentration-results-20261208-120157.csv` and `raw-readings-20261208-120157.csv`.
- The 80, 90 and 100 % readings seemed off to Owen, so he re-measured them. The 80 % repeat used a fresh dilution; the 90 and 100 % repeats did not.

#### Repeats (12:42 and 12:54 sessions)
- 12:42 session: water blank 12:42:41 to 12:43:18, then 80 % from a fresh dilution, 12:43:53 to 12:44:29. Output: `concentration-results-20261208-124222.csv` and `raw-readings-20261208-124222.csv`.
- 12:54 session: water blank 12:54:26 to 12:55:03, then 90 % (12:56:05 to 12:56:41) and 100 % (12:57:22 to 12:57:58), both from the same mixtures as the first run, not fresh dilutions. [Gap: whether the cuvette was refilled or mixed before the 90 and 100 % repeats.] Output: `concentration-results-20261208-125409.csv` and `raw-readings-20261208-125409.csv`.
- Blank mean net count at 425 nm: 4826.0 (12:01), 4723.2 (12:42), 4757.4 (12:54).

| Concentration (%) | Session | Last reading | A at 425 nm | A at 515 nm | A at 640 nm | A at 745 nm | Status |
|---|---|---|---|---|---|---|---|
| 80 | 12:01 | 12:11:07 | 1.461 | 1.130 | 0.867 | 0.749 | kept |
| 80 | 12:42 | 12:44:29 | 1.551 | 1.221 | 0.965 | 0.848 | not used |
| 90 | 12:01 | 12:09:16 | 1.426 | 1.087 | 0.822 | 0.707 | superseded |
| 90 | 12:54 | 12:56:41 | 1.490 | 1.150 | 0.888 | 0.772 | kept |
| 100 | 12:01 | 12:07:32 | 1.534 | 1.173 | 0.890 | 0.766 | superseded |
| 100 | 12:54 | 12:57:58 | 1.634 | 1.271 | 0.994 | 0.870 | kept |

- The 80 % repeat was 0.089 to 0.101 higher in absorbance than the first 80 % reading, in every band except 405 nm.
- 405 nm was flagged weak at 80, 90 and 100 % in every session and has no absorbance value there.

#### Decision stated by Owen
- Keep 10 to 80 % from the first run and 90 and 100 % from the 12:54 repeat.
- Reasoning: in the first run the 90 % reading was lower than the 80 % reading in every band. With the 12:54 repeats, absorbance rises with concentration from 80 to 90 to 100 % in every band. The 80 % repeat sat between the new 90 and 100 % readings in every band, so the first 80 % reading is kept and the repeat is not used.
- The superseded and unused readings stay in their original files.

#### Combined series
- Built by script from the two kept sessions, rows copied unchanged, with a `source_file` column added: `src/spectrometer-data/concentration-series/concentration-results-20261208-pineapple-combined.csv`.

| Concentration (%) | Last reading | Session | Peak A | Peak band (nm) | A at 515 nm | A at 745 nm |
|---|---|---|---|---|---|---|
| 10 | 12:23:16 | 12:01 | 0.241 | 425 | 0.177 | 0.118 |
| 20 | 12:21:59 | 12:01 | 0.427 | 425 | 0.314 | 0.204 |
| 30 | 12:20:18 | 12:01 | 0.594 | 425 | 0.440 | 0.283 |
| 40 | 12:18:31 | 12:01 | 0.829 | 425 | 0.621 | 0.399 |
| 50 | 12:16:34 | 12:01 | 0.946 | 425 | 0.712 | 0.460 |
| 60 | 12:15:05 | 12:01 | 1.069 | 425 | 0.808 | 0.522 |
| 70 | 12:13:06 | 12:01 | 1.257 | 425 | 0.957 | 0.625 |
| 80 | 12:11:07 | 12:01 | 1.461 | 425 | 1.130 | 0.749 |
| 90 | 12:56:41 | 12:54 | 1.490 | 425 | 1.150 | 0.772 |
| 100 | 12:57:58 | 12:54 | 1.634 | 425 | 1.271 | 0.870 |

Absorbance against each session's opening blank, one line per concentration, plotted with `src/plot_concentration_series.py`. Line opacity increases with concentration. 405 nm is missing for 80 to 100 % (flagged weak).

![Absorbance spectra by concentration, pineapple combined series, 8 December](../src/spectrometer-data/concentration-series/plots/concentration-plot-20261208-130439.png)

### Settling test (pulp)
- Purpose stated by Owen: to test whether pulp settling causes the variability between the pineapple repeats.
- Sample: pineapple juice, 50 % by volume in water. [Gap: whether this was a fresh dilution, and the time from filling to the start of the run.]
- Aperture: 15 mm above the bottom of the cuvette, measured to the centre of the 4 mm hole, so the beam spans 13 to 17 mm up from the base.
- All runs used `src/rig_tests.py warmup` (one reading every 30 s, LED held on), gain 256x, 4x integration. The script labels every reading `water`; the contents below are from Owen.

| Run | Contents | Time | Readings | Raw file |
|---|---|---|---|---|
| LED warm-up | water | 14:00:43 to 14:10:43 | 21 | `rig-tests/settling-blank-warmup/rig-test-warmup-20261208-140027.csv` |
| Opening blank | water | 14:16:16 to 14:18:16 | 5 | `rig-tests/settling-blank-open/rig-test-warmup-20261208-141559.csv` |
| Settling | 50 % pineapple, untouched | 14:24:07 to 14:39:07 | 31 | `rig-tests/settling-juice/rig-test-warmup-20261208-142026.csv` |
| Re-mix | same fill, mixed and reinserted | 14:41:04 to 14:43:04 | 5 | `rig-tests/settling-remix/rig-test-warmup-20261208-144003.csv` |
| Closing blank | water | 14:45:51 to 14:47:51 | 5 | `rig-tests/settling-blank-close/rig-test-warmup-20261208-144535.csv` |

[Gap: how the cuvette was mixed before the re-mix run.]

#### Analysis
- New script `src/settling_analysis.py` reads the four runs after the warm-up. A = -log10(net / blank), with the blank interpolated linearly in time between the opening and closing blank means to correct for lamp drift. Outputs in `src/spectrometer-data/rig-tests/settling-analysis/`: `settling-absorbance-20261208-153706.csv`, `settling-summary-20261208-153706.csv` and `settling-fit-20261208-153706.csv`. Core bands are those with mean water net counts above 1000, as in `rig_tests.py`; F1 (405 nm) and F8 (745 nm) are not core.
- The closing blank was 0.95 to 1.32 % higher than the opening blank across the core bands.
- Core-band mean A: 0.6825 at 0 s, 0.6881 to 0.6919 from 30 to 300 s, 0.6659 at 900 s.
- A fit of a flat level followed by a straight line to the core-band mean gives a break at 240 s, a plateau of 0.6896 and a slope of -0.0024 per minute after the break. Sum of squared residuals 0.000111, against 0.000305 for a single straight line.
- Change from plateau to end: -0.0252 to -0.0234 across all 12 bands.
- Re-mix run, core-band mean A: 0.6830 at 0 s, rising to 0.6941 at 120 s.

| Band | Centre (nm) | Core | Plateau mean A (60–300 s) | Plateau SD | Change, plateau to end (840–900 s) | Re-mix mean A | Blank change (%) |
|---|---|---|---|---|---|---|---|
| F1 | 405 | no | 0.7290 | 0.0029 | -0.0234 | 0.7268 | +1.30 |
| F2 | 425 | yes | 0.9450 | 0.0010 | -0.0251 | 0.9429 | +1.19 |
| FZ | 450 | yes | 0.9104 | 0.0012 | -0.0252 | 0.9079 | +0.98 |
| F3 | 475 | yes | 0.8593 | 0.0012 | -0.0246 | 0.8573 | +1.32 |
| F4 | 515 | yes | 0.7177 | 0.0012 | -0.0242 | 0.7152 | +1.23 |
| F5 | 550 | yes | 0.6642 | 0.0012 | -0.0238 | 0.6618 | +1.12 |
| FY | 555 | yes | 0.6475 | 0.0012 | -0.0242 | 0.6445 | +0.99 |
| FXL | 600 | yes | 0.5928 | 0.0012 | -0.0241 | 0.5896 | +0.95 |
| F6 | 640 | yes | 0.5432 | 0.0013 | -0.0239 | 0.5402 | +1.07 |
| F7 | 690 | yes | 0.5024 | 0.0013 | -0.0238 | 0.4991 | +1.10 |
| F8 | 745 | no | 0.4718 | 0.0018 | -0.0238 | 0.4694 | +1.13 |
| NIR | 855 | yes | 0.5179 | 0.0017 | -0.0244 | 0.5152 | +1.30 |

Plateau SD is across the readings from 60 to 300 s. Blank change is closing minus opening water blank, in percent of the opening blank.

![Settling test: change in absorbance per band, and core-band mean with fit](../src/spectrometer-data/rig-tests/settling-analysis/plots/settling-plot-20261208-153706.png)

- The first run of the script (outputs stamped 20261208-152941) marked the wrong bands as core in its summary file. The fit and plot in that run were not affected. Use the 20261208-153706 outputs.

#### Interpretation stated by Owen
- Pulp is the main source of variability between repeats. Absorbance is stable for the first few minutes after filling, then falls as pulp settles out of the beam.

---

## 8 December 2026 (calibration samples)

### Samples
- Four dyes: pink, yellow, blue and green. Each was measured once. [Gap: dye names, supplier and how the solutions were made up.]
- Concentration is not known. The concentration column in the results file reads 100 on every row, as a placeholder.

### Device measurements
- Run with the same procedure as `src/concentration_logger.py`: a water blank, then each sample. Each blank and sample has six readings, the first discarded, and five kept. Absorbance is against the water blank.
- Gain 256x, integration 4x, 12 channels: F1 to F8, FZ, FY, FXL and NIR.
- Timestamps in the results file: pink 18:03:06, yellow 18:04:04, blue 18:05:15, green 18:06:23. [Gap: blank times, which are not in the results file.]
- Results: `../src/spectrometer-data/calibration_data/concentration-results-20261208-180103.csv`
- Raw readings: `../src/spectrometer-data/concentration-series/raw-readings-20261208-180103.csv`

### Reference spectra
- Absorbance spectra from the reference spectrophotometer in the teaching lab: `P.TXT` (pink), `Y.TXT` (yellow), `B.TXT` (blue) and `G.TXT` (green), in `src/spectrometer-data/calibration_data/`. Each runs from 400 to 800 nm at 5 nm steps.
- [Gap: date of the reference measurements. The file headers record 14/01/00.]

### Comparison
- Notebook: `../src/calibration-comparison.ipynb`. The plots are in the notebook.
- Each device channel is compared with the reference absorbance at the channel's nominal wavelength, interpolated linearly. The NIR channel at 855 nm is outside the reference range and is not compared.
- The notebook also averages the reference over 10 nm either side of each channel and repeats the comparison.
- Agreement by juice, generated by script from the results file and the `.TXT` files:

| Juice | n | Pearson r | Slope | Intercept | Mean bias | RMSE |
|---|---|---|---|---|---|---|
| Pink | 11 | 0.964 | 0.739 | 0.007 | -0.111 | 0.133 |
| Yellow | 11 | 0.861 | 0.368 | 0.047 | -0.309 | 0.594 |
| Blue | 11 | 0.964 | 0.743 | 0.044 | -0.056 | 0.096 |
| Green | 11 | 0.758 | 0.281 | 0.157 | -0.196 | 0.439 |
| All juices | 44 | 0.796 | 0.370 | 0.130 | -0.168 | 0.378 |

- Mean bias is negative for every juice.
- The device orders the four juices the same way as the reference (lowest to highest absorbance) on 5 of the 11 channels with a reference value.

Channel by channel, generated by script:

| Juice | Channel | Centre (nm) | Device A | Device SD | Reference A | Device minus reference |
|---|---|---|---|---|---|---|
| Pink | F1_405 | 405 | 0.3571 | 0.0000 | 0.627 | -0.270 |
| Pink | F2_425 | 425 | 0.4689 | 0.0002 | 0.611 | -0.142 |
| Pink | FZ_450 | 450 | 0.5404 | 0.0003 | 0.627 | -0.087 |
| Pink | F3_475 | 475 | 0.5556 | 0.0002 | 0.683 | -0.127 |
| Pink | F4_515 | 515 | 0.5520 | 0.0003 | 0.730 | -0.178 |
| Pink | F5_550 | 550 | 0.3973 | 0.0002 | 0.516 | -0.119 |
| Pink | FY_555 | 555 | 0.3174 | 0.0002 | 0.481 | -0.164 |
| Pink | FXL_600 | 600 | 0.1921 | 0.0003 | 0.227 | -0.035 |
| Pink | F6_640 | 640 | 0.1226 | 0.0001 | 0.176 | -0.053 |
| Pink | F7_690 | 690 | 0.1115 | 0.0003 | 0.150 | -0.039 |
| Pink | F8_745 | 745 | 0.1240 | 0.0005 | 0.129 | -0.005 |
| Pink | NIR_855 | 855 | 0.1437 | 0.0005 | n/a | n/a |
| Yellow | F1_405 | 405 | 0.2125 | 0.0007 | 1.584 | -1.371 |
| Yellow | F2_425 | 425 | 0.9272 | 0.0004 | 1.901 | -0.974 |
| Yellow | FZ_450 | 450 | 0.7878 | 0.0007 | 1.813 | -1.025 |
| Yellow | F3_475 | 475 | 0.5726 | 0.0007 | 0.636 | -0.063 |
| Yellow | F4_515 | 515 | 0.0943 | 0.0007 | 0.120 | -0.026 |
| Yellow | F5_550 | 550 | 0.0585 | 0.0004 | 0.055 | +0.004 |
| Yellow | FY_555 | 555 | 0.0587 | 0.0003 | 0.049 | +0.010 |
| Yellow | FXL_600 | 600 | 0.0260 | 0.0001 | 0.016 | +0.010 |
| Yellow | F6_640 | 640 | 0.0149 | 0.0001 | 0.009 | +0.006 |
| Yellow | F7_690 | 690 | 0.0148 | 0.0001 | 0.007 | +0.008 |
| Yellow | F8_745 | 745 | 0.0296 | 0.0004 | 0.006 | +0.024 |
| Yellow | NIR_855 | 855 | 0.0213 | 0.0002 | n/a | n/a |
| Blue | F1_405 | 405 | 0.3614 | 0.0000 | 0.375 | -0.014 |
| Blue | F2_425 | 425 | 0.2132 | 0.0005 | 0.319 | -0.106 |
| Blue | FZ_450 | 450 | 0.1803 | 0.0006 | 0.261 | -0.081 |
| Blue | F3_475 | 475 | 0.1765 | 0.0005 | 0.239 | -0.063 |
| Blue | F4_515 | 515 | 0.2923 | 0.0004 | 0.278 | +0.014 |
| Blue | F5_550 | 550 | 0.4616 | 0.0005 | 0.480 | -0.018 |
| Blue | FY_555 | 555 | 0.5086 | 0.0005 | 0.525 | -0.016 |
| Blue | FXL_600 | 600 | 0.7015 | 0.0004 | 0.961 | -0.259 |
| Blue | F6_640 | 640 | 0.5110 | 0.0004 | 0.616 | -0.105 |
| Blue | F7_690 | 690 | 0.1329 | 0.0004 | 0.123 | +0.010 |
| Blue | F8_745 | 745 | 0.1178 | 0.0005 | 0.100 | +0.018 |
| Blue | NIR_855 | 855 | 0.2872 | 0.0005 | n/a | n/a |
| Green | F1_405 | 405 | 0.3290 | 0.0011 | 1.598 | -1.269 |
| Green | F2_425 | 425 | 0.7545 | 0.0003 | 1.370 | -0.616 |
| Green | FZ_450 | 450 | 0.5299 | 0.0003 | 0.884 | -0.354 |
| Green | F3_475 | 475 | 0.3812 | 0.0002 | 0.361 | +0.020 |
| Green | F4_515 | 515 | 0.1537 | 0.0002 | 0.169 | -0.015 |
| Green | F5_550 | 550 | 0.1514 | 0.0002 | 0.144 | +0.007 |
| Green | FY_555 | 555 | 0.1858 | 0.0002 | 0.144 | +0.042 |
| Green | FXL_600 | 600 | 0.2256 | 0.0002 | 0.198 | +0.028 |
| Green | F6_640 | 640 | 0.3040 | 0.0002 | 0.336 | -0.032 |
| Green | F7_690 | 690 | 0.1453 | 0.0002 | 0.148 | -0.003 |
| Green | F8_745 | 745 | 0.0731 | 0.0005 | 0.037 | +0.036 |
| Green | NIR_855 | 855 | 0.1431 | 0.0003 | n/a | n/a |

---

## 8 December 2026 (classifier change)

### SVM kernel
- In `src/juice_pipeline_evaluation.ipynb`, the SVM was changed from an RBF kernel to a linear kernel. `C` stays at 1.0. The model is labelled "SVM (Linear)" in sections 7 to 10.
- Owen made the change after seeing low accuracy and other low metrics for the RBF SVM. The decision was made on those results, so the reported linear-SVM scores are optimistic.
- No RBF results are kept alongside the linear results. The RBF code has been replaced, and the change can be reverted.

---

## 8 December 2026 (on-device classifier)

### Model export
- The linear SVM from section 10 of `src/juice_pipeline_evaluation.ipynb` was exported to the device by `src/export_device_model.py`. It uses the 10 bands left after removing F1_405 and F2_425, and the five shape features: centroid, width, slope, area and spectral entropy. Peak is excluded.
- Training set: the 38 spectra in the reduced feature set. Training accuracy of the exported model is 0.947.
- The one-vs-one voting rule on the device agrees with scikit-learn on all 38 spectra.
- Output: `sketches/juice_classifier/model_params.h`, generated by the script, and the test vectors `src/device_model/test_vectors.csv`.

### Device sketch
- `sketches/juice_classifier/juice_classifier.ino` runs on the Arduino with the AS7343 and the OLED. The button steps through blank, sample and result screens.
- A blank or sample is six readings at gain 256x and integration 4x, the first discarded and five kept. This matches the training procedure. A band is rejected if any kept reading is weak or saturated, and the screen names the band.
- The result screen shows the juice and a confidence. Owen compiled and flashed the sketch, and it ran on the board. [Gap: compiler and library versions used.]
- The label is the hard vote winner, which is the rule checked against scikit-learn. A Python port of the board logic reproduces the labels of all 38 test vectors.
- Confidence is a softmax over per-juice soft votes. Each of the six pairs gives a sigmoid of its decision value to the juice it favours and the rest to the other. The port reproduces the confidences in the test vectors to within 3e-10.
- Temperature: the value fitted to out-of-fold scores was 0.120, with out-of-fold negative log likelihood 0.347. At this value the confidence was near-certain on small score differences. The sketch uses 1.0, with out-of-fold negative log likelihood 0.853.
- On a sample that Owen describes as close to blackcurrant, the screen showed orange at 98% with temperature 0.120, and orange at 27% with temperature 1.0. [Gap: the measurement details of that sample, and whether the label changed between the two versions.]
- Button: a short press on the result screen returns to the blank screen, as in the first version. A change to measure the next sample on that press was made and reverted. The sketch has no change from the first version in button behaviour.
- The result screen layout is not final. Owen will decide what it displays.

### Model comparison in the notebook
- Section 11 of `src/juice_pipeline_evaluation.ipynb` compares the linear SVM with multinomial logistic regression, on the reduced feature set with the section 10 5-fold split (seed 42).

| Model | Pooled accuracy | Log loss | Mean top probability, correct | Mean top probability, wrong |
|---|---|---|---|---|
| SVM (Linear) | 0.947 | 0.388 | 0.740 | 0.677 |
| Logistic (multinomial) | 0.816 | 0.410 | 0.798 | 0.537 |

- The section has code only and no written conclusion. [Gap: whether to add one.]
- With seed 0 in a standalone script, logistic regression had pooled accuracy 0.868 and the SVM 0.947. The result depends on the seed.
- Decision stated by Owen: the board keeps the linear SVM. Logistic regression is not used on the board.

### Decisions stated by Owen
- Keep the hard vote winner as the label.
- Do not show a percentage on the result screen until the display is decided.

---

## 9 December 2026

### Pineapple input to the classifier
- Owen changed `CSV_PATHS` in `src/juice_pipeline_evaluation.ipynb` so that pineapple is read from `concentration-results-20261208-pineapple-combined.csv` instead of `concentration-results-20261208-120157.csv`. This matches the 8 December decision to keep 10 to 80 % from the first run and 90 and 100 % from the 12:54 repeat. He then re-ran the notebook from the top.
- At Owen's request, the same change was made to `CSV_PATHS` in `src/export_device_model.py` with a Claude agent. Only the path was changed.
- The export has not been re-run. `sketches/juice_classifier/model_params.h` and `src/device_model/test_vectors.csv` are still the versions generated on 8 December, which were trained with the first-run 90 and 100 % pineapple readings.

### Instructions for agents
- Wrote `src/CLAUDE.md` with a Claude agent, at Owen's request. It maps every script, notebook and sketch (purpose, inputs, outputs, which sketch each logger needs), the status of every data file in `src/spectrometer-data/` (used, superseded, not used, unexplained), and the CSV schemas.
- Rewrote the root `CLAUDE.md` to hold project-wide rules only: folder layout, Python environment, log rules, writing and naming, guardrails. It points to `src/CLAUDE.md` for the code and data. The old version listed only two scripts in `src/` and named files in `Claude outputs/` that are no longer there.

### Python environment
- `.venv` (Python 3.13) held `numpy`, `matplotlib` and `pyserial`. The notebooks, `src/export_device_model.py` and `src/settling_analysis.py` also need `pandas`, `scipy` and `scikit-learn`. Running the notebooks on `.venv` needs `ipykernel`. `ydata-profiling` is needed only for section 4 of the pipeline notebook. Owen is installing these.
- The notebooks were last saved with a kernel called "Python 3.12 (CW2)", from another environment.
- [Gap: installed package versions, and whether `ydata-profiling` installed on Python 3.13.]

### Found while mapping the files
- Three files in `src/spectrometer-data/concentration-series/` are not described in earlier entries:
  - `concentration-results-` and `raw-readings-20261204-192844.csv`: orange, gain 256x, integration 8x, 30 to 100 %.
  - `concentration-results-` and `raw-readings-20261208-170836.csv`: orange, gain 256x, integration 4x, 10, 20 and 30 %.
  - `raw-readings-20261208-164225.csv`: one water blank at integration 1x, with no results file.
- [Gap: what each of these three sessions was for, and whether any of them should be used.]
- The `device-red` serial captures from 3 December are in `src/spectrometer-data/serial-captures/`. The 4 December entry gives their location as `spectrometer-data/` at the project root, which is now empty.
- The header comment of `sketches/juice_classifier/juice_classifier.ino` says the sketch has not been compiled or run on the board. The 8 December entry records that Owen compiled, flashed and ran it.

### Weak-count threshold (analysis, no new measurements)
- Owen asked what the lowest defensible weak-count threshold is, and whether the current 50 counts can be justified. The analysis was done with a Claude agent. Nothing was measured for it.
- The threshold is set as `WEAK_NET = 50` in `sketches/juice_classifier/juice_classifier.ino`, as the weak flag in `sketches/manual_read/manual_read.ino` and `sketches/button_read/button_read.ino`, as `RANGE_CEILING_COUNTS = 50` in `src/rig_tests.py`, and as the dotted line in `src/plot_spectra.py`. A band is excluded from absorbance if any kept reading in the blank or the sample is below it.
- New script: `src/weak_threshold_analysis.py`. It reads every raw-readings file in `concentration-series/` and `juice-sessions/` and the reseat test, uses only kept readings at 4x, and prints the tables below. It writes nothing. Run on 9 December, it used 11 files and 3,984 kept rows at gain 256x. Noise is the SD of net counts within one blank or sample set, using sets with at least 4 kept readings (768 sets).
- The run included `concentration-series/raw-readings-20261209-145417.csv`, one water blank at 4x taken at 14:54 on 9 December, with no results file. It has 4 measurements, not 6. [Gap: what this blank was for, and why it stopped at 4 measurements.]

#### Noise at low counts

| Mean net counts of set | Sets | Median SD | 90th percentile SD | Largest SD | Largest dark SD |
|---|---|---|---|---|---|
| 0 to 25 | 17 | 0.00 | 0.49 | 0.55 | 0.00 |
| 25 to 50 | 13 | 0.00 | 0.55 | 0.89 | 0.00 |
| 50 to 100 | 14 | 0.00 | 0.52 | 0.55 | 0.00 |
| 100 to 200 | 47 | 0.55 | 1.30 | 3.58 | 0.55 |
| 200 to 500 | 69 | 0.45 | 1.14 | 3.78 | 0.55 |
| 500 to 1000 | 97 | 0.55 | 4.85 | 18.43 | 0.55 |
| 1000 to 5000 | 192 | 1.14 | 11.53 | 63.11 | 0.55 |
| 5000 to 70000 | 319 | 3.96 | 10.79 | 57.40 | 1.52 |

- The pooled SD of net counts over sets with a mean below 100 is 0.316 counts (43 sets, 172 degrees of freedom). An SD of 0.45 to 0.55 on five readings is one reading that is 1 count away from the other four.
- Dark counts within a set do not vary in any set with a mean below 100 counts. Across all 4x kept readings the mean dark count is 0.01 (F1) to 4.13 (FY), and the largest single dark count is 17 (NIR). Each net count subtracts the dark of its own reading.

#### Absorbance cost of a low threshold
Absorbance change for one count is log10(N / (N - 1)). Absorbance SD from noise is 0.4343 x 0.316 / N.

| Net counts | Absorbance change for 1 count | Absorbance SD from noise |
|---|---|---|
| 10 | 0.0458 | 0.0137 |
| 20 | 0.0223 | 0.0069 |
| 30 | 0.0147 | 0.0046 |
| 50 | 0.0088 | 0.0027 |

#### Highest measurable absorbance
Ceiling = log10(water net counts / threshold), against the 2 December water blank at 4x (`juice-sessions/raw-readings-20261202-115338.csv`).

| Band | Centre (nm) | Water net counts | Ceiling at 10 | Ceiling at 20 | Ceiling at 30 | Ceiling at 50 |
|---|---|---|---|---|---|---|
| F1 | 405 | 458.8 | 1.66 | 1.36 | 1.18 | 0.96 |
| F2 | 425 | 4877.2 | 2.69 | 2.39 | 2.21 | 1.99 |
| FZ | 450 | 21825.2 | 3.34 | 3.04 | 2.86 | 2.64 |
| F3 | 475 | 14884.0 | 3.17 | 2.87 | 2.70 | 2.47 |
| F4 | 515 | 25051.2 | 3.40 | 3.10 | 2.92 | 2.70 |
| F5 | 550 | 10442.4 | 3.02 | 2.72 | 2.54 | 2.32 |
| FY | 555 | 34753.6 | 3.54 | 3.24 | 3.06 | 2.84 |
| FXL | 600 | 27047.4 | 3.43 | 3.13 | 2.96 | 2.73 |
| F6 | 640 | 16186.2 | 3.21 | 2.91 | 2.73 | 2.51 |
| F7 | 690 | 7248.8 | 2.86 | 2.56 | 2.38 | 2.16 |
| F8 | 745 | 804.0 | 1.91 | 1.60 | 1.43 | 1.21 |
| NIR | 855 | 1155.0 | 2.06 | 1.76 | 1.59 | 1.36 |

#### Readings below 50 counts
- 29 sets in the 4x data have a mean below 50 counts. All are orange or pineapple. 20 of the 29 are F1 or F2.
- The lowest are from the 4 December orange series (`raw-readings-20261204-190106.csv`): orange 100 % gave 2.0 counts on F1, 5.0 on F2, 11.4 on F3, 12.0 on FZ, 14.0 on F8 and 16.0 on NIR.

#### Analysis with a Claude agent
- Random noise does not set the floor. At about 0.3 counts it would allow a threshold of a few counts. A threshold that low is not useful, because the sensor reports whole counts.
- At 50 counts, a 1-count step is 0.0088 in absorbance, below 0.01. This is the clearest stated basis for 50.
- Light that reaches the sensor between the dark read and the lit read adds directly to the net count. The largest dark rise in the leak test (4 December entry) was 6.6 counts (FXL, torch step). As an error, 6.6 counts is about 0.06 absorbance at 50 counts and about 0.14 at 20 counts. The 4 December entry records that these rises happened while the LED was warming up, so they cannot be attributed to the torch. They are an upper estimate, not a measured ambient error.
- On these numbers, about 20 counts is the lowest threshold that can be defended. 10 counts is not defensible, because a single count is then 0.046 in absorbance.
- Lowering the threshold raises the ceiling most on the weak bands: F1 from 0.96 to 1.36, F8 from 1.21 to 1.60 and NIR from 1.36 to 1.76 at 20 counts. The other bands already reach about 2 or more at 50 counts.
- Stray light, and the broad bands departing from Beer–Lambert at low counts, have not been measured. The concentration series has too few points below 50 counts to test this. An opaque blank (black card in the cuvette) would measure stray light directly.
- [Gap: whether Owen keeps 50 counts or lowers the threshold. A change would alter which bands are excluded, so the pipeline and the device model would need to be re-run.]

---

## 9 December 2026 (juice batches)

### Session
- Owen recorded juice batches at gain 256x and integration 4x. Every results file in this session uses those settings.
- Owen states there are three batches of five juices, with six concentrations per juice. The juices in today's files are cranberry, orange, apple, pineapple and blackcurrant.
- Owen states the batch order was batch 3, then batch 1, then batch 2, and that he is on batch 3 at the time of this entry. [Gap: no file carries a batch number, so the batch of each results file is not recorded.]
- Concentrations and sample counts per juice differ between files. The sample table below gives the recorded values as written to the results files.

### Sample sequence

Generated by script from `concentration-results-20261209-*.csv`. Sample numbers start at 1 in each file. The time is the first band of each sample.

| File | Sample | Juice | Recorded concentration (%) | Time |
|---|---|---|---|---|
| `concentration-results-20261209-145417.csv` | 1 | cranberry | 10 | 14:56 |
| `concentration-results-20261209-145417.csv` | 2 | cranberry | 20 | 14:57 |
| `concentration-results-20261209-145417.csv` | 3 | cranberry | 35 | 14:59 |
| `concentration-results-20261209-145417.csv` | 4 | cranberry | 50 | 15:01 |
| `concentration-results-20261209-145417.csv` | 5 | cranberry | 70 | 15:02 |
| `concentration-results-20261209-145417.csv` | 6 | cranberry | 100 | 15:04 |
| `concentration-results-20261209-145417.csv` | 7 | orange | 5 | 15:07 |
| `concentration-results-20261209-145417.csv` | 8 | orange | 5 | 15:08 |
| `concentration-results-20261209-145417.csv` | 9 | orange | 10 | 15:11 |
| `concentration-results-20261209-145417.csv` | 10 | orange | 15 | 15:13 |
| `concentration-results-20261209-145417.csv` | 11 | orange | 20 | 15:15 |
| `concentration-results-20261209-145417.csv` | 12 | orange | 30 | 15:17 |
| `concentration-results-20261209-145417.csv` | 13 | orange | 40 | 15:18 |
| `concentration-results-20261209-145417.csv` | 14 | apple | 10 | 15:25 |
| `concentration-results-20261209-145417.csv` | 15 | apple | 20 | 15:28 |
| `concentration-results-20261209-145417.csv` | 16 | apple | 35 | 15:30 |
| `concentration-results-20261209-145417.csv` | 17 | apple | 35 | 15:31 |
| `concentration-results-20261209-145417.csv` | 18 | apple | 50 | 15:33 |
| `concentration-results-20261209-145417.csv` | 19 | apple | 70 | 15:36 |
| `concentration-results-20261209-145417.csv` | 20 | apple | 100 | 15:37 |
| `concentration-results-20261209-154335.csv` | 1 | pineapple | 10 | 15:48 |
| `concentration-results-20261209-154335.csv` | 2 | pineapple | 20 | 15:49 |
| `concentration-results-20261209-154335.csv` | 3 | pineapple | 40 | 15:54 |
| `concentration-results-20261209-154335.csv` | 4 | pineapple | 55 | 15:58 |
| `concentration-results-20261209-154335.csv` | 5 | pineapple | 70 | 16:01 |
| `concentration-results-20261209-154335.csv` | 6 | pineapple | 70 | 16:04 |
| `concentration-results-20261209-160929.csv` | 1 | blackcurrant | 10 | 16:13 |
| `concentration-results-20261209-160929.csv` | 2 | blackcurrant | 20 | 16:15 |
| `concentration-results-20261209-160929.csv` | 3 | blackcurrant | 35 | 16:24 |
| `concentration-results-20261209-160929.csv` | 4 | blackcurrant | 50 | 16:27 |
| `concentration-results-20261209-160929.csv` | 5 | blackcurrant | 70 | 16:30 |
| `concentration-results-20261209-160929.csv` | 6 | blackcurrant | 100 | 16:33 |
| `concentration-results-20261209-163609.csv` | 1 | pineapple | 0.1 | 16:39 |
| `concentration-results-20261209-163609.csv` | 2 | pineapple | 20 | 16:42 |
| `concentration-results-20261209-163609.csv` | 3 | pineapple | 30 | 16:45 |
| `concentration-results-20261209-163609.csv` | 4 | pineapple | 40 | 16:49 |
| `concentration-results-20261209-163609.csv` | 5 | pineapple | 55 | 16:51 |
| `concentration-results-20261209-163609.csv` | 6 | pineapple | 70 | 16:52 |
| `concentration-results-20261209-163609.csv` | 7 | cranberry | 10 | 16:54 |
| `concentration-results-20261209-163609.csv` | 8 | cranberry | 20 | 16:56 |
| `concentration-results-20261209-163609.csv` | 9 | cranberry | 35 | 16:59 |
| `concentration-results-20261209-163609.csv` | 10 | cranberry | 50 | 17:00 |
| `concentration-results-20261209-163609.csv` | 11 | cranberry | 70 | 17:04 |
| `concentration-results-20261209-163609.csv` | 12 | cranberry | 100 | 17:09 |
| `concentration-results-20261209-163609.csv` | 13 | orange | 5 | 17:13 |
| `concentration-results-20261209-163609.csv` | 14 | orange | 10 | 17:16 |
| `concentration-results-20261209-163609.csv` | 15 | orange | 15 | 17:18 |
| `concentration-results-20261209-163609.csv` | 16 | orange | 20 | 17:20 |
| `concentration-results-20261209-163609.csv` | 17 | orange | 30 | 17:22 |
| `concentration-results-20261209-172810.csv` | 1 | orange | 40 | 17:30 |
| `concentration-results-20261209-172810.csv` | 2 | blackcurrant | 10 | 17:32 |
| `concentration-results-20261209-172810.csv` | 3 | blackcurrant | 20 | 17:34 |
| `concentration-results-20261209-172810.csv` | 4 | blackcurrant | 35 | 17:35 |
| `concentration-results-20261209-172810.csv` | 5 | blackcurrant | 50 | 17:39 |
| `concentration-results-20261209-172810.csv` | 6 | blackcurrant | 70 | 17:40 |
| `concentration-results-20261209-172810.csv` | 7 | blackcurrant | 100 | 17:41 |
| `concentration-results-20261209-172810.csv` | 8 | apple | 10 | 17:44 |
| `concentration-results-20261209-172810.csv` | 9 | apple | 10 | 17:47 |
| `concentration-results-20261209-172810.csv` | 10 | apple | 20 | 17:49 |
| `concentration-results-20261209-172810.csv` | 11 | apple | 35 | 17:50 |
| `concentration-results-20261209-172810.csv` | 12 | apple | 50 | 17:51 |
| `concentration-results-20261209-172810.csv` | 13 | apple | 70 | 17:53 |
| `concentration-results-20261209-172810.csv` | 14 | apple | 100 | 17:54 |
| `concentration-results-20261209-175659.csv` | 1 | orange | 5 | 17:59 |

### Repeated concentrations

- Owen states that where a concentration is repeated within a batch, the second recording is the one to use.
- Repeats within a single file:

- `concentration-results-20261209-145417.csv`: orange 5 %, samples 7, 8
- `concentration-results-20261209-145417.csv`: apple 35 %, samples 16, 17
- `concentration-results-20261209-154335.csv`: pineapple 70 %, samples 5, 6
- `concentration-results-20261209-172810.csv`: apple 10 %, samples 8, 9

- Repeats across files, which may or may not fall within one batch:

- cranberry 10 %: `concentration-results-20261209-145417.csv` sample 1; `concentration-results-20261209-163609.csv` sample 7
- cranberry 20 %: `concentration-results-20261209-145417.csv` sample 2; `concentration-results-20261209-163609.csv` sample 8
- cranberry 35 %: `concentration-results-20261209-145417.csv` sample 3; `concentration-results-20261209-163609.csv` sample 9
- cranberry 50 %: `concentration-results-20261209-145417.csv` sample 4; `concentration-results-20261209-163609.csv` sample 10
- cranberry 70 %: `concentration-results-20261209-145417.csv` sample 5; `concentration-results-20261209-163609.csv` sample 11
- cranberry 100 %: `concentration-results-20261209-145417.csv` sample 6; `concentration-results-20261209-163609.csv` sample 12
- orange 5 %: `concentration-results-20261209-145417.csv` sample 7; `concentration-results-20261209-145417.csv` sample 8; `concentration-results-20261209-163609.csv` sample 13; `concentration-results-20261209-175659.csv` sample 1
- orange 10 %: `concentration-results-20261209-145417.csv` sample 9; `concentration-results-20261209-163609.csv` sample 14
- orange 15 %: `concentration-results-20261209-145417.csv` sample 10; `concentration-results-20261209-163609.csv` sample 15
- orange 20 %: `concentration-results-20261209-145417.csv` sample 11; `concentration-results-20261209-163609.csv` sample 16
- orange 30 %: `concentration-results-20261209-145417.csv` sample 12; `concentration-results-20261209-163609.csv` sample 17
- orange 40 %: `concentration-results-20261209-145417.csv` sample 13; `concentration-results-20261209-172810.csv` sample 1
- apple 10 %: `concentration-results-20261209-145417.csv` sample 14; `concentration-results-20261209-172810.csv` sample 8; `concentration-results-20261209-172810.csv` sample 9
- apple 20 %: `concentration-results-20261209-145417.csv` sample 15; `concentration-results-20261209-172810.csv` sample 10
- apple 35 %: `concentration-results-20261209-145417.csv` sample 16; `concentration-results-20261209-145417.csv` sample 17; `concentration-results-20261209-172810.csv` sample 11
- apple 50 %: `concentration-results-20261209-145417.csv` sample 18; `concentration-results-20261209-172810.csv` sample 12
- apple 70 %: `concentration-results-20261209-145417.csv` sample 19; `concentration-results-20261209-172810.csv` sample 13
- apple 100 %: `concentration-results-20261209-145417.csv` sample 20; `concentration-results-20261209-172810.csv` sample 14
- pineapple 20 %: `concentration-results-20261209-154335.csv` sample 2; `concentration-results-20261209-163609.csv` sample 2
- pineapple 40 %: `concentration-results-20261209-154335.csv` sample 3; `concentration-results-20261209-163609.csv` sample 4
- pineapple 55 %: `concentration-results-20261209-154335.csv` sample 4; `concentration-results-20261209-163609.csv` sample 5
- pineapple 70 %: `concentration-results-20261209-154335.csv` sample 5; `concentration-results-20261209-154335.csv` sample 6; `concentration-results-20261209-163609.csv` sample 6
- blackcurrant 10 %: `concentration-results-20261209-160929.csv` sample 1; `concentration-results-20261209-172810.csv` sample 2
- blackcurrant 20 %: `concentration-results-20261209-160929.csv` sample 2; `concentration-results-20261209-172810.csv` sample 3
- blackcurrant 35 %: `concentration-results-20261209-160929.csv` sample 3; `concentration-results-20261209-172810.csv` sample 4
- blackcurrant 50 %: `concentration-results-20261209-160929.csv` sample 4; `concentration-results-20261209-172810.csv` sample 5
- blackcurrant 70 %: `concentration-results-20261209-160929.csv` sample 5; `concentration-results-20261209-172810.csv` sample 6
- blackcurrant 100 %: `concentration-results-20261209-160929.csv` sample 6; `concentration-results-20261209-172810.csv` sample 7

- [Gap: which of the cross-file repeats fall within the same batch, so that the second recording can be selected.]

### Recording error

- Pineapple sample 1 in `concentration-results-20261209-163609.csv` (16:39) was recorded as 0.1 %. Owen states the concentration should be 10 %.
- Pineapple 10 % also appears as sample 1 in `concentration-results-20261209-154335.csv` (15:48).
- The raw file has not been edited. The results file has been corrected in a copy, `concentration-results-20261209-163609-corrected.csv` (see the 10 December 2026 entry). The original results file is unchanged.
- [Gap: whether the 0.1 % value is the only recording error of this kind.]

### Blanking

- Owen states blanking was not uniform across the session. The table lists every water blank set in today's raw files, using the F1 band. Each set has six readings, and the first reading of every set is marked kept 0.
- Blank sets per file range from one to three. Blanks were not taken before every sample set.
- The 14:54 blank set recorded in the 9 December entry above had four readings at the time of writing. `raw-readings-20261209-145417.csv` now holds six readings for that set and was last written at 15:39. [Gap: why the earlier count was four.]
- Owen states that a process is needed to analyse the effect of non-uniform blanking. No process has been written.

| File | Set | Start | Readings | Kept | F1 net, kept readings |
|---|---|---|---|---|---|
| `raw-readings-20261209-145417.csv` | 1 | 14:54:37 | 6 | 5 | 458 to 459 |
| `raw-readings-20261209-145417.csv` | 2 | 15:19:05 | 6 | 5 | 459 to 459 |
| `raw-readings-20261209-145417.csv` | 3 | 15:38:47 | 6 | 5 | 456 to 456 |
| `raw-readings-20261209-154335.csv` | 1 | 15:43:56 | 6 | 5 | 456 to 456 |
| `raw-readings-20261209-154335.csv` | 2 | 16:06:26 | 6 | 5 | 456 to 457 |
| `raw-readings-20261209-160929.csv` | 1 | 16:09:46 | 6 | 5 | 455 to 457 |
| `raw-readings-20261209-160929.csv` | 2 | 16:34:30 | 6 | 5 | 441 to 442 |
| `raw-readings-20261209-163609.csv` | 1 | 16:36:26 | 6 | 5 | 442 to 442 |
| `raw-readings-20261209-163609.csv` | 2 | 17:13:50 | 6 | 5 | 445 to 445 |
| `raw-readings-20261209-172810.csv` | 1 | 17:28:29 | 6 | 5 | 441 to 442 |
| `raw-readings-20261209-172810.csv` | 2 | 17:46:07 | 6 | 5 | 458 to 458 |
| `raw-readings-20261209-172810.csv` | 3 | 17:55:14 | 6 | 5 | 456 to 457 |
| `raw-readings-20261209-175659.csv` | 1 | 17:57:19 | 6 | 5 | 457 to 457 |

## 10 December 2026 (data handling)

### 0.1 % correction
- Owen states the pineapple sample recorded as 0.1 % (sample 1, 16:39, `concentration-results-20261209-163609.csv`) should be 10 %, and that the change can be made in the CSV.
- The corrected values are in [`concentration-results-20261209-163609-corrected.csv`](../src/spectrometer-data/concentration-series/concentration-results-20261209-163609-corrected.csv), written after the original file. The 12 band rows of the sample have `concentration` changed from 0.1 to 10.0. No other field differs from the original.
- The original results file is kept unchanged. `raw-readings-20261209-163609.csv` is not edited and still labels the sample `pineapple 0.1`.
- The notebook `juice_pipeline_evaluation.ipynb` loads the corrected file.

### Batches
- The 9 December samples form 15 runs of consecutive samples of the same juice. Five runs make one batch, so the runs fall into three time blocks. The blocks are numbered in time order here:

| Time block | First sample | Last sample | Runs | Samples before repeat handling | Samples after |
|---|---|---|---|---|---|
| 1 | 14:56 | 16:33 | 5 | 32 | 29 |
| 2 | 16:39 | 17:54 | 5 | 31 | 30 |
| 3 | 17:59 | 18:55 | 5 | 31 | 30 |

- Owen states the batch order was batch 3, then batch 1, then batch 2. Time block 1 is batch 3, block 2 is batch 1 and block 3 is batch 2 (confirmed by Owen, 12 December). Block 1 holds the only batch with five pineapple samples after repeat handling. Owen's earlier statement that batch 1 should have five pineapple referred to time block 1, which is batch 3 (corrected 12 December).

### Repeat pairs
- Five consecutive samples of the same juice at the same concentration form repeat pairs. For each pair the first reading is dropped and the second is kept. No values are averaged. The notebook previously averaged each pair; that was replaced on 10 December.
- Five first readings were dropped, removing 60 rows (each sample has 12 bands). The 9 December rows fell from 1128 to 1068, and all rows from 1608 to 1548.

| Juice | Concentration (%) | Times | File |
|---|---|---|---|
| orange | 5 | 15:07 and 15:08 | `concentration-results-20261209-145417.csv` |
| apple | 35 | 15:30 and 15:31 | `concentration-results-20261209-145417.csv` |
| pineapple | 70 | 16:01 and 16:04 | `concentration-results-20261209-154335.csv` |
| apple | 10 | 17:44 and 17:47 | `concentration-results-20261209-172810.csv` |
| cranberry | 70 | 18:33 and 18:34 | `concentration-results-20261209-175659.csv` |

### Notebook
- The 4 to 8 December data is labelled `batch 0`.
- The pipeline loads the six 9 December results files and includes cranberry. Sections 5 to 11 group spectra by batch as well as juice.
- The notebook has been checked with the system Python, not with the project `.venv`.

---

## 11 December 2026

### New device
- Built a new device. It has a shorter sensor compartment than the previous box, and all the wiring is contained inside it.
- The components are the same as on the previous rig, except the LED resistor, which is a different 150 ohm resistor.
- The breadboard is no longer used.
- Panel: v15 (`optical-box-print-parts-v15/`). Its notes list two new parts. `01-panel` is the v14 panel with two M3 through-holes (3.4 mm) on the housing centre line, one beyond the button and one beyond the OLED. `02-under-plate` is a 3 mm plate under the OLED and the button, held by 2 x M3 x 12 screws through the panel with nuts underneath. The panel screws to the box with 4 x M3 x 12.
- The panel went through print-part versions v10 to v14 on 10 December before v15 on 11 December. The device is a hybrid: the v15 panel is fitted to the v13 body.

### Sketches
- `sketches/juice_classifier/juice_classifier.ino` and `sketches/manual_read/manual_read.ino` were compiled, flashed and run on the new device, and both work.
- The header comment in `juice_classifier.ino` was updated on 12 December to record that it was compiled, flashed and run on 11 December.

### Photos
Enclosure and sensor:

![Enclosure with the AS7343 board on foam and the lid plate beside it](photos/2026-12-11-img6850-enclosure-with-as7343-sensor-and-lid-plate.jpg)

![Enclosure from the front with the sensor wiring](photos/2026-12-11-img6851-enclosure-front-with-sensor-wiring.jpg)

![Enclosure from an angle with the sensor board](photos/2026-12-11-img6852-enclosure-angled-with-sensor-board.jpg)

![Enclosure with the textured lid plate screwed on](photos/2026-12-11-img6853-enclosure-with-lid-plate-fitted.jpg)

![Enclosure open at the back with the wiring](photos/2026-12-11-img6854-enclosure-open-back-wiring.jpg)

LED:

![LED and resistor soldered, held in helping hands](photos/2026-12-11-img6855-led-and-resistor-soldered.jpg)

![LED fitted in the side wall, with the push button in its plate](photos/2026-12-11-img6856-led-fitted-and-push-button-panel.jpg)

![LED fitted in the side wall](photos/2026-12-11-img6857-led-fitted-in-side-wall.jpg)

Panel:

![Panel underside with the OLED header and button wiring](photos/2026-12-11-img6858-control-panel-underside-held.jpg)

![Panel underside resting on the enclosure](photos/2026-12-11-img6859-control-panel-underside-on-enclosure.jpg)

![Panel from the side with the screws and wiring](photos/2026-12-11-img6860-control-panel-side-with-standoffs.jpg)

![Panel front with the OLED and button, beside the Arduino and enclosure](photos/2026-12-11-img6862-control-panel-front-oled-and-button.jpg)

Electronics and assembly:

![Arduino and panel wiring beside the enclosure](photos/2026-12-11-img6861-nano-and-panel-wiring.jpg)

![Arduino Nano 33 BLE Sense Rev2 on USB, wired to the panel](photos/2026-12-11-img6863-nano-33-ble-sense-with-usb.jpg)

![Assembled device with the panel lifted, sensor port and USB connected](photos/2026-12-11-img6864-assembled-sensor-port-and-usb.jpg)

![Assembled device with the panel lifted, LED side](photos/2026-12-11-img6865-assembled-led-side.jpg)

---

## 12 December 2026

### Sketch change
- `sketches/manual_read/manual_read.ino` now keeps the LED on at all times outside measurements, to combat drift. The LED is switched off only for each dark read.
- [Gap: whether the two tests below ran with this version. The file was last saved at 14:18, after both tests.]

### LED warm-up on water (new device)
- One reading every 30 s for 20 minutes on water, gain 256x, 4x integration. Run `rig-test-warmup-20261212-130445`, first reading 13:22:40, last 13:42:40. All 41 readings were kept and none was flagged.
- The LED was held on for the run and switched off only during each dark read.
- [Gap: the file name is stamped 13:04:45, but the first reading is at 13:22:40. Whether the LED was on before 13:22, and from when.]
- The final mean is the mean of the last 5 minutes (15 to 20 minutes).
- The script's verdict is PASS. It reports the counts settled at 270 s.
- Core bands (mean above 1000 counts) are the nine other than F1 (405 nm), F8 (745 nm) and NIR (855 nm). NIR was core on 4 December. It now has 926 counts.
- Averaged over the 12 bands, counts are 0.33% above the final mean at the start and 0.09% above it at 3 minutes.
- The drift over the last 10 minutes is at most 0.0034% per minute in any core band.

| Band | Centre (nm) | Final 5 min mean net counts | At start (% of final) | Drift, last 10 min (% per min) |
|---|---|---|---|---|
| F1 | 405 | 409.0 | +0.24 | not in summary |
| F2 | 425 | 4,145.6 | +0.23 | +0.0024 |
| FZ | 450 | 19,543.0 | +0.23 | -0.0002 |
| F3 | 475 | 14,131.8 | +0.01 | +0.0013 |
| F4 | 515 | 21,032.8 | +0.40 | -0.0011 |
| F5 | 550 | 9,427.8 | +0.39 | -0.0034 |
| FY | 555 | 31,905.7 | +0.49 | -0.0019 |
| FXL | 600 | 18,574.7 | +0.48 | -0.0012 |
| F6 | 640 | 14,256.8 | +0.42 | -0.0022 |
| F7 | 690 | 7,001.5 | +0.32 | -0.0020 |
| F8 | 745 | 736.3 | +0.37 | not in summary |
| NIR | 855 | 926.0 | +0.43 | not in summary |

Final means for F1, F8 and NIR are calculated by the same method as the summary, which omits them. Drift is from the summary, so it is not given for those three bands.

![Warm-up on the new device: net counts per band against time](../src/spectrometer-data/rig-tests/warmup/plots/rig-test-warmup-20261212-130445.png)

### Cuvette reinsertion test (summer fruits juice)
- Sample: very old summer fruits juice. [Gap: dilution, and how old the juice is.]
- Gain 256x, 4x integration. Fill mode recorded as reinsert, with no refill between sets. Run `rig-test-reseat-20261212-140450`, label `old squash`.
- Opening water blank 14:05:07 to 14:05:43, then five sample sets: set 1 14:06:09 to 14:06:23, set 2 14:06:45 to 14:06:59, set 3 14:07:17 to 14:07:32, set 4 14:07:50 to 14:08:04, set 5 14:08:31 to 14:08:46. Closing water blank 14:09:05 to 14:09:41.
- Blank measurements: six per blank, the first discarded. Sample sets: three per set, the first discarded, so two kept per set. No reading was flagged.
- Absorbance per set: A = -log10(mean net counts of the set / mean net counts of the opening water blank). Mean and SD are across the five sets.
- The script's verdict is PASS, with no failures.
- Eight core bands have mean A between 0.1 and 1.5 and enter the pass rule. F7 (690 nm, mean A 0.0760) is core but below 0.1. The median SD of A across the eight is 0.001838. The largest is FXL (600 nm) at 0.001881.
- The change from opening to closing water blank is -1.16% to -1.41% across the 12 bands.
- On 4 December (blue dye, previous device) the median SD of A across 10 core bands was 0.000842.

| Band | Centre (nm) | Core | Mean A | SD A across 5 sets | Within-set SD A (logger) | Blank change (%) |
|---|---|---|---|---|---|---|
| F1 | 405 | no | 0.3824 | 0.0019 | 0.0011 | -1.318 |
| F2 | 425 | yes | 0.6501 | 0.0019 | 0.0004 | -1.262 |
| FZ | 450 | yes | 0.7009 | 0.0016 | 0.0002 | -1.281 |
| F3 | 475 | yes | 0.6688 | 0.0016 | 0.0001 | -1.156 |
| F4 | 515 | yes | 0.5669 | 0.0019 | 0.0002 | -1.380 |
| F5 | 550 | yes | 0.4437 | 0.0018 | 0.0001 | -1.365 |
| FY | 555 | yes | 0.3535 | 0.0018 | 0.0001 | -1.366 |
| FXL | 600 | yes | 0.2215 | 0.0019 | 0.0001 | -1.390 |
| F6 | 640 | yes | 0.1110 | 0.0019 | 0.0001 | -1.340 |
| F7 | 690 | yes | 0.0760 | 0.0019 | 0.0001 | -1.412 |
| F8 | 745 | no | 0.0784 | 0.0019 | 0.0003 | -1.411 |
| NIR | 855 | no | 0.1263 | 0.0018 | 0.0003 | -1.315 |

Mean A and SD A are across the five sets. Within-set SD A is the mean of the logger's SD across the two kept readings in each set. Blank change is closing minus opening water blank, in percent of the opening blank.

---

## 12 December 2026 (classifier evaluation review)

Analysis only, with a Claude agent. No new measurements.

### Review of `juice_pipeline_evaluation.ipynb`
- Every split in sections 6 to 10 (leave-one-out, 80:20, 5-fold, bootstrap) is made by spectrum. A held-out spectrum always has the other dilutions of its own run in the training set, with the same carton, preparation, blank and session.
- The reduced feature set (F1_405 and F2_425 dropped) holds 121 spectra from 19 runs: 4 each of apple, blackcurrant, orange and pineapple, and 3 of cranberry. A run is one 4 to 8 December file, or one block of consecutive same-juice samples on 9 December.
- Cells 25 and 30 contain `SVC(kernel="rbf")`, labelled "SVM (Linear)", and were not run after that edit. Their stored outputs reproduce with a linear kernel (accuracy 0.80, balanced accuracy 0.77, all bands, leave-one-out), not with RBF (0.81, 0.73).
- The model labelled "Baseline (majority)" uses `strategy="uniform"`.
- The markdown of sections 9 and 10 states `random_state=0` and an 80:20 split. The code uses `RANDOM_SEED = 42` and `test_size=0.3` (37 test spectra).
- The comment that `peak_nm` is 425 nm for every spectrum is not correct: in the reduced set cranberry peaks at 515 nm, and blackcurrant at 450 or 515 nm.
- The notebook itself is unchanged.

### Stated by Owen
- The three 9 December batches come from the same cartons, pipetted independently into separate cuvettes.
- The 4 to 8 December cartons are not the ones used on 9 December. The 9 December cartons were fresh that day.
- In the pineapple combined file, the 90 and 100 % readings are later measurements of the same cuvettes.
- Batch numbers: the 9 December time blocks map to Owen's batches as block 1 = batch 3, block 2 = batch 1, block 3 = batch 2. Block 1 is the only block without a 30 % pineapple sample, and Owen states pineapple 30 % is missing from batch 3. `juice_pipeline_evaluation.ipynb` still labels the blocks 1 to 3 in time order. `juice_pipeline_grouped_evaluation.ipynb` was changed the same evening to use Owen's batch numbers, with the block kept in a `time_block` column.

### New notebook: `src/juice_pipeline_grouped_evaluation.ipynb`
- Same data, cleaning and band set as the earlier notebook. Evaluates by run, not by spectrum. Writes one file, the analysis set below, and never overwrites it. Added to `src/CLAUDE.md`.
- Fixed before running: three feature sets (the five shape features; SNV on the 10 bands, each spectrum minus its mean and divided by its standard deviation; SNV followed by PCA with 3 components fitted in the training folds), five models (uniform random baseline, linear SVM, logistic regression, decision tree of depth 3, random forest of 200 trees), seed 42.
- Evaluations: leave one run out; train on 4 to 8 December and test on 9 December (cranberry left out of the five-juice test, as it is absent from training); train on 9 December and test on 4 to 8 December; bootstrap of 200 resamples over whole runs; leave one juice out for the colour classes.
- Two tasks: five juices, and three colour classes (pale: apple; yellow-orange: orange and pineapple; red-purple: blackcurrant and cranberry). The grouping was chosen after seeing the five-juice confusions.
- Run by Claude with scikit-learn 1.7.2, after the batch labels were changed to Owen's batch numbers. The random forest and the uniform baseline depend on the order of the spectra, which the relabelling changed: they differ by up to 0.03 from the first run of the same day. All other figures are unchanged, and the shape-feature results match the review figures.
- Analysis set: `src/spectrometer-data/concentration-series/juice-analysis-set-20261212.csv`, written by section 10 of the notebook. 1548 rows: 129 samples of 12 bands each, after the 0.1 % correction and the repeat-pair rule. The columns of the results files, plus `source_file`, `period`, `time_block`, `batch` (Owen's numbers), `run`, `colour_class` and `in_reduced_set` (True for the 121 samples in the reduced set). Samples: batch 0, 40; batch 3, 29; batch 1, 30; batch 2, 30.

Balanced accuracy, five juices (chance 0.20):

| Feature set | Model | Leave one run out | Train 4-8 Dec, test 9 Dec | Train 9 Dec, test 4-8 Dec |
|---|---|---|---|---|
| shape | Uniform random (baseline) | 0.20 | 0.18 | 0.13 |
| shape | Linear SVM | 0.58 | 0.56 | 0.50 |
| shape | Logistic regression | 0.49 | 0.64 | 0.50 |
| shape | Decision tree | 0.78 | 0.72 | 0.50 |
| shape | Random forest | 0.77 | 0.72 | 0.49 |
| SNV | Uniform random (baseline) | 0.20 | 0.18 | 0.13 |
| SNV | Linear SVM | 0.57 | 0.75 | 0.50 |
| SNV | Logistic regression | 0.62 | 0.79 | 0.50 |
| SNV | Decision tree | 0.90 | 0.75 | 0.50 |
| SNV | Random forest | 0.85 | 0.75 | 0.50 |
| SNV + PCA | Uniform random (baseline) | 0.20 | 0.18 | 0.13 |
| SNV + PCA | Linear SVM | 0.31 | 0.75 | 0.50 |
| SNV + PCA | Logistic regression | 0.33 | 0.73 | 0.50 |
| SNV + PCA | Decision tree | 0.50 | 0.75 | 0.50 |
| SNV + PCA | Random forest | 0.72 | 0.76 | 0.50 |

Balanced accuracy, three colour classes (chance 0.33):

| Feature set | Model | Leave one run out | Train 4-8 Dec, test 9 Dec | Train 9 Dec, test 4-8 Dec |
|---|---|---|---|---|
| shape | Uniform random (baseline) | 0.35 | 0.29 | 0.40 |
| shape | Linear SVM | 0.99 | 0.84 | 1.00 |
| shape | Logistic regression | 0.98 | 0.94 | 1.00 |
| shape | Decision tree | 0.98 | 0.97 | 1.00 |
| shape | Random forest | 0.99 | 0.97 | 0.94 |
| SNV | Uniform random (baseline) | 0.35 | 0.29 | 0.40 |
| SNV | Linear SVM | 0.99 | 1.00 | 0.97 |
| SNV | Logistic regression | 0.98 | 0.98 | 0.97 |
| SNV | Decision tree | 0.96 | 1.00 | 0.97 |
| SNV | Random forest | 0.99 | 1.00 | 1.00 |
| SNV + PCA | Uniform random (baseline) | 0.35 | 0.29 | 0.40 |
| SNV + PCA | Linear SVM | 0.99 | 1.00 | 0.97 |
| SNV + PCA | Logistic regression | 0.98 | 0.98 | 0.97 |
| SNV + PCA | Decision tree | 0.96 | 0.91 | 1.00 |
| SNV + PCA | Random forest | 0.99 | 0.94 | 1.00 |

- Run bootstrap, five juices: shape random forest 0.82 (0.60 to 1.00), SNV random forest 0.86 (0.65 to 1.00). Colour classes: 0.98 to 0.99 for every feature set with the linear SVM and random forest, lowest bound 0.89.
- Leave one juice out (colour classes): orange, pineapple and cranberry are placed in the correct class by every feature set and model; blackcurrant 0.79 to 1.00.
- Five juices, leave one run out: the errors are between blackcurrant and cranberry, and between orange and pineapple. Every feature set and model other than the baseline scores 0.49 to 0.50 when trained on 9 December and tested on 4 to 8 December.

### Decision stated by Owen
- The report groups the juices into the three colour classes.

### Apple outliers
- Owen found outlying apple spectra at 50 % and above in the notebook's time block 3 (18:47 to 18:55), which is batch 2 in Owen's numbering.
- In the five shape features (standardised), these spectra lie 2.01 to 3.03 standard-deviation units from the median of the three batches at 50, 70 and 100 %; the other two batches lie within 0.27.
- One of them (50 %) is misclassified in leave one run out, by both the linear SVM and the random forest. Leaving the three spectra out changes five-juice balanced accuracy by at most 0.01, and the colour classes from 0.98 to 0.99 to 1.00. They are kept in the analysis.
- The apple run in that block was the last of the day, was blanked against the water blank taken at 18:46 (about 2 minutes before its first sample at 18:47:55), and took 7 minutes against 12 and 10 minutes for the other two apple runs. (Corrected 14 December, confirmed by Owen: this line first said the run was measured 51 to 58 minutes after its file's only blank at 17:57. `raw-readings-20261209-175659.csv` holds eight water blanks, and the blank values stored with the run's rows match the 18:46 blank.)
- [Gap: cause of the outliers. Owen does not know.]

### Blanking and min-max scaling
- The 13 water blanks of 9 December moved almost equally in all 10 bands used: from -2.42 % to +1.17 % of the day mean in each band. The largest absorbance offset from the choice of blank is 0.0137 to 0.0156 depending on band. An offset equal in every band is removed by min-max normalisation, so only the difference between bands, about 0.002, reaches the shape features.
- The spread of apple between the three batches (standardised shape features) is 0.87, 0.40, 0.23, 1.82, 1.42 and 1.23 at 10, 20, 35, 50, 70 and 100 %. It is largest at high concentration, so uneven blanking does not account for it.

### Reference data
- Owen added `src/reference-data.zip`: reference spectra for the 9 December batches, 90 `.TXT` files and `~TMPLIST.TXT` in the folder `09dec_juices_batches_shared_files`.
- File names give the juice letter (A, B, C, O, P), the concentration as a fraction (for example `035` for 35 %) and the batch number in Owen's numbering (1 to 3). The batch 2 suffix is written `_2`, the others `-1` and `-3`. `C_7-3` is cranberry 70 %, batch 3. There is no pineapple 30 % for batch 3.
- The archive has not been extracted or analysed.
- [Gap: brands of the juices.]

---

## 12 December 2026 (reference comparison)

### Script and matching
- `src/compare_reference_spectra.py` reads `src/reference-data.zip` and `src/spectrometer-data/concentration-series/juice-analysis-set-20261212.csv`. It plots the device spectra over the reference spectra, one figure per juice, with batches 1 to 3 as rows and concentrations as columns. Pineapple batch 3 has no 30 % sample, so that panel is empty.
- Device samples and reference scans are paired by juice, batch and concentration. All 89 device samples matched one reference scan each. `~TMPLIST.TXT` in the archive is not a scan and was skipped.
- File name suffixes `-1`, `_2` and `-3` are batches 1, 2 and 3. `C_7-3.TXT` is read as cranberry 70 %, assumed to be a typo for `C_07-3`.
- The reference is read at each device band's nominal wavelength. These are all on its 5 nm grid. NIR_855 lies outside the reference range (400 to 800 nm) and is not compared.
- The archive was not analysed before this entry.

### Outputs
- Plots (no grid lines): [apple](../src/spectrometer-data/reference-comparison/plots/device-vs-reference-apple-20261212-220515.png), [blackcurrant](../src/spectrometer-data/reference-comparison/plots/device-vs-reference-blackcurrant-20261212-220515.png), [cranberry](../src/spectrometer-data/reference-comparison/plots/device-vs-reference-cranberry-20261212-220515.png), [orange](../src/spectrometer-data/reference-comparison/plots/device-vs-reference-orange-20261212-220515.png), [pineapple](../src/spectrometer-data/reference-comparison/plots/device-vs-reference-pineapple-20261212-220515.png). Device points show ±1 SD.
- Table: `src/spectrometer-data/reference-comparison/reference-comparison-20261212-220515.csv`, 1,068 rows (89 samples × 12 bands), with the reference value at each band.
- Earlier outputs from two runs at 21:48 and 21:59 were removed as duplicates of this set.

### Device minus reference, by juice
Generated by script from the table above. Units are absorbance. A negative mean means the device reads lower.

| Juice | Bands compared | Mean difference | RMS difference |
|---|---|---|---|
| apple | 198 | -0.036 | 0.083 |
| blackcurrant | 198 | -0.047 | 0.134 |
| cranberry | 198 | -0.034 | 0.100 |
| orange | 182 | -0.570 | 0.657 |
| pineapple | 170 | -0.722 | 0.801 |

### Observations
- Apple, blackcurrant and cranberry: the device reads slightly below the reference.
- Orange and pineapple: the device reads well below the reference at every concentration shown.
- Orange at 30 % and 40 %, in all three batches: the reference reads 3.000 over part of the range, its upper limit. Values at that limit are not true absorbances.
- Orange and pineapple reference scans have a step near 540 nm. Owen's view is that this comes from the blank, which was measured once for the whole set. Not checked.
- Owen notes that the device has absorbance limitations.
- Possible contributing factor, not confirmed: pulp scatter. Orange and pineapple contain pulp, and light scattered out of the beam, or reaching the detector, changes the apparent absorbance. The device and the reference may differ in how they treat scatter. Apple, blackcurrant and cranberry show the smallest differences.
- [Gap: path length of the reference cuvette.]

---

## 13 December 2026 (sensor response and under-reading)

Explanation of the AS7343 spectral responsivity graph and of why the device under-reads absorbance in F1 and F2 and for orange and pineapple. Analysis only, no new measurements.

Sources: the AS7343 spectral responsivity figure (datasheet), water blank at 4x in `src/spectrometer-data/juice-sessions/raw-readings-20261202-115338.csv`, yellow dye in `src/spectrometer-data/calibration_data/concentration-results-20261208-180103.csv` and `Y.TXT`, and `src/spectrometer-data/reference-comparison/reference-comparison-20261212-220515.csv`. Ratios are medians of device absorbance divided by reference absorbance, for reference values between 0.05 and 1.0.

### What the graph means
Each channel is not one wavelength. The curve shows the range of colours a channel collects, and how strongly it responds to each one. F1 is labelled 405 nm, but it collects light from roughly 380 to 430 nm. A tiny amount also gets through from much further away, too small to see on this plot.

So each number the sensor gives is a mix: how much light the LED produced at each colour, times how much the juice let through, times the channel's curve, added up. The absorbance at "405 nm" is really the absorbance of whatever light reached F1. That is only the same as the true 405 nm value if most of that light really was near 405 nm.

### Why F1 and F2 read too low
Two things work against these channels:
- The white LED makes almost no violet light. Most of its output is at 450 to 600 nm.
- F1 and F2 are the least sensitive channels on the graph. Their peaks are 0.19 and 0.27, against 0.6 to 0.8 for the others.

So F1 gets very little real 405 nm light: 459 counts on water, against 34,754 for FY. The tiny leak of green and yellow light through the F1 filter then becomes a large share of what it counts.

That matters because juice absorbs violet strongly but green much less. The leaked green light passes through the juice easily, so F1 sees more light than it should. More light means a lower absorbance.

The yellow dye shows this. The dye blocks about 97% of 405 nm light, according to the reference. F1 still saw 61% of its light get through, so most of F1's signal must be light from outside its band. F2 has the same problem, less severely.

For interpretation: treat F1 and F2 as unreliable with this LED. Their shape is roughly right, but their absorbance values are too low.

### Why orange and pineapple read too low
The response graph does not explain this one. A filter effect would make some channels wrong and leave others right. Orange and pineapple read about 54 to 79% of the reference on every channel from FZ to F8, from blue through to red. An error that similar across all channels points to the sample, not the sensor.

The most likely cause is pulp scattering the light. Think of shining a torch through frosted glass:
- The lab spectrophotometer has a narrow beam and a detector far away. Light scattered sideways by pulp misses the detector, so it is counted as absorbed. That gives a higher absorbance.
- The sensor sits right behind the cuvette and sees a wide angle. It catches much of the scattered light, so it counts it as transmitted. That gives a lower absorbance.

Clear juices such as blackcurrant and cranberry do not scatter much. That is why they agree with the reference to within about 15% in the middle bands (F2 to F5).

### What this means for the spectra

| Channels | How to treat them |
|---|---|
| F3 to F7, FZ, FY, FXL | Trustworthy for spectral shape. Use them for classification. |
| F1, F2 | Too low because of LED and filter leakage. Dropping them, as the classifier already does, is justified. |
| Orange and pineapple, every channel | The shape is fine, but values are scaled down by scattering. They can still be told apart. Do not compare their absolute absorbance with the lab instrument. |

Framing for the report: the F1 and F2 problem is a light-source and filter limit. The orange and pineapple problem is a difference in optical geometry between the two instruments, not a sensor error.

---

## 14 December 2026 (report figures and project housekeeping)

No new measurements. Work with Claude agents.

### Illustrative band-limitation figures
- `src/plot_illustrative_band_limitations.py` writes `figures/illustrative-source-filter-absorbance.png` and `.pdf`. Every curve is modelled, not measured: a generic white phosphor LED, the AS7343 channels as Gaussians at the datasheet peak and FWHM (DS001046 v6-00), and an illustrative absorbance curve. It shows the band value each channel would report against the true curve, and marks channels with little source light as source-limited.
- `src/plot_illustrative_band_limitations_simple.py` writes a three-channel version, `figures/illustrative-source-filter-absorbance-simple.png` and `.pdf`: F1 with a weak source, F3 with an absorbance edge inside the band (reads low), F5 in a flat region (matches).
- Both scripts refuse to overwrite their outputs unless run with `--overwrite`. Both are described in `src/CLAUDE.md`.

### Report figures
- New folder `ST1-Principles-of-Sensing-Report/figures/as-found/`: unedited copies of the existing figures that could go in the report, renamed by proposed chapter and figure number. `figure-list.md` in the folder gives the source of each file and lists the figures not yet made (optical-path cross-section, water-blank counts per channel, concentration calibration curves, leave-one-run-out confusion matrices).
- Five figures were extracted from stored notebook outputs (`calibration-comparison.ipynb`, cells 20, 22 and 24; `juice_concentration_regression.ipynb`, cell 26; `juice_pipeline_evaluation.ipynb`, cell 20). They exist only as PNG.
- Owen added the AS7343 spectral responsivity plot from the datasheet as figure 2.1 (`fig-2-1-as7343-spectral-responsivity-datasheet.png`, cropped; the first screenshot with its border is kept as `...-with-border.png`). [Gap: datasheet version and figure number, for the caption and citation.]
- Decisions stated by Owen: the grating schematic (2.1 in the first list) is dropped; the simple band-limitation figure may not be included; differences between the old and new device are omitted from the report; the as-found copies are for selection only, and the final figures will be made new.

### Working copy
- Owen stated that from 14 December all current code, figures and data are kept in `C:\Users\ogods\ST1-Principles-of-Sensing-Coursework`, not the OneDrive copy (`Assessed Coursework`). Recorded as a rule in `CLAUDE.md`.
- A file-by-file comparison found the two copies identical apart from: the two plotting scripts above, their outputs and two preview images in `Claude outputs/` (only in OneDrive; copied across unchanged), today's additions to `CLAUDE.md` and `src/CLAUDE.md` (merged; nothing removed), and the log, which was newer in this copy (13 December entry). The OneDrive copy was not changed.
- The log and `photos/` were moved from the project root into `log/`, the layout `CLAUDE.md` expects.
- Six image links in the log that pointed at paths from before the 4 December reorganisation were corrected using `src/spectrometer-data/move-manifest-20261204.csv`. Every link in the log now resolves.

---

## 14 to 15 December 2026 (report figures and classifier evaluation)

No new measurements. Analysis and report work with Claude agents.

### Report figures and tables
- Figure 3.2: `src/make_report_figure_optical_setup.py` labels Owen's OpenSCAD view of `SCAD_designs/juice-spectrometer-optical-box-v13.scad` (screenshot in `ST1-Principles-of-Sensing-Report/figures/as-found/fig-3-2-optical-setup-v13-cutaway.png`). Owen chose the version with parts lettered A to G (LED, tunnels, 4 mm apertures, cuvette, 6 mm sensor window, AS7343 board, support post): `figures/final/fig-3-2-optical-setup-lettered.pdf`. Owen stated that the rod behind the sensor board is the support that holds it in place.
- Bill of materials: `ST1-Principles-of-Sensing-Report/sections/bill-of-materials-table.tex`, from `README.md` section 3, with item, description, quantity and cost per device only (Owen's choice). The rows marked [CHECK] in the README are still unconfirmed.
- Classifier: `src/make_report_figures_classification.py` writes the combined balanced-accuracy table (`sections/classifier-results-table.tex`, `tables/classifier-balanced-accuracy.csv`), decision-tree confusion matrices for shape features and SNV (`figures/final/fig-4-7-confusion-matrices-*.pdf`), the SNV spectra by colour class (`fig-4-8-snv-spectra.pdf`), the shape-feature distributions (`fig-4-8-shape-feature-distributions.pdf`), the misclassified SNV spectra (`fig-4-9-misclassified-spectra-snv.pdf`), and confusion matrices for every model in `figures/reference/`. Its balanced accuracies match `src/juice_pipeline_grouped_evaluation.ipynb`.
- Decisions stated by Owen: the report presents shape features and SNV side by side; logistic regression is removed from all classifier analysis; the wiring diagram goes in the documentation appendix only, with a general description in the main text.

### Classifier results (leave one run out and day transfer)
Generated from `tables/classifier-balanced-accuracy.csv`. Balanced accuracy; chance 0.20 for five juices, 0.33 for three colour classes. The uniform random baseline scores 0.20, 0.18, 0.13, 0.35, 0.29, 0.40 (five juices, then colour classes, in the column order below).

| Features | Model | 5 juices, leave run out | 5 juices, 4-8 → 9 Dec | 5 juices, 9 → 4-8 Dec | 3 classes, leave run out | 3 classes, 4-8 → 9 Dec | 3 classes, 9 → 4-8 Dec |
|---|---|---|---|---|---|---|---|
| shape | Decision tree | 0.78 | 0.72 | 0.50 | 0.98 | 0.97 | 1.00 |
| shape | Linear SVM | 0.58 | 0.56 | 0.50 | 0.99 | 0.84 | 1.00 |
| shape | Random forest | 0.77 | 0.72 | 0.49 | 0.99 | 0.97 | 0.94 |
| SNV | Decision tree | 0.90 | 0.75 | 0.50 | 0.96 | 1.00 | 0.97 |
| SNV | Linear SVM | 0.57 | 0.75 | 0.50 | 0.99 | 1.00 | 0.97 |
| SNV | Random forest | 0.85 | 0.75 | 0.50 | 0.99 | 1.00 | 1.00 |

### Misclassified spectra (SNV, decision tree, leave one run out)
- five juices: batch 0 pineapple (`4-8 Dec pineapple`), 10 of 10 spectra given orange, at 10, 20, 30, 40, 50, 60, 70, 80, 90, 100 %.
- five juices: batch 2 apple (`9 Dec run 15 apple`), 2 of 6 spectra given orange, at 50, 70 %.
- colour classes: batch 0 blackcurrant (`4-8 Dec blackcurrant`), 6 of 10 spectra given yellow-orange, at 10, 20, 30, 40, 50, 60 %.
- Apple `9 Dec run 15 apple` (batch 2): the F6_640 net counts drop between the 35 % and 50 % samples (15835.6 to 14048.6) and stay low; no other band moves. F6_640 absorbance in this run at 50, 70 and 100 % is 0.052, 0.056, 0.063, against 0.007 to 0.019 in the other apple runs at 50 and 70 %. This is the band behind the batch 2 apple outliers in the 12 December entry. [Gap: cause of the F6 step.]
- Batch 0 blackcurrant in the colour-class task: the SNV decision tree splits on FXL_600 first; the run's standardised SNV value at FXL_600 falls with concentration and crosses the split threshold between 60 % and 70 %. With shape features, every model places all 10 spectra of this run in red-purple.

### Random seed (notebook section 11)
`juice_pipeline_grouped_evaluation.ipynb` now repeats leave one run out for seeds 0 to 9 and 42. The linear SVM gives identical predictions for any seed. The decision tree depends on the seed through tie-breaking between equally good splits, and the random forest through its random draws. Generated from the notebook output:

| Task | Features | Model | Seed 42 | Seeds 0 to 9 and 42 | Batch 0 blackcurrant wrong (of 10) |
|---|---|---|---|---|---|
| colour classes | SNV | Decision tree | 0.96 | 0.90 to 0.96 | 6 |
| colour classes | SNV | Random forest | 0.99 | 0.99 | 1 |
| colour classes | shape | Decision tree | 0.98 | 0.97 to 1.00 | 0 |
| colour classes | shape | Random forest | 0.99 | 0.98 to 0.99 | 0 |
| five juices | SNV | Decision tree | 0.90 | 0.79 to 0.92 | 0 to 10 |
| five juices | SNV | Random forest | 0.85 | 0.80 to 0.85 | 10 |
| five juices | shape | Decision tree | 0.78 | 0.78 to 0.79 | 10 |
| five juices | shape | Random forest | 0.77 | 0.76 to 0.77 | 10 |

### Other notebook changes
- Confusion matrices are now plotted after sections 5 and 6 of `juice_pipeline_grouped_evaluation.ipynb`.
- Owen added the peak wavelength (`peak_wavelength_nm`) to the shape features on 14 December. Run as a separate feature set, it did not raise five-juice balanced accuracy and lowered some colour-class scores; Owen dropped it on 15 December. The notebook records this in its first cell.
- Logistic regression is removed from the notebook (noted in its first cell). `juice_pipeline_evaluation.ipynb` is unchanged.

### Blanks per run
- From the blank values stored with each spectrum in `juice-analysis-set-20261212.csv`: 15 of 19 runs used one blank; 4 used two (`4-8 Dec pineapple`, `9 Dec run 08 orange`, `9 Dec run 11 orange`, `9 Dec run 12 pineapple`). 19 distinct blanks were used; 3 were shared by more than one run.
- `raw-readings-20261209-175659.csv` holds eight water blanks between 17:57 and 18:56. The 12 December entry on the apple outliers was corrected (Owen confirmed): the run was blanked at 18:46, not 17:57.

### Python environment
- The `.venv` in this copy of the project is incomplete (numpy, matplotlib, pandas, scipy and pyserial missing) and its paths point to the OneDrive copy. Owen was given commands to rename it and build a new one. [Gap: whether the new `.venv` has been built.]

---

## Next steps
- Write a process to analyse the effect of non-uniform blanking on the results.
- Decide what the result screen displays on the device.
- Remove the breadboard and move everything onto the device. Done 11 December.
- Compile and flash the new sketch and run the new logger on the rig (next week). Done 11 December.
- Run another leak test after the LED has warmed up, given the warm-up effects.
- Try longer integration times. Evaluate a different LED if that is not good enough.
- Iron out obvious problems with the rig before the comparison with the lab spectrophotometer.
- Vary dilution factors and environment to build a database of results for different kinds of juice, to make the detector more robust. Plan a test to gather data on the age of the juice, to see whether an assessment of freshness is possible. Whether to do the age extension is decided later.
- Return the attenuation factor from the sensor data and compare it with a ground truth spectrophotometer in the lab.
- Move everything onto the device with a small screen interface or an app, connected through a port on the box to the Arduino.
- Set up an on-device measurement option using the 0.96 inch OLED display and a button.
- Design a new box to hold the circuitry, once everything works.
- Examine whether the grouped colour classes can be split (blackcurrant from cranberry, orange from pineapple) with further data collection.
- Test whether pulp scatter explains the gap for orange and pineapple: filter or centrifuge the dilutions and measure them again on the device (and on the reference spectrophotometer if available).

---

## Photo index

| Date | Subject | File |
|---|---|---|
| 12 Nov | Soldering header pins | `photos/2026-11-12-soldering-arduino-pins.jpg` |
| 12 Nov | Breadboard wiring | `photos/2026-11-12-breadboard-as7343-arduino.jpg` |
| 12 Nov | MOSFET LED circuit (video) | `photos/2026-11-12-mosfet-led-circuit.mov` |
| 18 Nov | OpenSCAD optical box (v2 source) | `photos/openscad-optical-box-assembly-v2.png` |
| 18 Nov | Bambu Studio prepare view | `photos/bambu-studio-02-box-prepare.png` |
| 18 Nov | Bambu Studio slice preview | `photos/bambu-studio-02-box-preview.png` |
| 18 Nov | Printed parts | [add] |
| 19 Nov | Assembled rig | [add] |
| 19 Nov | First results | [add] |
| 2 Dec | Grove Beginner Kit beside the rig | `photos/2026-12-02-grove-beginner-kit-and-rig.jpg` |
| 11 Dec | Enclosure with AS7343 board and lid plate | `photos/2026-12-11-img6850-enclosure-with-as7343-sensor-and-lid-plate.jpg` |
| 11 Dec | Enclosure front with sensor wiring | `photos/2026-12-11-img6851-enclosure-front-with-sensor-wiring.jpg` |
| 11 Dec | Enclosure with sensor board | `photos/2026-12-11-img6852-enclosure-angled-with-sensor-board.jpg` |
| 11 Dec | Enclosure with lid plate fitted | `photos/2026-12-11-img6853-enclosure-with-lid-plate-fitted.jpg` |
| 11 Dec | Enclosure open back, wiring | `photos/2026-12-11-img6854-enclosure-open-back-wiring.jpg` |
| 11 Dec | LED and resistor soldered | `photos/2026-12-11-img6855-led-and-resistor-soldered.jpg` |
| 11 Dec | LED fitted, push button plate | `photos/2026-12-11-img6856-led-fitted-and-push-button-panel.jpg` |
| 11 Dec | LED fitted in side wall | `photos/2026-12-11-img6857-led-fitted-in-side-wall.jpg` |
| 11 Dec | Panel underside | `photos/2026-12-11-img6858-control-panel-underside-held.jpg` |
| 11 Dec | Panel underside on enclosure | `photos/2026-12-11-img6859-control-panel-underside-on-enclosure.jpg` |
| 11 Dec | Panel side view | `photos/2026-12-11-img6860-control-panel-side-with-standoffs.jpg` |
| 11 Dec | Arduino and panel wiring | `photos/2026-12-11-img6861-nano-and-panel-wiring.jpg` |
| 11 Dec | Panel front, OLED and button | `photos/2026-12-11-img6862-control-panel-front-oled-and-button.jpg` |
| 11 Dec | Arduino Nano 33 BLE Sense Rev2 on USB | `photos/2026-12-11-img6863-nano-33-ble-sense-with-usb.jpg` |
| 11 Dec | Assembled device, sensor port and USB | `photos/2026-12-11-img6864-assembled-sensor-port-and-usb.jpg` |
| 11 Dec | Assembled device, LED side | `photos/2026-12-11-img6865-assembled-led-side.jpg` |
