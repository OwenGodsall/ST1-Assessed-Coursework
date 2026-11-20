# Juice identification spectral rig: handoff plan

Prepared on 12 November 2026 for an agent with no prior context. Everything the owner and the previous assistant established is recorded here, including mistakes, so that none of it has to be rediscovered.

## 1. How to use this document

- Read sections 3 (working rules) and 12 (open questions) before doing anything.
- Treat sections 6 and 7 as hard-won facts. Treat section 13 as claims that have not been verified, and verify them before relying on them.
- Ask the owner clarifying questions first, and show a plan before executing any task with more than one or two steps. The owner requires this.
- Where this document says "estimate" or "unverified", the figure comes from memory or inference, not a datasheet or a measurement.

## 2. Project goal and scope

**Goal:** identify fruit juices from their spectra using an AS7343 spectral sensor and simple statistical methods (logistic regression, SVM, random forest, PLS-DA). A later goal is to detect age and freshness, possibly with a richer spectrometer.

**Working assumptions (confirm with the owner):**

- Benchtop setup, not portable.
- Liquid samples in 1 cm PMMA cuvettes, measured in transmission: lamp, diffuser, cuvette, sensor.
- "Identification" means juice type first (for example orange against apple against grape). Brand and adulteration are out of scope until the owner says otherwise.
- A laptop runs the Arduino IDE and later a Python logger over USB serial.

**Design principle:** build the sample station once and properly, and make the detector a swappable cassette. The AS7343 comes first. A diffraction-grating spectrometer (candidate: Hamamatsu C12880MA) can dock later, and the data from both can be compared on the same cuvettes.

## 3. Working rules from the owner

### Process

- Ask clarifying questions before any non-trivial task.
- Show the plan before executing anything with more than one or two steps.
- Flag assumptions explicitly before acting on them.
- If a task is underspecified, ask rather than guess.
- Save all outputs into the designated output folder.

### Output style

- Default to detailed outputs, but dense: no filler, no restating the question, no closing summary that repeats what was said.
- Structure long outputs with clear headings and short paragraphs.
- For drafts, give the draft first, then a short note on what was prioritised and which alternatives exist.

### File naming

- All lowercase, dashes instead of spaces, no special characters or punctuation, descriptive names (for example `pre-seed-announcement-v2.md`).

### Communication

- Be direct and specific. Prefer clarity over politeness when necessary.
- Point out flaws and risks in the owner's thinking. Take a position when appropriate. Do not hedge when a clear recommendation is warranted.
- Use British spelling. Write without contractions. Write "auryx" in lowercase, always.
- Avoid generic advice, long-winded or purely academic explanations, repetition, and vague answers with no concrete next step.

### Guardrails (apply to every task, without exception)

- Never delete files, and never overwrite destructively. Never delete without the owner's explicit confirmation.
- Nothing destructive: no irreversible operation on files, folders, data or connected systems without explicit confirmation.
- Nothing external-facing: no emails, posts, publishing or contact with third parties. Drafts only.
- Stay inside the output folder. Do not modify, create or move files outside it.
- If a task appears to need any of the above, stop and ask.

## 4. Current status (12 November 2026)

| Stage | Description | Status |
|---|---|---|
| 1 | AS7343 wired to the Nano and reading all channels | Complete |
| 2 | Toy example: Nano switches a yellow LED through a MOSFET | Complete |
| 3 | Combined lamp and sensor sketch with serial commands | Planned, awaiting the owner's approval. Not written |
| 4 | Python logger | Not started |
| 5 | Rig validation (noise, drift, reseating, linearity) | Not started |
| 6 | First juice pilot | Not started |
| 7 | Ageing pilot | Not started |
| 8 | Detector upgrade decision | Not started |

The real lamp, the enclosure and the cuvette holder do not exist yet. No juice has been measured.

## 5. Hardware inventory

### Owned and confirmed

