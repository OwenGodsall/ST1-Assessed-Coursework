# Juice spectrophotometer (AS7343, Arduino Nano 33 BLE)

<!--
SKELETON, 12 December 2026. Every [TODO] marks content still to write.
Notes in HTML comments are for the author and should be deleted before release.
Structure follows the documentation list in section 4 of the coursework brief
(BOM, design files and tools, assembly, wiring, firmware/software, calibration,
operating instructions, troubleshooting, licence), plus data collection and analysis.
Write for an engineer who cannot contact the author.

Decisions to settle before filling in:
1. Final pipeline: which sketch(es) and which Python scripts survive the clean-up.
   Everything below names roles, not current file names, where the code may change.
2. User-facing mode: on-device classification (button + OLED) only, or also
   concentration on the device? The brief requires a clear response for a
   non-technical user AND data logging; say how both are met.
3. Mechanical release: v13 body + v15 panel/under-plate hybrid. Export one
   clean, numbered STL set and one SCAD source that reproduces it.
4. Whether the age extension is documented here or only in the report.
5. Repository host and timestamped release (for example GitHub + Zenodo DOI).
-->

[TODO: one photo of the finished device, front three-quarter view, cuvette and OLED visible]

[TODO: one-paragraph summary: what it measures, how (12-band transmission through a 1 cm cuvette), what it outputs (juice type, concentration [and age]), total cost, build time.]

