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

![Session 1 absorbance spectra and net counts](../src/spectrometer-data/spectra-plot-20261119-192355.png)

Session 2:

![Session 2 absorbance spectra and net counts](../src/spectrometer-data/spectra-plot-20261119-193716.png)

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

![Leak test: change in net counts and dark rise by band](../src/spectrometer-data/rig-test-leak-plot-20261204-144715.png)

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

![Warm-up: net counts per band against time](../src/spectrometer-data/rig-test-warmup-plot-20261204-144715.png)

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

![Cuvette reinsertion: each set against the mean, and SD across sets](../src/spectrometer-data/rig-test-reseat-plot-20261204-150843.png)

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

![Absorbance spectra by concentration, 4 December run](../src/spectrometer-data/concentration-plot-20261204-174312.png)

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

---

## Next steps
- Decide what the result screen displays on the device.
- Remove the breadboard and move everything onto the device.
- Compile and flash the new sketch and run the new logger on the rig (next week).
- Run another leak test after the LED has warmed up, given the warm-up effects.
- Try longer integration times. Evaluate a different LED if that is not good enough.
- Iron out obvious problems with the rig before the comparison with the lab spectrophotometer.
- Vary dilution factors and environment to build a database of results for different kinds of juice, to make the detector more robust. Plan a test to gather data on the age of the juice, to see whether an assessment of freshness is possible. Whether to do the age extension is decided later.
- Return the attenuation factor from the sensor data and compare it with a ground truth spectrophotometer in the lab.
- Move everything onto the device with a small screen interface or an app, connected through a port on the box to the Arduino.
- Set up an on-device measurement option using the 0.96 inch OLED display and a button.
- Design a new box to hold the circuitry, once everything works.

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