| Item | Notes |
|---|---|
| Arduino Nano 33 BLE Sense Rev2 | 3.3 V logic only. Micro-USB. Header pins soldered. Sits on the breadboard |
| Pimoroni AS7343 breakout | Pins `2-5V`, `SDA`, `SCL`, `INT`, `GND`. Header soldered. Also has a Qwiic/STEMMA QT connector (`QW/ST`) and two onboard LEDs. I2C address `0x39` |
| Breadboard | Full-size, numbered rows, power rails |
| Jumper wires, multimeter | The meter has continuity, diode mode and DC volts |
| Resistors | 150 Ω, 680 Ω, 1.5 kΩ, 4.7 kΩ (one of each is confirmed) |
| LEDs | One yellow 3 mm LED (working, one lead tarnished). One black LED-shaped part, unidentified (infrared emitter or infrared receiver), unused |
| MOSFET A | Infineon, TO-220, marked `019N06NS`. The line `HAA215` is probably a date or lot code, not the part number |
| MOSFET B | Marked `P6N40D`, probably a Vishay SiHP6N40D. Not suitable (see section 7) |
| Soldering iron, 3D printer | Printer build volume unknown |

### Not confirmed

- Whether the owner has a Raspberry Pi. It was asked and never answered. The current design does not use one.

### Not owned, needed later (section 11)

Constant-current LED driver, high-CRI white LED, logic-level MOSFET, cuvettes, filters, enclosure materials.

## 6. Verified facts

| Fact | Source |
|---|---|
| Nano pins are 3.3 V only. Maximum output current is 15 mA per pin. Maximum external current is 25 mA for the sum of all GPIO currents and the load on the supply | Arduino pinout sheet |
| Header layout with USB at the top. Left edge, from the USB end: D13, 3V3, AREF, A0, A1, A2, A3, A4 (SDA), A5 (SCL), A6, A7, 5V, RST, GND, VIN. Right edge: D12, D11, D10, D9, D8, D7, D6, D5, D4, D3, D2, GND, RST, D1, D0. D3 is the 10th pin on the right edge, opposite A6 | Third-party pinout guide (esp32.co.uk), consistent with Arduino's sheet |
| The onboard RGB LED is `LEDR`, `LEDG`, `LEDB` and switches on when the pin is low | Pinout guide, plus the owner's working sketch |
| The AS7343 reads 18 values over three cycles: 14 spectral channels plus clear (VIS) and flicker (FD). Some values repeat | Adafruit learn guide |
| Integration time is (ATIME + 1) × (ASTEP + 1) × 2.78 µs. The Adafruit example uses gain 64×, ATIME 29, ASTEP 599 | Adafruit documentation |
| With those settings the owner observed a ceiling of 18000 counts, which equals 30 × 600 | Owner observation |
| The Adafruit Arduino library (`Adafruit_AS7343`) works with the owner's Pimoroni board and returns 18 channels | Owner observation |
| The SparkFun library (`SparkFun AS7343`) also works. Its Example 01 prints only four channels (red, green, blue, near-infrared) and showed an unexplained cap of 1000 | Owner observation |
| The toy circuit works as drawn in section 8 | Owner observation |

## 7. Lessons learned and pitfalls

### Wiring and soldering

1. Unsoldered header pins gave no reliable contact, and the first I2C attempts failed. Solder the headers.
2. Never leave loose wire ends near the Nano's `VUSB` pad while powered. It carries 5 V and the board is 3.3 V.
3. Do not connect anything to the Nano's `VIN` pin. It is a power input, not a 3.3 V source. The Pimoroni power pin goes to the Nano's `3V3` pin.
4. A false I2C result is possible: an address that appears in a scan may not be the sensor. Prove it by unplugging the `SDA` wire and rescanning. In this project the scan with `SDA` unplugged found nothing, so the earlier `0x39` was the real sensor.
5. The sensor stopped answering after the `SDA` wire was reseated. Intermittent breadboard contacts are the commonest fault. Press components in firmly and check each wire's row.
6. A multimeter continuity beep proves only that a path exists, not that the connection is clean. Voltage readings are the real test.

