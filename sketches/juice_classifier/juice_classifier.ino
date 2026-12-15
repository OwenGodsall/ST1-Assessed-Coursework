// Juice classifier on the device: press the button to take a water blank, then a juice sample.
// The result screen shows the juice the linear SVM assigns.
//
// Model: src/export_device_model.py writes model_params.h (same folder). Regenerate it
// after retraining; do not edit it by hand.
//
// Measurement follows the training procedure (src/concentration_logger.py): gain 256x,
// integration 4x, five dark/lit measurements per blank or sample, all kept (since 14 December
// 2026; the training data took six and discarded the first, before the LED was always on).
// Absorbance per band is -log10(sample net / blank net), using mean net counts over the kept readings.
// The model uses the 10 bands other than F1_405 and F2_425.
//
// Wiring as in oled_screen_test.ino: OLED on A4/A5 (3.3 V), AS7343 on A4/A5 as well (I2C),
// button on D6 to GND with the internal pull-up disabled (BUTTON_ACTIVE_LOW = false).
// Libraries: Adafruit AS7343, Adafruit SSD1306, Adafruit GFX.
//
// Status: compiled, flashed and run on the board on 11 December 2026.
//
// Always-on LED (12 December 2026): the LED is on from power-up and is switched off only
// for the dark read inside each measurement, so it stays at a steady temperature.
// Same change as sketches/manual_read. Unplug the board to turn the LED off.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_AS7343.h>
#include <math.h>
#include "model_params.h"

// ---- hardware ----
const uint8_t BUTTON_PIN = 6;
const bool BUTTON_ACTIVE_LOW = true;
const uint8_t OLED_ADDR = 0x3C;
const uint8_t LED_PIN = 7;
const unsigned long DEBOUNCE_MS = 40;
const uint16_t SETTLE_MS = 200;

// ---- measurement settings (match the training data) ----
const uint8_t N_READINGS = 5;      // measurements per blank or sample
const uint8_t N_DISCARD = 0;       // none discarded since 14 December 2026 (always-on LED);
                                   // the training data took 6 and discarded the first
const uint8_t N_SENSOR = 12;       // channels read per measurement
const int WEAK_NET = 50;           // a kept reading with net counts below this flags the band
const uint16_t SATURATED = 65000;  // a lit reading at or above this flags the band

Adafruit_SSD1306 display(128, 64, &Wire, -1);
Adafruit_AS7343 as7343;

// Order of the 12 sensor channels, matching the names in manual_read.ino.
const as7343_channel_t CHANNELS[N_SENSOR] = {
  AS7343_CHANNEL_F1, AS7343_CHANNEL_F2, AS7343_CHANNEL_F3, AS7343_CHANNEL_F4,
  AS7343_CHANNEL_F5, AS7343_CHANNEL_F6, AS7343_CHANNEL_F7, AS7343_CHANNEL_F8,
  AS7343_CHANNEL_FZ, AS7343_CHANNEL_FY, AS7343_CHANNEL_FXL, AS7343_CHANNEL_NIR
};

// ---- state ----
enum Screen { SCREEN_BLANK, SCREEN_SAMPLE, SCREEN_RESULT, SCREEN_COUNT };
Screen current = SCREEN_BLANK;
bool blankTaken = false;
float blankNet[N_BANDS];     // mean net counts per model band, from the blank
String resultText;
String resultDetail;

bool lastStable = false;
bool lastReading = false;
unsigned long lastChange = 0;