| | |
|---|---|
| Status | [TODO: version tag, date] |
| Report | [TODO: link to report PDF] |
| Repository | [TODO: permanent, timestamped link] |
| Licences | Hardware: [TODO]. Software: [TODO]. Documentation: [TODO]. See [Licence](#17-licence). |

---

## Contents

1. [How it works](#1-how-it-works)
2. [Repository layout](#2-repository-layout)
3. [Bill of materials](#3-bill-of-materials)
4. [Tools and consumables](#4-tools-and-consumables)
5. [3D-printed parts](#5-3d-printed-parts)
6. [Electronics and wiring](#6-electronics-and-wiring)
7. [Assembly](#7-assembly)
8. [Firmware](#8-firmware)
9. [Computer software](#9-computer-software)
10. [Calibration](#10-calibration)
11. [Data collection protocol](#11-data-collection-protocol)
12. [Analysis and model training](#12-analysis-and-model-training)
13. [Operating instructions (non-technical user)](#13-operating-instructions-non-technical-user)
14. [Troubleshooting](#14-troubleshooting)
15. [Safety](#15-safety)
16. [Known limitations](#16-known-limitations)
17. [Licence](#17-licence)
18. [Acknowledgements and citation](#18-acknowledgements-and-citation)

---

## 1. How it works

<!-- Short. The scientific justification lives in the report; this section only
needs enough for a builder to understand what each step of calibration does. -->

- Light path: white LED, 1 cm cuvette, AS7343 sensor, in a line inside a light-tight printed box. [TODO: diagram of the optical path with distances]
- Each measurement: dark read (LED off), lit read (LED on), net = lit - dark, per band.
- Absorbance per band: A = -log10(net sample / net blank), against a water blank.
- Bands used: [TODO: final list. Currently 12 bands, F1_405 to NIR_855; classifier drops F1_405 and F2_425.]
- Fixed sensor settings: [TODO: confirm gain 256x, integration 4x, and the ATIME/ASTEP values behind "4x".]
- Classification: [TODO: final model and features, in one line each.]
- Concentration: [TODO: final model in one line.]
- Age (extension): [TODO or remove.]

## 2. Repository layout

<!-- Write this last, after the clean-up. Keep only files a replicator needs.
Superseded STL versions, agent notes and the venv do not belong in the release. -->

```
[TODO: final tree, for example]
hardware/
  cad/            OpenSCAD source
  stl/            print-ready parts, numbered in print order
  wiring/         wiring diagram (PNG + source)
firmware/
  <device sketch>/        the sketch the user runs
  <serial sketch>/        the sketch used for data collection, if kept separate
software/
  requirements.txt
  <logger>.py
  <analysis / training>.py or .ipynb
  <export model to firmware>.py
data/
  example/        one small example session for testing the pipeline
docs/
  images/         assembly photos referenced below
LICENSE files
```

## 3. Bill of materials

<!-- Drafted by Claude on 12 December 2026 from the purchase order (PO REQUEST FORM ojg30 7-12-26.xlsx),
the sketches, the SCAD source, the print notes, the project log and the 11 December photos.
Prices are retail list prices found on 12 December 2026, including VAT, unless marked "PO" (from the
purchase order) or "est." (estimate). Owen to check every row marked [CHECK]. -->

Prices are in GBP including VAT. "Per device" is the cost of what one device uses; packs are shared out.

| # | Item | Specification | Qty | Supplier | Part number | Pack price (£) | Per device (£) | Budget | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Microcontroller | Arduino Nano 33 BLE Sense Rev2, 3.3 V logic, micro-USB | 1 | RS Components | RS 268-6960 / Arduino ABX00069 | 40.50 | 40.50 | No (own board, allowed by brief) [CHECK] | Any Nano 33 BLE works; the Sense sensors are not used |
| 2 | Spectral sensor | Pimoroni AS7343 14-channel breakout, I2C 0x39, 19 x 20 mm | 1 | The Pi Hut | Pimoroni PIM707 | 18.90 | 18.90 | [CHECK: bought from budget or supplied?] | Supplied with straight and right-angle 5-pin headers |
| 3 | Display | 0.96 in OLED, 128 x 64, SSD1306, I2C 0x3C, 4-pin header | 1 | The Pi Hut | 105629 | 4.00 (PO) | 4.00 | Yes | 3.33 ex VAT on the PO |
| 4 | Push button | 12 mm square tactile switch, 10 pack | 1 | The Pi Hut | 104256 | 1.90 (PO) | 0.19 | Yes | 1.58 ex VAT on the PO |
| 5 | LED | White, 10 mm, diffused, about 3.3 V forward voltage | 1 | The Pi Hut (equivalent) | Adafruit ADA846 (25 pack) | 7.70 | 0.31 | [CHECK: source of the LED used] | Project log: no part number recorded for the LED used. The SCAD design assumes 10 mm body, 11 mm flange, 14 mm long |
| 6 | Resistor | 150 ohm, 0.25 W, through-hole | 1 | Makerspace stock | - | - | 0.02 (est.) | [CHECK] | LED current about 4 mA (project log) |
| 7 | Jumper wires | Female/female, 150 mm, 28 AWG, 40 pack | about 15 | The Pi Hut (equivalent) | Premium F/F 40 x 6 in | 3.40 | 1.27 | [CHECK] | Cut and spliced to make the harness; one socket end on each Nano, sensor and OLED pin |
| 8 | Filament | PLA, 1.75 mm (Bambu Lab PLA Basic); black for the optical body, white panel used on the built device | at most 190 g | 3DJake (equivalent) | Bambu Lab PLA Basic refill, 1 kg | 22.00 | 4.18 (upper bound) | [CHECK] | 190 g is the solid volume of the seven parts x 1.24 g/cm3; the slicer weight will be lower. Replace with the Bambu Studio estimate |
| 9 | Screws, caps | M3 x 10, socket cap | 8 | Makerspace stock | - | - | 0.40 (est.) | [CHECK] | LED and sensor caps (print notes v10/v11) |
| 10 | Screws, panel and under-plate | M3 x 12, pan or socket cap | 6 | Makerspace stock | - | - | 0.30 (est.) | [CHECK] | 4 panel to box, 2 under-plate through panel (print notes v15) |
| 11 | Nuts | M3 hex | 2 | Makerspace stock | - | - | 0.10 (est.) | [CHECK] | Under-plate screws |
| 12 | Consumables | Solder, heat-shrink tubing, 1 mm foam pad behind the sensor | - | Makerspace stock | - | - | 0.50 (est.) | [CHECK] | Foam pad seen in photo img6851 |
| 13 | USB cable | USB-A to micro-B, data-capable | 1 | Own | - | - | - | No | A charge-only cable powers the board but gives no serial port |
| 14 | Cuvettes | 10 mm path, 12 x 12 mm outer, about 45 mm tall | as needed | Course supply | [CHECK] | - | - | No (excluded by brief) | |
| | Delivery | The Pi Hut order of 7 December 2026 | | | | 3.99 ex VAT (PO) | | Yes | |

| Total | £ |
|---|---|
| One device, components only, excluding the Nano | 30.17 |
| One device including the Nano | 70.67 |
| Charged to the £75 budget so far (PO, ex VAT, including delivery) | 8.90 [CHECK: add any other orders or stores charges] |

[TODO: confirm rows 2, 5 to 12 and 14; add any stores charges; decide whether to quote prices ex or inc VAT throughout (the PO uses ex VAT).]

## 4. Tools and consumables

<!-- Brief requires a list of tools. -->

- 3D printer: [TODO: model used, minimum bed size, nozzle]
- Slicer: [TODO: name and version]
- Soldering iron and solder: [TODO]
- Screwdrivers: [TODO: sizes]
- Wire strippers, side cutters, multimeter
- For sample preparation: [TODO: pipettes or measuring cylinders and their resolution, beakers, distilled water, scales if used]
- Computer: [TODO: OS tested on; USB port]

## 5. 3D-printed parts

<!-- One clean set only. Currently: v13 body/caps/lid/shim + v15 panel and under-plate.
Merge the print notes from optical-box-print-parts-v13 and -v15 into this table. -->

| # | File | Purpose | Orientation | Supports | Approx. time | Notes |
|---|---|---|---|---|---|---|
| 0 | fit coupon | check tolerance before anything else | | | | [TODO: how to read the result and which SCAD parameter to change] |
| 1 | box | optical body, cuvette well | | | | |
| 2 | LED cap | | | | | |
| 3 | sensor cap | | | | | |
| 4 | panel | OLED and button | top face down | | | at least 3 top layers, 100 % infill round button |
| 5 | under-plate | clamps OLED and button | flat, supports up | | | |
| 6 | lid | cuvette well cover | | | | |
| 7 | shim | [TODO: purpose] | | | | |

- Print settings: [TODO: material, layer height, walls, infill, temperature]
- Editing the design: [TODO: OpenSCAD version; list the key parameters (tolerance, beam height, board dimensions) and what each controls]
- Post-processing: [TODO: support removal, any drilling, light sealing of seams and cable exits]
- [TODO: dimensioned drawing or annotated render of the assembly]

## 6. Electronics and wiring

![Wiring diagram](hardware/wiring/juice-spectrometer-wiring-diagram.png)

Source: `hardware/wiring/juice-spectrometer-wiring-diagram.svg` (editable). Pins are taken from the sketches (`LED_PIN = 7`, `BUTTON_PIN = 6`, `OLED_ADDR = 0x3C`, default `Wire` bus). The colours in the diagram are a key, not the wire colours in the device.

| From | To (Nano 33 BLE pin) | Notes |
|---|---|---|
| AS7343 2-6V | 3V3 | Spliced with OLED VCC |
| AS7343 SDA | A4 (SDA) | Shared I2C bus with the OLED |
| AS7343 SCL | A5 (SCL) | Shared I2C bus with the OLED |
| AS7343 INT | not connected | |
| AS7343 GND | GND | Spliced with OLED GND |
| OLED VCC | 3V3 | Check the pin order printed on your module: it varies between makers |
| OLED GND | GND | |
| OLED SCL | A5 (SCL) | |
| OLED SDA | A4 (SDA) | |
| Button, one leg | D6 | Internal pull-up; reads LOW when pressed. Use two diagonally opposite legs |
| Button, opposite leg | GND | |
| D7 | 150 ohm resistor, then LED anode (long leg) | The resistor may go on either leg |
| LED cathode (short leg, flat side) | GND | |
| USB | computer or USB supply | Power and serial at 115200 baud |

- The Nano 33 BLE is a 3.3 V board. Its I/O pins are not 5 V tolerant, and the 5V pin is not used.
- Both Nano GND pins are the same net. The device uses [CHECK: one or both].
- The AS7343 Qw/ST socket is not used: the board sits in a pocket that has no room for a cable at that side.
- [TODO: wire gauge, lengths and routing: sensor wires leave through the hole behind the sensor cavity; LED legs run in the groove under the LED cap into the electronics housing (SCAD v11 notes).]
- [TODO: confirm the LED current by measurement (voltage across the 150 ohm resistor / 150), and check it against the Nano pin current limit in the Arduino datasheet.]

## 7. Assembly

<!-- Step-by-step with a photo per step. log/photos/2026-12-11-img6850 to img6865
cover most steps; rename and reorder them into docs/images. -->

1. Print and check the fit coupon. [TODO]
2. Print the remaining parts. [TODO]
3. Solder headers to the AS7343 and the Nano. [TODO: photo]
4. Solder the LED and resistor; fit the LED in the side wall / LED cap. [TODO: photo 6855, 6857]
5. Fit the AS7343 in the sensor cap, aligned to the aperture. [TODO: photo 6850 to 6852; how to check alignment]
6. Fit the OLED and button into the panel; clamp with the under-plate (2 x M3 x 12 with nuts). [TODO: photo 6858 to 6862]
7. Wire everything to the Nano per section 6. [TODO: photo 6854, 6861]
8. Screw the panel to the box (4 x M3 x 12). [TODO]
9. Seal light leaks. [TODO: where, with what]
10. Functional check: power up, confirm OLED shows [TODO], confirm I2C scan finds both devices. [TODO]

## 8. Firmware

- Arduino IDE version: [TODO]
- Board package: [TODO: "Arduino Mbed OS Nano Boards", version]
- Libraries (name, version): [TODO: Adafruit AS7343, Adafruit SSD1306, Adafruit GFX, others]
- Sketches in the release and when to use each:
  - [TODO: device sketch: button + OLED, on-device result]
  - [TODO: serial sketch for logging from a computer, with its command list, if kept]
- Flashing steps: [TODO: select board, port, upload; expected first screen]
- Fixed settings in firmware: [TODO: gain, integration, LED behaviour (currently always on, off only during dark reads), repeats, weak and saturation thresholds]
- Updating the on-device model: [TODO: run the export script, which regenerates the model header; re-flash]

## 9. Computer software

- Python version: [TODO: 3.13 tested]
- Setup:
  ```
  [TODO: python -m venv .venv
         .venv\Scripts\activate    (Windows)   /   source .venv/bin/activate
         pip install -r requirements.txt]
  ```
- `requirements.txt`: [TODO: pin the packages the final pipeline actually imports]
- Finding the serial port: [TODO; note that the Arduino IDE serial monitor must be closed]
- Scripts in the release: [TODO: one line each, with the command to run it]
- Tests: [TODO: if kept, the command and that they need no hardware]

## 10. Calibration

<!-- Brief requires a calibration procedure. Separate "every session" steps from
"once per build" steps. Pull thresholds and timings from the rig tests and log. -->

### Once per build

- Light-leak check: [TODO: procedure, pass criterion]
- LED warm-up time: [TODO: procedure, measured value to use]
- Usable bands: [TODO: blank net counts per band; bands below [TODO] counts are dropped]
- Cuvette reinsertion repeatability: [TODO: procedure, acceptance level]
- Check against a reference spectrophotometer: [TODO: dye samples, how to compare, expected agreement]
- Training the classifier and concentration models for this build: [TODO: why a new build needs its own training data, minimum data set]

### Every session

1. Power on and wait [TODO] minutes for the LED to settle.
2. Clean cuvette, fill with [TODO: distilled] water, wipe the faces, insert in a fixed orientation [TODO: which face towards the LED].
3. Take the blank. [TODO: button action or command]
4. Re-blank every [TODO] samples or [TODO] minutes, and at the end of the session.

## 11. Data collection protocol

<!-- Enough for someone to regenerate a comparable training set. -->

- Juices: [TODO: products, brands, where bought, storage, opened dates]
- Sample preparation: [TODO: dilution method, volumes, concentration steps, pulp handling, mixing before filling]
- Measurement order and repeats: 5 reads per blank or sample, all kept, since 14 December 2026; every dataset before that took 6 and discarded the first. [TODO: order of concentrations; repeats per run; batches]
- What a "run" is and why evaluation is by run, not by spectrum: [TODO]
- Output files and naming: [TODO]
- CSV schema: [TODO: final column list for raw and results files]
- Age extension (if kept): [TODO: storage conditions, time points, what was measured]

## 12. Analysis and model training

- Reproducing the report figures and tables: [TODO: one command or notebook, inputs, outputs]
- Classifier: [TODO: features, model, evaluation (leave one run out), headline result with link to report]
- Concentration: [TODO: model, evaluation, headline result]
- Exporting the model to the device: [TODO]
- Example data: [TODO: small example set so the pipeline can be tested without a rig]

## 13. Operating instructions (non-technical user)

<!-- Plain language, no jargon, one action per step. Consider a one-page printable
version with screen pictures. Describe exactly what the OLED shows at each step. -->

1. Plug the device into [TODO: USB power / laptop]. Wait until the screen shows [TODO].
2. Fill a clean cuvette with water to the [TODO] line. Wipe the outside.
3. Put it in the slot, [TODO: orientation mark] facing [TODO]. Close the lid.
4. [TODO: button action] to take the blank. Screen shows [TODO].
5. Empty, rinse with the juice, fill with juice [TODO: diluted how?]. Close the lid.
6. [TODO: button action] to measure. Screen shows [TODO: juice name, confidence, concentration].
7. Where the results are saved: [TODO]
8. When finished: [TODO: unplug, rinse cuvette, wipe any spills]

- Button actions summary: [TODO: tap / hold durations and what each does]
- What the result means and when not to trust it: [TODO: e.g. low-confidence message]

## 14. Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| Screen blank on power-up | [TODO] | [TODO] |
| "Sensor not found" / I2C scan empty | [TODO] | [TODO] |
| Serial port busy | Arduino IDE serial monitor open | Close it |
| Band flagged weak | [TODO] | [TODO] |
| Band flagged saturated | [TODO] | [TODO] |
| Absorbance negative or drifting | [TODO: LED not warmed up, stale blank, light leak, cuvette orientation] | [TODO] |
| Results change after reseating | [TODO] | [TODO] |
| Wrong juice reported | [TODO] | [TODO] |
| [TODO: add from problems met during the build] | | |

## 15. Safety

- Liquids: [TODO: how the design keeps liquid away from electronics; what to do after a spill]
- Electrical: [TODO: USB power only; LED current within pin limit]
- Optical: [TODO: if relevant]
- Food samples: [TODO: not for consumption after measurement; hygiene]

## 16. Known limitations

<!-- Short list linking to the report's evaluation. A replicator needs to know these
before relying on the device. -->

- [TODO]

## 17. Licence

<!-- Brief asks for an open hardware licence for the design and an open-source licence
for the code. Common choices: CERN-OHL-S-2.0 or CERN-OHL-P-2.0 (hardware),
MIT or GPL-3.0 (code), CC BY 4.0 (documentation). Check any constraint from the
university or from third-party library licences before choosing. -->

- Hardware design files: [TODO]
- Firmware and software: [TODO]
- Documentation and images: [TODO]
- Third-party libraries and their licences: [TODO]

## 18. Acknowledgements and citation

- [TODO: course, supervisors, makerspace, reference spectrophotometer access]
- How to cite: [TODO: repository DOI]