### Resistors and current

7. Read resistor bands carefully. Brown, red, black is 12 Ω or 120 Ω (or 1.2 kΩ on a 5-band part), not 150 Ω. 150 Ω is brown, green, brown. When in doubt, measure.
8. A 150 Ω resistor with a yellow LED from a 3.3 V source passes about 9 mA (estimate, assuming a 2 V LED drop). The owner once measured 2.8 V across the 150 Ω, which is about 19 mA, and that was a wiring fault. Keep the LED path well inside the 25 mA total budget, because the sensor draws from the same 3V3 pin.

### MOSFET

9. A MOSFET must turn fully on from the Nano's 3.3 V. Check the datasheet for a maximum gate threshold under about 2.5 V and an on-resistance quoted at a gate voltage of 4.5 V or lower. Neither of the owner's MOSFETs meets this.
   - The `019N06NS` family has a threshold of 2.1 to 3.3 V (typically 2.8 V) and an on-resistance quoted at 10 V. It was proved only at the toy load of about 9 mA.
   - The `P6N40D` (SiHP6N40D) has a threshold of 3 to 5 V and a 1.0 Ω maximum on-resistance at 10 V. It will not switch at 3.3 V.
10. Identify MOSFET legs with the multimeter in diode mode. With the red probe on the source and the black probe on the drain, the body diode reads about 0.4 to 0.9 V. Reversed it reads `OL`. The gate reads `OL` to both. The owner measured 0.5 V.
11. Reversed source and drain legs make the lamp dim but never switch off, because the body diode conducts whatever the gate does. This happened and was fixed. Mark the legs with tape (red-probe leg is the source and goes to ground, black-probe leg is the drain and goes to the LED, the third leg is the gate).
12. Gate network: a 680 Ω resistor between the Nano pin and the gate limits the spike when the gate charges. A 220 Ω resistor would allow a peak near the pin's 15 mA limit. Put the pull-down (4.7 kΩ to ground) on the Nano side of the 680 Ω resistor, not on the gate side. On the gate side, the two resistors form a divider and the gate would see only about 2.9 V.
13. The metal tab of a TO-220 MOSFET is connected to the drain. On the real lamp it sits at the lamp's supply voltage. Keep it insulated.
14. Do not use PWM to dim the lamp. It aliases against the sensor's integration cycle.
15. With the MOSFET off, the drain reads neither 0 V nor 3.3 V on a meter. The meter itself completes a path through the LED, so expect roughly 1.5 to 2 V (estimate). Judge the switch by the on reading, which should be well under 0.1 V.

### Sensor and optics

16. The Pimoroni breakout has two onboard LEDs. The SparkFun example flashes them for each reading. They add stray light, so they must be kept off during real measurements. Whether they can be controlled in the Adafruit library is not verified.
17. A reading pinned at 18000 is clipped. Treat it as invalid, flag it, and lower the gain or the light.
18. Any recording indicator must sit outside the light-tight enclosure, or be shielded.

## 8. Target architecture

### Electronics

```
laptop (Python: logging, metadata, analysis)
   | USB serial
Nano 33 BLE Sense Rev2 -- I2C --> AS7343
   | D3 (lamp enable)
   v
logic-level MOSFET --> lamp / driver <-- separate lamp supply
(common ground is the only link between the two supplies)
```

The Nano does the timing-critical work (switch the lamp, wait, read the sensor, report). The laptop holds the metadata (juice, carton, cuvette, notes) and writes the CSV.

### Current pin map

| Nano pin | Connection |
|---|---|
| `3V3` | AS7343 power pin (`2-5V` on the Pimoroni board). In the toy circuit also the LED supply through 150 Ω |
| `GND` | AS7343 `GND`, MOSFET source, pull-down resistor |
| `A4` | AS7343 `SDA` |
| `A5` | AS7343 `SCL` |
| `D3` | Node: 4.7 kΩ to `GND`, and 680 Ω to the MOSFET gate |
| `LEDR` (onboard) | Recording indicator for now |
| AS7343 `INT` | Not connected |

