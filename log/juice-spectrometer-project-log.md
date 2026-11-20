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

## Next steps
- Remove the breadboard and move everything onto the device.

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
