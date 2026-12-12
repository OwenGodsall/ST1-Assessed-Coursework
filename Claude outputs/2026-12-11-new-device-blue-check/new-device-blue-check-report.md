# New device check: blue food colouring, 11 December 2026

## Data used
- New device: `concentration-series/concentration-results-20261211-203533.csv` (one water blank, one blue fill, 256x/4x) and the water-only blanks `raw-readings-20261211-204358` (1x, not used) and `-204516` (4x).
- Old device, blue: `rig-tests/reseat/rig-test-reseat-20261204-145452-summary.csv`, mean of the five reinsertion sets (label `blue_dye`).
- Old device, water: all 32 kept 256x/4x water blank blocks in 15 files, 2 to 9 December.
- Not used as the reference: the 8 December calibration sample `blue` (`calibration_data/concentration-results-20261208-180103.csv`). Its spectrum differs from the 4 December blue dye by a factor of 0.71 to 1.54 per band, so it is a different sample, not the same colouring.

![New device against old device](new-device-blue-comparison.png)

(a) New-device water blank per band divided by the old-device mean; grey band is the old device's full range over 32 blanks. (b) Blue dye absorbance. (c) New minus old absorbance; grey band is ±3 SD of cuvette reinsertion from the 4 December test.

## Result: the blue profile is not the same
|         |   nm |   A old (4 Dec) |   A new (11 Dec) |      ΔA |   ratio |   ΔA / reinsertion SD |
|:--------|-----:|----------------:|-----------------:|--------:|--------:|----------------------:|
| F1_405  |  405 |          0.3726 |           0.3787 |  0.0061 |  1.0163 |                5.3565 |
| F2_425  |  425 |          0.1504 |           0.1431 | -0.0073 |  0.9517 |               -8.898  |
| FZ_450  |  450 |          0.117  |           0.1045 | -0.0125 |  0.8935 |              -14.7611 |
| F3_475  |  475 |          0.1158 |           0.1026 | -0.0132 |  0.8863 |              -17.1836 |
| F4_515  |  515 |          0.3467 |           0.3493 |  0.0026 |  1.0074 |                2.7813 |
| F5_550  |  550 |          0.6492 |           0.6704 |  0.0212 |  1.0327 |               23.2055 |
| FY_555  |  555 |          0.6615 |           0.6832 |  0.0217 |  1.0328 |               23.0825 |
| FXL_600 |  600 |          0.9916 |           1.066  |  0.0743 |  1.075  |               77.7448 |
| F6_640  |  640 |          0.6652 |           0.76   |  0.0949 |  1.1426 |              112.803  |
| F7_690  |  690 |          0.1014 |           0.1053 |  0.0039 |  1.0384 |                5.1291 |
| F8_745  |  745 |          0.0772 |           0.0777 |  0.0004 |  1.0058 |                0.7446 |
| NIR_855 |  855 |          0.2939 |           0.2983 |  0.0044 |  1.015  |                6.5028 |

`blue-dye-old-vs-new.csv`

- The overall shape is the same (peak in FXL_600, minimum around 450 to 475 nm), but 10 of 12 bands have moved by more than 3 reinsertion SDs (all except F4_515 and F8_745). The largest shifts are F6_640 (+0.095, +14 %) and FXL_600 (+0.074), against a reinsertion SD of about 0.0008.
- It is not a concentration difference alone. The best single scale factor (new ≈ k × old, core bands) is k = 1.065, which still leaves residuals up to 0.052 (F6_640), roughly 61 times the reinsertion SD. Some bands rose and others fell (F3_475 -11 %).