### Toy circuit as built

- `3V3` to 150 Ω to the yellow LED's long leg. The LED's short leg to the MOSFET drain. The MOSFET source to `GND`.
- `D3` to a node. From the node, 4.7 kΩ to `GND`, and 680 Ω to the gate.

### Optical layout (to build)

```
[lamp] -> [diffuser] -> [cuvette holder] -> [interface plate] -> [detector bay]
                                                   |                 |- cassette A: AS7343 (now)
                                                   |                 |- cassette B: grating (later)
```

- **Fixed:** lamp, driver and diffuser; a keyed 1 cm cuvette holder; beam height and axis; a light-tight shell with baffles; the dark, blank and temperature routine.
- **Swappable:** the detector cassette, aperture or slit plate, detector electronics and firmware, acquisition script.
- **Interface:** match the beam height to the cuvette's light-path height (8.5 mm and 15 mm are common, so measure the actual cuvettes with calipers). Use two dowel pins for registration and a felt or foam gasket for light sealing. Use a replaceable interface plate with a 3 to 5 mm aperture for the AS7343. Leave a straight, light-tight bay of 120 to 150 mm so that a grating cassette fits later.
- **Material:** matte black PETG (not PLA, which softens near the lamp), lined with matte black paint or flocked paper. Use stepped joints, not flat butt joints, to stop light leaks. Leave clearance for cuvettes and test-print the fit first, because printer tolerance is around ±0.2 mm.
- **Lamp:** a high-CRI white LED (3 to 5 W, CRI 90 or above), a constant-current driver run at about half its rated current, a heatsink and an opal acrylic diffuser. Cool-white LEDs alone are a poor choice because of the dip near 480 nm and weak output above 700 nm. Warm-up and drift must be logged. A tungsten-halogen source is the later swap if near-infrared matters, and it would force data collection to be repeated.
- **Sample handling:** one fixed policy for pulp (filter through 0.45 µm, or centrifuge, or dilute by mass), applied to every sample. One lot of cuvettes.

## 9. Staged plan with pass conditions

### Stage 1: sensor alive (complete)

Wire `3V3`, `GND`, `A4` to `SDA`, `A5` to `SCL`. Run an I2C scanner and read all channels with the Adafruit library.
**Pass:** the scanner finds `0x39`, readings fall when the sensor is covered and rise under a torch, and no channel saturates unintentionally.

### Stage 2: lamp switching toy example (complete)

The circuit in section 8. **Pass:** the LED switches fully on and fully off on command; with the lamp off, the voltage across the 150 Ω is about 0 V; with it on, about 1.3 V; the MOSFET drain reads under about 0.1 V when on.

### Stage 3: combined lamp and sensor sketch (next, needs approval)

Plan, not yet approved or written:

| Command (Serial Monitor, 115200 baud, newline ending) | Action |
|---|---|
| `dark` | Lamp off, wait, take 20 readings labelled `dark` |
| `lamp` | Lamp on, wait for the settle time, take 20 readings labelled `lamp`, then lamp off |
| `on`, `off` | Manual lamp control (already exists as `lamp-on-off-serial-test.ino`) |

- One CSV line per reading: label, gain, ATIME, ASTEP, saturation flag, all 18 channels. The settings appear in every row.
- Settings: gain 64×, ATIME 29, ASTEP 599 (ceiling 18000, about 50 ms per cycle, so roughly 150 ms for the three cycles of one full read, plus overhead, which is an estimate).
- A settle time constant at the top (about 100 ms for the yellow LED; the real lamp needs a longer value found in stage 5).
- The onboard red LED is on only while readings are being taken.
- The lamp is off at start-up and after every command.
- A saturation flag is set if any channel sits at the ceiling.
- Use `lampOn()`, `lampOff()`, `indicatorOn()` and `indicatorOff()` wrappers so that polarity lives in one place.

