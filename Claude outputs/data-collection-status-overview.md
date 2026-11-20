# Juice spectral rig: data collection status and interpretation

Prepared on 20 November 2026 as input for a project-planning discussion. Read alongside `juice-spectrometer-agent-handoff-plan.md` (background, working rules, hardware, staged plan). Where this document and the handoff plan disagree, this document is newer: the rig has moved on from the handoff plan's stage 3 design.

## 1. Where the project stands

| Item | Status |
|---|---|
| Sensor and LED rig | Working. Sample in a 1 cm cuvette between a 4 mA LED and the Pimoroni AS7343 |
| Arduino sketch | `sketches/manual_read/manual_read.ino`. Single-character serial commands; `r` returns a dark, lit and net reading for 8 bands (F1 405 nm to F8 745 nm) |
| Python logger | `src/spectrometer_logger.py`. Interactive: `blank`, `sample <label>`, gain control. Writes raw and absorbance CSVs |
| Plotting | `src/plot_spectra.py`. Absorbance spectra and net counts from one session's absorbance CSV |
| Data collected | Two sessions on 19 November 2026, each with one water blank and four juices (apple, blackcurrant, pineapple, orange), one cuvette fill per juice |
| Handoff plan stages | Stages 3 and 4 done in a revised form. Stage 5 (rig validation) not done. Stage 6 (juice pilot) started informally, without replicates |

## 2. Measurement method as implemented

- **Sketch:** each `r` command takes a dark reading (LED off), then a lit reading (LED on), with 200 ms settle time. Net = lit − dark per band.
- **Sketch flags:** `weak` if net < 50 counts, `saturated` if lit ≥ 65000.
- **Sketch settings:** integration time is fixed at ATIME 100, ASTEP 999 (about 280 ms per cycle). Gain is 64×, 128× or 256×; all data so far is at 256×, the maximum.
- **Repeats:** the logger takes six measurements per blank or sample and discards the first as warm-up, so five are kept. It reports the per-band mean and sample standard deviation of net.
- **Absorbance:** A = −log10(mean net sample / mean net blank). The uncertainty is propagated from the two standard deviations.
- **Exclusions:** a band is excluded (`nan`) if any kept repeat in the blank or the sample was flagged.
- **Sample handling:** no pulp policy yet. Juices went in neat; no filtering, centrifuging or dilution.

## 3. Where to find results

All paths are relative to the project folder.

| File | Contents |
|---|---|
| `src/spectrometer-data/raw-readings-20261119-174523.csv` | Session 1: every reading (dark, lit, net, flag) per band, including discarded warm-ups (`kept` = 0) |
| `src/spectrometer-data/absorbance-results-20261119-174523.csv` | Session 1: per juice and band, blank and sample means and standard deviations, absorbance, its uncertainty, and exclusion reason |
| `src/spectrometer-data/raw-readings-20261119-192902.csv` | Session 2: as above |
| `src/spectrometer-data/absorbance-results-20261119-192902.csv` | Session 2: as above |
| `src/spectrometer-data/spectra-plot-20261119-192355.png` | Session 1 plot: absorbance spectra (left) and net counts on a log scale (right) |
| `src/spectrometer-data/spectra-plot-20261119-174523.png` | Session 1 plot, earlier version with the legend covering a point. Superseded |
| `src/spectrometer-data/spectra-plot-20261119-193716.png` | Plot made by the owner at 19:37, very probably from session 2 (inferred from its timestamp and file size, not confirmed) |

## 4. Results

### Session 1 absorbance (session 2 differs by 0.016 or less)

| Band (nm) | Apple | Blackcurrant | Pineapple | Orange |
|---|---|---|---|---|
| 405 | 0.12 | excluded | excluded | excluded |
| 425 | 0.30 | 0.92 | 0.90 | excluded |
| 475 | 0.22 | 1.06 | 0.79 | excluded |
| 515 | 0.09 | 1.17 | 0.58 | excluded |
| 550 | 0.05 | 0.94 | 0.52 | excluded |
| 640 | −0.004 | 0.10 | 0.38 | 1.65 |
| 690 | −0.014 | 0.04 | 0.34 | excluded |
| 745 | −0.009 | 0.05 | 0.32 | excluded |