// ---------------------------------------------------------------------------
// Features: the same calculation as section 6 of the notebook, on the 10 model bands.
// ---------------------------------------------------------------------------
void shapeFeatures(const float a[N_BANDS], float f[N_FEATURES]) {
  float lo = a[0], hi = a[0];
  for (uint8_t i = 1; i < N_BANDS; i++) {
    if (a[i] < lo) lo = a[i];
    if (a[i] > hi) hi = a[i];
  }
  float an[N_BANDS], sumAn = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    an[i] = (a[i] - lo) / (hi - lo);   // min-max normalised, 0 to 1
    sumAn += an[i];
  }

  // Weighted centroid and width (weights are the normalised absorbances).
  float centroid = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) centroid += BAND_WAVELENGTH_NM[i] * an[i];
  centroid /= sumAn;
  float var = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    float d = BAND_WAVELENGTH_NM[i] - centroid;
    var += an[i] * d * d;
  }
  float width = sqrtf(var / sumAn);

  // Least-squares slope of normalised absorbance against wavelength, per 100 nm.
  float meanX = 0, meanY = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    meanX += BAND_WAVELENGTH_NM[i];
    meanY += an[i];
  }
  meanX /= N_BANDS;
  meanY /= N_BANDS;
  float sxy = 0, sxx = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    float dx = BAND_WAVELENGTH_NM[i] - meanX;
    sxy += dx * (an[i] - meanY);
    sxx += dx * dx;
  }
  float slope = (sxy / sxx) * 100.0f;

  // Trapezoidal area under the normalised curve, divided by the wavelength span.
  float area = 0;
  for (uint8_t i = 0; i + 1 < N_BANDS; i++) {
    area += (BAND_WAVELENGTH_NM[i + 1] - BAND_WAVELENGTH_NM[i]) * (an[i] + an[i + 1]) * 0.5f;
  }
  area /= (BAND_WAVELENGTH_NM[N_BANDS - 1] - BAND_WAVELENGTH_NM[0]);

  // Spectral entropy in bits of the normalised spectrum as a probability distribution.
  float ent = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    float p = an[i] / sumAn;
    if (p > 0) ent -= p * (logf(p) / logf(2.0f));   // log base 2
  }

  f[0] = centroid;
  f[1] = width;
  f[2] = slope;
  f[3] = area;
  f[4] = ent;
}

// One-vs-one linear SVM. The label is the hard vote winner (each pair votes for one juice), as validated.
// Confidence is softmax(soft votes / TEMPERATURE) over the classes, where each pair gives
// sigmoid(decision value) to the juice it favours and the rest to the other.
uint8_t classify(const float f[N_FEATURES], float confidence[N_CLASSES]) {
  float s[N_FEATURES];
  for (uint8_t j = 0; j < N_FEATURES; j++) s[j] = (f[j] - SCALER_MEAN[j]) / SCALER_SCALE[j];

  float soft[N_CLASSES] = {0};
  uint8_t votes[N_CLASSES] = {0};
  uint8_t k = 0;
  for (uint8_t i = 0; i < N_CLASSES; i++) {
    for (uint8_t j = i + 1; j < N_CLASSES; j++) {
      float d = SVM_INTERCEPT[k];
      for (uint8_t q = 0; q < N_FEATURES; q++) d += SVM_COEF[k][q] * s[q];
      float p = 1.0f / (1.0f + expf(-d));
      soft[i] += p;
      soft[j] += 1.0f - p;
      votes[d > 0 ? i : j]++;
      k++;
    }
  }

  // The label is the hard vote winner, as validated against scikit-learn. Ties go to the lower index.
  uint8_t best = 0;
  for (uint8_t c = 1; c < N_CLASSES; c++) {
    if (votes[c] > votes[best]) best = c;
  }

  // Softmax with temperature, shifted by the maximum for numerical stability.
  float sum = 0;
  for (uint8_t c = 0; c < N_CLASSES; c++) {
    confidence[c] = expf((soft[c] - soft[best]) / TEMPERATURE);
    sum += confidence[c];
  }
  for (uint8_t c = 0; c < N_CLASSES; c++) confidence[c] /= sum;
  return best;
}

// ---------------------------------------------------------------------------
// Sensor: the same read sequence as manual_read.ino, at 4x integration.
// ---------------------------------------------------------------------------
bool readBands(uint16_t *out) {
  uint32_t timeoutMs = (uint32_t)(as7343.getIntegrationTime() * 3.0f * 1.25f) + 500;
  as7343.stopMeasurement();
  delay(2);
  if (!as7343.startMeasurement()) return false;
  uint32_t start = millis();
  while (!as7343.dataReady()) {
    if (millis() - start > timeoutMs) {
      as7343.stopMeasurement();
      return false;
    }
    delay(1);
  }
  for (uint8_t i = 0; i < N_SENSOR; i++) out[i] = as7343.readChannel(CHANNELS[i]);
  as7343.stopMeasurement();
  return true;
}