**Test:** place the yellow LED 2 to 3 cm from the sensor window, aimed at it, with room light blocked. **Pass:** the green to orange channels read well above the dark values (expected from the LED colour, not yet observed). Also watch channels far from the LED's colour. If they shift when the LED switches, the lamp current is disturbing the sensor's supply through the shared 3V3 pin. That is the reason the real lamp needs its own supply.

### Stage 4: Python logger

- `pyserial` sends the stage 3 commands and writes the CSV.
- It prompts for or reads metadata per run: session ID, juice type, brand, carton or batch ID, cuvette ID, replicate, date and time, and operator notes.
- It writes only inside the output folder, never overwrites an existing file, and appends a timestamp to the name.
- It records the temperature when a sensor is added (a TMP117 or MCP9808 on I2C, or a probe in the sample).

**Pass:** a full dark, blank, sample run executes from one script with no manual steps, and the CSV loads cleanly in pandas.

### Stage 5: rig validation (before any juice)

1. **Noise:** 100 readings of a blank. Target a coefficient of variation under about 1% per channel (a judgement, not a standard).
2. **Lamp drift:** lamp on for 60 minutes, one blank reading every 30 seconds. This sets the warm-up time.
3. **Reseating repeatability:** remove and reinsert the same cuvette 20 times. This usually shows the largest error.
4. **Linearity:** a food-dye dilution series. Absorbance against concentration should be roughly linear at the dye's peak channel. If not, look for stray light or saturation.

Set the gain and integration time so that the strongest channel in the blank sits at roughly half to three-quarters of the ceiling (a judgement), and keep the settings identical for the whole dataset.

### Stage 6: first juice pilot

- Three or four visibly different juices, several cartons each.
- Per session: dark, then lamp warm-up, then blank (distilled water), then samples with a blank every few samples, then a final blank to bound drift.
- Compute transmittance or absorbance against the nearest blank. Never use raw counts across days.
- For each sample take 20 to 50 readings, discard the first few, and average. Refill and re-measure the cuvette several times to capture handling variance.
- Split train and test data by carton or batch, never by reading. Random splits across readings from one carton give wildly optimistic accuracy.
- Models: logistic regression, SVM, random forest, PLS-DA. Do not use deep learning on about 12 independent features.

### Stage 7: ageing pilot (only after stage 6)

First define "age" with the owner: time since pressing, time since opening, or remaining shelf life. Use a longitudinal design: split one carton into sealed aliquots, store them under different conditions (for example 4 °C and 25 °C, sealed and opened), and measure each aliquot at fixed intervals over one to three weeks, repeating on several cartons. Model the change within each aliquot, not the absolute spectrum. Add a pH meter and a Brix refractometer as ground truth. Controls: lamp drift (blank every session), sedimentation (mix consistently), temperature (log it), and oxygen exposure (one aliquot per time point).

**Decision rule from the pilot:**

- Clear, monotonic drift in a few channels: the signal is in the visible range, so higher resolution may help.
- No drift while pH and Brix change: the signal is outside the range (ultraviolet or shortwave near-infrared), so spend on coverage, not resolution.
- Drift hidden by noise: fix handling and optics first.

### Stage 8: detector upgrade (only if the pilot justifies it)

- **Hamamatsu C12880MA:** 340 to 850 nm, resolution 15 nm maximum. Prices seen on 10 November 2026: £203.29 ex VAT at RS UK, £384.72 ex VAT at Farnell UK, so compare before buying. It needs a microcontroller or ADC readout (it is an analogue-output module, not I2C, from memory), or Hamamatsu's evaluation circuit C13016 (price not checked). Budget roughly £300 to £500 all-in, plus firmware effort.
- **Ocean Optics Flame-CHEM:** integrated source and cuvette holder, quote only. Overkill unless there is a funded lab need.
- **AS7265x:** not recommended. It is the same class of low-resolution sensor.
- Shortwave near-infrared options (for example a 970 to 1700 nm Flame-NIR+) cost more again.

## 10. Data and modelling plan

### CSV schema (proposed)