Every exclusion is `flagged weak`: too little light got through the sample.

### Water blank net counts (256× gain)

405 nm: 104. 425 nm: 1089. 475 nm: 3474. 515 nm: 5592. 550 nm: 2323. 640 nm: 3618. 690 nm: 1644. 745 nm: 184.

## 5. Interpretation

### What the data shows

1. **The four juices have clearly different spectral shapes.**
   - Blackcurrant absorbs strongly from 425 to 550 nm and transmits red (anthocyanin-like behaviour).
   - Apple absorbs weakly, mostly in the blue, and is near zero above 600 nm.
   - Pineapple falls smoothly from 0.9 to 0.3 and never returns to zero, even at 745 nm. That pattern indicates light scattering by suspended pulp, not absorption by pigment.
   - Orange is almost opaque: only 640 nm survives, and A = 1.65 is near the rig's limit.
2. **Repeatability between the two sessions is good.** Apart from orange's single band, every band repeated to within 0.007 in absorbance. That is much smaller than the differences between juices (0.3 to 1.0).
3. **The shift between sessions is systematic.** In 28 of 29 valid bands, absorbance was lower in session 2; only apple at 425 nm moved up, by less than 0.001. Random noise would scatter both ways, so the likely cause is the blank: LED output drift or cuvette seating. It is small, but it is the drift that regular blanks are meant to correct.

### Limitations, most serious first

1. **Each juice has n = 1 fill, from one carton.** The two sessions are repeat measurements of the same fills, not independent samples. Nothing yet shows that the classes separate across cartons, brands or refills. Classification accuracy cannot be estimated from this data.
2. **The reported uncertainties are far too small.** The standard deviations are 0 to 2 counts, so sd_A is about 0.0001. They capture only readings taken back to back on one fill. Reseating, refilling, carton-to-carton variation and lamp drift are all missing, and these are expected to dominate.
3. **Cloudy juices break the transmission assumption.** Orange is opaque and pineapple is dominated by scattering. Without one fixed pulp policy (filter at 0.45 µm, centrifuge, or dilute by mass), a model would partly learn cloudiness, not composition.
4. **There is too little light at the ends of the range.** The blank gives only 104 counts at 405 nm and 184 at 745 nm, and the gain is already at its maximum. 405 nm was excluded for three of the four juices. Options: a brighter LED or higher drive current, a longer integration time, or accepting a 6-band working range.
5. **One blank per session, taken at the start.** Drift within a session cannot be bounded. The handoff plan's protocol (blank, samples, blank every few samples, final blank) has not been followed yet.
6. **No temperature, carton ID, cuvette ID or replicate fields are logged.** The CSV schema is narrower than the handoff plan's section 10. The sample label is currently the only metadata.

## 6. Recommended next steps, for discussion

1. **Rig validation (stage 5):**
   - Water against water, to check that absorbance is near zero on every band.
   - 20 reseats of one cuvette, to measure the real handling uncertainty.
   - A lamp drift run of about 60 minutes, to set the warm-up time.
   - A food-dye dilution series, to check linearity and stray light.
2. **Decide the pulp policy and the dilution factor,** then re-measure orange and pineapple.
3. **Fix the light budget at 405 and 745 nm,** or formally drop those bands. Do it before collecting the dataset, because the settings must then stay fixed.
4. **Extend the logger metadata:**
   - Carton or batch ID, cuvette ID, replicate number and temperature.
   - Blanks between samples, plus a final blank.
5. **Then run the stage 6 pilot design:** several cartons per juice, several refills per carton, train and test split by carton. Plan for a mean spectrum per fill as the unit of analysis, not individual readings.
6. **Analysis:** a new plot comparing sessions (per-band differences), then per-class spread plots once replicates exist. Modelling (logistic regression, SVM, random forest, PLS-DA) should wait until there are enough independent fills per class.

## 7. Open questions for the owner

- What is the target number of juice classes, and are brands in scope?
- What is the time budget for data collection before the coursework deadline?
- Is changing the LED or its drive current acceptable, or must the current rig be used as it is?
- Which pulp policy is feasible with the equipment available (filters, centrifuge, scales)?
- Is the ageing study (stage 7) still in scope for this coursework?