## What changed: the light reaching each channel, not just its brightness
|         |   old_mean |   old_cv_pct |   new_203533 |   new_204516 |   ratio_new/old | new_outside_old_range   |
|:--------|-----------:|-------------:|-------------:|-------------:|----------------:|:------------------------|
| F1_405  |    452.4   |        1.373 |        436.2 |        431   |        0.958444 | True                    |
| F2_425  |   4851.36  |        1.393 |       4341   |       4311.4 |        0.891751 | True                    |
| FZ_450  |  21625.1   |        1.259 |      20295   |      20174.2 |        0.935699 | True                    |
| F3_475  |  14849     |        1.286 |      15062   |      14896.2 |        1.00876  | False                   |
| F4_515  |  24493.8   |        1.191 |      21209.2 |      21189.2 |        0.865492 | True                    |
| F5_550  |  10249.5   |        1.196 |       9480   |       9465.2 |        0.924199 | True                    |
| FY_555  |  34127.6   |        1.209 |      32137.6 |      32075.8 |        0.940783 | True                    |
| FXL_600 |  26521.7   |        1.18  |      18628.6 |      18587.4 |        0.701615 | True                    |
| F6_640  |  15818.2   |        2.341 |      14334.4 |      14305.6 |        0.905284 | False                   |
| F7_690  |   7122.13  |        1.17  |       7122   |       7093.6 |        0.997988 | False                   |
| F8_745  |    812.619 |        1.628 |        768   |        761.2 |        0.940909 | True                    |
| NIR_855 |   1131.58  |        1.243 |        930.2 |        927.4 |        0.820803 | True                    |

`water-blank-old-vs-new.csv`

- On the old device the blank moved by about 1.2 to 1.4 % (CV) between sessions, with all bands moving together. On the new device 9 of 12 bands fall outside the old range, and by very different amounts: FXL_600 -30 %, NIR_855 -18 %, F4_515 -13 %, while F3_475 and F7_690 are unchanged.
- Absorbance is a ratio of sample to blank, so a uniform change in LED brightness cancels. A 150 ohm resistor within its tolerance changes the current by a few per cent, which changes brightness, not the relative spectrum to this degree. The resistor is very unlikely to be the cause.
- A change in the spectral weighting inside each channel explains both findings. Each AS7343 channel integrates over a band tens of nm wide. If the light spectrum or the filter response within a band shifts, the measured absorbance shifts most where the dye's absorbance changes steeply across that band (F6_640 on the red side of the blue peak, F3_475 and FZ_450 on the blue flank) and least where it is flat (F7_690, F8_745, NIR_855). That is the pattern in panel c.
- Likely physical causes, in order: (1) a different LED unit, if the LED was replaced; white LEDs vary unit to unit in phosphor spectrum; (2) changed geometry when the parts came off the breadboard: sensor tilt shifts interference filters towards shorter wavelengths, and a moved or uneven beam spot changes how much light each channel's photodiode receives; (3) a different AS7343 board, if the sensor was replaced. [Gap: which of the LED, sensor board, wiring or mounting were replaced or moved.]
- Within today's session the device is stable: the 4x blank taken about ten minutes later (`204516`) is within 1.1 % of the first in every band (largest change F3_475).

## What it means for the classification models
- Do not apply the models trained on old-device data (the notebook models and the on-device `model_params.h`) to new-device spectra as they stand. The same sample now reads up to 0.095 absorbance differently in a band, with bands moving in opposite directions. That is a systematic instrument shift, and it is roughly 100 times larger than the handling noise the models were evaluated against.
- The error depends on the sample's own spectrum, so a per-band correction factor from the blue dye alone will not correct juices exactly.
- How much this moves juice predictions is not yet measured. For the blue dye an absorbance-weighted centroid (my definition, bands F3 to NIR) moved only from 599.5 to 601.1 nm, so shape features may shift less than single bands do. Juices with sharper features (blackcurrant, cranberry) are the most exposed.
- Juice-age extension: ageing changes are small, so old- and new-device data must not be pooled or compared directly for age.

## Recommended next steps
1. Confirm what was replaced, and measure the voltage across the resistor (I = V / 150).
2. Re-measure the blue colouring with a fresh fill (same stock and dilution as 4 December), to confirm today's single fill.
3. Measure 3 or 4 juices already in the training set on the new device and score them with the old model. This shows directly whether predictions hold.
4. If the old device still exists, measure the same fills on both, back to back, including the four dyes, and fit a per-band transfer. Otherwise, retrain on new-device data and report the two devices separately. Retraining is the cleaner option.

## Limits
- One new-device blue fill, no repeat fill. Same blue stock and dilution as 4 December is assumed, not recorded.