// Dark then lit reading. Writes net counts (lit minus dark) for each of the 12 channels.
bool measureNet(int32_t *net, uint16_t *lit) {
  uint16_t dark[N_SENSOR], litRaw[N_SENSOR];
  digitalWrite(LED_PIN, LOW);
  delay(SETTLE_MS);
  if (!readBands(dark)) { digitalWrite(LED_PIN, HIGH); return false; }   // back on even if the read failed
  digitalWrite(LED_PIN, HIGH);
  delay(SETTLE_MS);
  if (!readBands(litRaw)) return false;   // LED stays on
  // The LED stays on after the lit read.
  for (uint8_t i = 0; i < N_SENSOR; i++) {
    net[i] = (int32_t)litRaw[i] - (int32_t)dark[i];
    if (lit) lit[i] = litRaw[i];
  }
  return true;
}

// Takes N_READINGS measurements, discards the first N_DISCARD (now 0), and averages the rest
// per model band.
// Returns false if a read fails or a model band is flagged weak or saturated, with the reason in resultDetail.
bool measureSpectrum(float meanNet[N_BANDS], const char *label) {
  const uint8_t kept = N_READINGS - N_DISCARD;
  // Sensor indices of the model bands, from the export.
  double sum[N_BANDS] = {0};
  int32_t minNet[N_BANDS];
  bool saturated[N_BANDS] = {false};
  for (uint8_t b = 0; b < N_BANDS; b++) minNet[b] = 2147483647;

  for (uint8_t r = 0; r < N_READINGS; r++) {
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.print(label);
    display.print(F(" "));
    display.print(r + 1);
    display.print(F("/"));
    display.println(N_READINGS);
    display.display();

    int32_t net[N_SENSOR];
    uint16_t lit[N_SENSOR];
    if (!measureNet(net, lit)) {
      resultDetail = "sensor read failed";
      return false;
    }
    if (r < N_DISCARD) continue;
    for (uint8_t b = 0; b < N_BANDS; b++) {
      uint8_t s = BAND_SENSOR_INDEX[b];
      sum[b] += net[s];
      if (net[s] < minNet[b]) minNet[b] = net[s];
      if (lit[s] >= SATURATED) saturated[b] = true;
    }
  }

  for (uint8_t b = 0; b < N_BANDS; b++) {
    if (saturated[b]) {
      resultDetail = String(BAND_NAMES[b]) + " saturated";
      return false;
    }
    if (minNet[b] < WEAK_NET) {
      resultDetail = String(BAND_NAMES[b]) + " too weak";
      return false;
    }
    meanNet[b] = (float)(sum[b] / kept);
  }
  return true;
}

// ---------------------------------------------------------------------------
// Screens
// ---------------------------------------------------------------------------
void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  if (current == SCREEN_BLANK) {
    display.setTextSize(2);
    display.setCursor(0, 0);
    display.println(F("BLANK"));
    display.setTextSize(1);
    display.setCursor(0, 24);
    display.println(F("Water in cuvette"));
    display.println(F("Press to measure"));
  } else if (current == SCREEN_SAMPLE) {
    display.setTextSize(2);
    display.setCursor(0, 0);
    display.println(F("SAMPLE"));
    display.setTextSize(1);
    display.setCursor(0, 24);
    display.println(blankTaken ? F("Juice in cuvette") : F("Take a blank first"));
    display.println(F("Press to measure"));
  } else {
    display.setTextSize(2);
    display.setCursor(0, 0);
    display.println(resultText);
    display.setTextSize(1);
    display.setCursor(0, 32);
    display.println(resultDetail);
  }
  display.setTextSize(1);
  display.setCursor(0, 56);
  display.print(F("Screen "));
  display.print((int)current + 1);
  display.print(F("/"));
  display.print((int)SCREEN_COUNT);
  display.display();
}