`timestamp`, `session_id`, `label` (dark, blank, sample), `juice_type`, `brand`, `carton_id`, `cuvette_id`, `replicate`, `lamp_state`, `gain`, `atime`, `astep`, `saturated`, `temperature_c`, then 18 channel columns.

### Principles

- Record the settings in every row.
- Keep dark, blank and lamp state with the data, so that every row can be reconstructed.
- Flag clipped channels (at the ceiling) and exclude them from models.
- Report accuracy on held-out cartons only.

## 11. Parts still to acquire

| Item | Reason | Notes |
|---|---|---|
| Logic-level MOSFET, TO-220 | Real lamp switch | Candidates from memory, not checked: IRLZ44N, IRLB8721, IRL540N. Confirm the maximum gate threshold under about 2.5 V and the on-resistance at 4.5 V in the datasheet. Estimated £1 to £2 |
| High-CRI white LED, 3 to 5 W | Lamp | CRI 90 or above, 3000 to 4000 K |
| Constant-current LED driver and supply | Lamp stability | Matched to the LED. The MOSFET position depends on the driver type, which is an open design item |
| Heatsink, thermal paste | LED temperature drift | |
| Opal acrylic, 2 to 3 mm | Diffuser | |
| 1 cm PMMA cuvettes, one lot | Samples | |
| 0.45 µm syringe filters, syringes, pipettes, scales to 0.01 g | Sample handling | |
| Matte black PETG, paint or flocking, foam gasket, M3 hardware, 3 mm rods | Enclosure | |
| Digital calipers | Measure cuvettes | |
| Temperature sensor (TMP117 or similar) | Sample temperature | Add before the ageing work |
| pH meter, Brix refractometer | Ageing ground truth | Stage 7 only |

Do not buy yet: a grating spectrometer, ADC or microcontroller, quartz cuvettes.

## 12. Open questions to ask the owner first

1. Which AS7343 library should the sketches target? (Adafruit worked with 18 channels and an 18000 ceiling. Confirm.)
2. Do you approve the stage 3 plan in section 9?
3. Does "identification" mean juice type only? How many juice classes, and clear or pulpy?
4. What does "age" mean for stage 7?
5. What is the budget for the lamp, optics and enclosure?
6. What is the printer's build volume? Is there a Raspberry Pi, and which model?
7. Which supply voltage is available for the lamp (5 V or 12 V adapter)?
8. Should the indicator be an external LED outside the enclosure?

## 13. Unverified claims register

Do not repeat these as facts without checking.

- That `019N06NS` is exactly Infineon's IPP019N06NF2S in TO-220. The marking matched a related surface-mount part, and the threshold and on-resistance figures came from that listing.
- That `HAA215` is a date or lot code.
- That `P6N40D` is a Vishay SiHP6N40D. The datasheet figures are for that part.
- The yellow LED forward voltage of about 2 V, and every current derived from it.
- The drain off-state reading of about 1.5 to 2 V.
- The sensor's own current draw on the 3V3 rail.
- Whether the Pimoroni board's onboard LEDs can be switched off through the Adafruit library.
- Why the SparkFun example showed a 1000 cap, while the Adafruit settings give 18000.
- The probable identity of the black LED-shaped part.
- The C12880MA readout details, the C13016 price and the prices of the suggested logic-level MOSFETs.
- The suggested noise target (about 1% coefficient of variation) and the headroom target (half to three-quarters of full scale).

## 14. Files produced so far

All files are in the output folder.

- `lamp-on-off-test.ino`: blinks the lamp and the onboard red LED on a one-second timer, using `lampOn()` style wrappers.
- `lamp-on-off-serial-test.ino`: holds the lamp off until `on` or `off` is typed in the Serial Monitor.
- `juice-spectrometer-agent-handoff-plan.md`: this document.

Upload sketches through the Arduino IDE (board: Nano 33 BLE, Arduino Mbed OS Nano Boards package). The IDE will ask to put a lone `.ino` file in a folder of the same name, which is expected.