void showMessage(const String &title, const String &detail) {
  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.println(title);
  display.setTextSize(1);
  display.setCursor(0, 32);
  display.println(detail);
  display.display();
}

void doBlank() {
  float net[N_BANDS];
  if (!measureSpectrum(net, "Blank")) {
    blankTaken = false;
    showMessage(F("Blank failed"), resultDetail);
    delay(2000);
    return;
  }
  for (uint8_t b = 0; b < N_BANDS; b++) blankNet[b] = net[b];
  blankTaken = true;
  Serial.println(F("blank stored"));
  current = SCREEN_SAMPLE;
}

void doSample() {
  if (!blankTaken) {
    resultText = "No blank";
    resultDetail = "measure a blank first";
    current = SCREEN_RESULT;
    return;
  }
  float net[N_BANDS];
  if (!measureSpectrum(net, "Sample")) {
    resultText = "Not valid";
    current = SCREEN_RESULT;
    return;
  }

  float absorbance[N_BANDS], features[N_FEATURES], confidence[N_CLASSES];
  for (uint8_t b = 0; b < N_BANDS; b++) absorbance[b] = -log10f(net[b] / blankNet[b]);
  float aMin = absorbance[0], aMax = absorbance[0];
  for (uint8_t b = 1; b < N_BANDS; b++) {
    if (absorbance[b] < aMin) aMin = absorbance[b];
    if (absorbance[b] > aMax) aMax = absorbance[b];
  }
  if (aMax == aMin) {   // flat spectrum: the shape is undefined, as in the training rule
    resultText = "Not valid";
    resultDetail = "flat spectrum";
    current = SCREEN_RESULT;
    return;
  }
  shapeFeatures(absorbance, features);
  uint8_t label = classify(features, confidence);

  resultText = CLASS_NAMES[label];
  resultDetail = "Confidence " + String((int)lroundf(confidence[label] * 100.0f)) + "%";

  // Serial output for checking against src/device_model/test_vectors.csv.
  Serial.print(F("result,")); Serial.println(CLASS_NAMES[label]);
  for (uint8_t c = 0; c < N_CLASSES; c++) {
    Serial.print(F("confidence,")); Serial.print(CLASS_NAMES[c]); Serial.print(',');
    Serial.println(confidence[c], 6);
  }
  for (uint8_t b = 0; b < N_BANDS; b++) {
    Serial.print(BAND_NAMES[b]); Serial.print(',');
    Serial.println(absorbance[b], 6);
  }
  for (uint8_t f = 0; f < N_FEATURES; f++) {
    Serial.print(F("feature,")); Serial.println(features[f], 6);
  }
  current = SCREEN_RESULT;
}

void onPress() {
  if (current == SCREEN_BLANK) {
    doBlank();
  } else if (current == SCREEN_SAMPLE) {
    doSample();
  } else {
    current = SCREEN_BLANK;
  }
  drawScreen();
}

bool pressed() {
  bool raw = digitalRead(BUTTON_PIN);
  return BUTTON_ACTIVE_LOW ? !raw : raw;
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, BUTTON_ACTIVE_LOW ? INPUT_PULLUP : INPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, HIGH);   // always-on LED: on from power-up
  Wire.begin();

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("OLED not found at 0x3C"));
    while (true) delay(1000);
  }
  if (!as7343.begin()) {
    showMessage(F("No sensor"), F("Check AS7343 wiring"));
    while (true) delay(1000);
  }
  as7343.setATIME(100);
  as7343.setASTEP(3999);            // 4x integration, as in the training data
  as7343.setGain(AS7343_GAIN_256X);  // 256x, as in the training data
  drawScreen();
}

void loop() {
  bool reading = pressed();
  if (reading != lastReading) {
    lastChange = millis();
    lastReading = reading;
  }
  if (millis() - lastChange > DEBOUNCE_MS && reading != lastStable) {
    lastStable = reading;
    if (lastStable) onPress();
  }
}
