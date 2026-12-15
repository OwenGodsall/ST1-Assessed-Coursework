// Juice device: one sketch for both ways of using the rig (14 December 2026).
//
//   1. Serial commands from the Python loggers, with the same protocol and reply format as
//      sketches/manual_read (115200 baud): 'x' measure 12 bands, 'r' measure 8 bands,
//      'g' cycle gain (64x, 128x, 256x), 't' cycle integration (1x, 2x, 4x, 8x), 'i' I2C scan,
//      '1' LED on, '0' ignored (always-on build).
//   2. The button and OLED: press to take a water blank, then a juice sample; the result screen
//      shows the juice the linear SVM assigns, as in sketches/juice_classifier.
//
// Differences from the two sketches it replaces:
//   - Power-on setting is gain 256x, integration 4x (manual_read started at 1x). The Python
//     scripts still set or check the setting themselves, so they work unchanged.
//   - The OLED stays on (manual_read switched it off at start-up).
//   - A button measurement always runs at 256x and 4x, the setting of the training data. If a
//     script has left the board at another setting, the button measurement switches to 256x and
//     4x for its duration and then puts the script's setting back, so the script's view of the
//     board stays correct.
//   - If the OLED is missing, the sketch still answers serial commands (the button is then off).
//
// Do not press the button while a Python script is measuring. A button blank or sample takes
// five measurements (about 36 s at 4x), and the board does not answer serial commands until it
// has finished, so the script times out or rejects the reply. The script fails with an error;
// it does not log a wrong value. Serial lines printed by a button measurement ("blank stored",
// "result,...") are discarded by the scripts, which clear the input buffer before each command.
//
// Model: model_params.h in this folder is a copy of sketches/juice_classifier/model_params.h
// (copied 14 December 2026). src/export_device_model.py writes only the juice_classifier copy,
// so copy it here again after any retraining. Do not edit it by hand.
//
// Measurement (both paths): dark read with the LED off, then lit read with the LED on,
// net = lit - dark. The button path follows the training procedure (src/concentration_logger.py):
// five measurements per blank or sample, all kept (the training data took six and discarded
// the first, before the LED was always on); absorbance per band is
// -log10(mean sample net / mean blank net); the model uses the 10 bands other than F1_405 and F2_425.
//
// Always-on LED: on from power-up and switched off only for the dark read inside each
// measurement. Unplug the board to turn it off.
//
// Wiring: OLED (0x3C) and AS7343 on I2C (A4/A5, 3.3 V); LED on D7; button on D6.
// Libraries: Adafruit AS7343, Adafruit SSD1306, Adafruit GFX.
//
// Status: written 14 December 2026; not yet compiled or run on the board.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_AS7343.h>
#include <math.h>
#include "model_params.h"

// ---- hardware ----
const uint8_t BUTTON_PIN = 6;
const bool BUTTON_ACTIVE_LOW = true;   // as in juice_classifier.ino
const uint8_t OLED_ADDR = 0x3C;
const uint8_t LED_PIN = 7;
const unsigned long DEBOUNCE_MS = 40;
const uint16_t SETTLE_MS = 200;        // let the LED and sensor settle after switching

Adafruit_SSD1306 display(128, 64, &Wire, -1);
Adafruit_AS7343 as7343;
bool oledOk = false;

// ---- channels (sensor order; first 8 are the F1 to F8 bands used by 'r') ----
const uint8_t N_SENSOR = 12;
const uint8_t N_R = 8;
const as7343_channel_t CHANNELS[N_SENSOR] = {
  AS7343_CHANNEL_F1, AS7343_CHANNEL_F2, AS7343_CHANNEL_F3, AS7343_CHANNEL_F4,
  AS7343_CHANNEL_F5, AS7343_CHANNEL_F6, AS7343_CHANNEL_F7, AS7343_CHANNEL_F8,
  AS7343_CHANNEL_FZ, AS7343_CHANNEL_FY, AS7343_CHANNEL_FXL, AS7343_CHANNEL_NIR
};
const char *SENSOR_NAMES[N_SENSOR] = {"F1_405", "F2_425", "F3_475", "F4_515",
                                      "F5_550", "F6_640", "F7_690", "F8_745",
                                      "FZ_450", "FY_555", "FXL_600", "NIR_855"};

// ---- gain and integration ----
const as7343_gain_t GAINS[] = {AS7343_GAIN_64X, AS7343_GAIN_128X, AS7343_GAIN_256X};
const char *GAIN_NAMES[] = {"64x", "128x", "256x"};
// ATIME stays at 100 and ASTEP = 1000 * k - 1, so one cycle is about 281 ms x k.
const uint16_t INT_ASTEP[] = {999, 1999, 3999, 7999};
const char *INT_NAMES[] = {"1x", "2x", "4x", "8x"};
const uint8_t GAIN_256X = 2;   // index into GAINS
const uint8_t INT_4X = 2;      // index into INT_ASTEP
uint8_t gainIdx = GAIN_256X;   // power-on: 256x
uint8_t intIdx = INT_4X;       // power-on: 4x

// ---- button measurement settings (match the training data) ----
const uint8_t N_READINGS = 5;      // measurements per blank or sample
const uint8_t N_DISCARD = 0;       // none discarded since 14 December 2026 (always-on LED);
                                   // the training data took 6 and discarded the first
const int WEAK_NET = 50;           // a kept reading with net counts below this flags the band
const uint16_t SATURATED = 65000;  // a lit reading at or above this flags the band

// ---- button and screen state ----
enum Screen { SCREEN_BLANK, SCREEN_SAMPLE, SCREEN_RESULT, SCREEN_COUNT };
Screen current = SCREEN_BLANK;
bool blankTaken = false;
float blankNet[N_BANDS];     // mean net counts per model band, from the blank
String resultText;
String resultDetail;

bool lastStable = false;
bool lastReading = false;
unsigned long lastChange = 0;

// ===========================================================================
// Sensor settings
// ===========================================================================
void setGainIdx(uint8_t g) {
  gainIdx = g;
  as7343.setGain(GAINS[gainIdx]);
}

void setIntIdx(uint8_t t) {
  intIdx = t;
  as7343.setATIME(100);
  as7343.setASTEP(INT_ASTEP[intIdx]);
}

// ===========================================================================
// Sensor reads (shared by both paths)
// ===========================================================================
// Replaces as7343.readAllChannels(), whose internal wait is fixed at 1000 ms and fails at 2x
// and above. Same start, wait for AVALID and stop sequence, with a wait that scales with the
// integration time, then reads the latched data with readChannel().
bool readBands(uint16_t *out, uint8_t n) {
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
  for (uint8_t i = 0; i < n; i++) out[i] = as7343.readChannel(CHANNELS[i]);
  as7343.stopMeasurement();
  return true;
}

// Dark read (LED off), then lit read (LED on), of the first n channels.
// Returns 0 on success, 1 if the dark read failed, 2 if the lit read failed.
// The LED is on afterwards in every case.
uint8_t darkLit(uint16_t *dark, uint16_t *lit, uint8_t n) {
  digitalWrite(LED_PIN, LOW);
  delay(SETTLE_MS);
  if (!readBands(dark, n)) { digitalWrite(LED_PIN, HIGH); return 1; }
  digitalWrite(LED_PIN, HIGH);
  delay(SETTLE_MS);
  if (!readBands(lit, n)) return 2;
  return 0;
}

// ===========================================================================
// Serial path: same commands and replies as manual_read.ino
// ===========================================================================
void scanI2C() {
  uint8_t found = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("device at 0x"); Serial.println(a, HEX);
      found++;
    }
  }
  if (!found) Serial.println("no i2c devices found");
}

void serialMeasure(uint8_t n) {
  uint16_t dark[N_SENSOR], lit[N_SENSOR];
  uint8_t err = darkLit(dark, lit, n);
  if (err == 1) { Serial.println("error: dark read failed"); return; }
  if (err == 2) { Serial.println("error: lit read failed"); return; }

  Serial.print("gain,"); Serial.print(GAIN_NAMES[gainIdx]);
  Serial.print(",int_"); Serial.println(INT_NAMES[intIdx]);
  Serial.println("band,dark,lit,net,flag");
  for (uint8_t i = 0; i < n; i++) {
    long net = (long)lit[i] - (long)dark[i];
    const char *flag = (lit[i] >= SATURATED) ? "saturated" : (net < WEAK_NET ? "weak" : "ok");
    Serial.print(SENSOR_NAMES[i]); Serial.print(',');
    Serial.print(dark[i]);         Serial.print(',');
    Serial.print(lit[i]);          Serial.print(',');
    Serial.print(net);             Serial.print(',');
    Serial.println(flag);
  }
  Serial.println("end");
}

void handleSerial() {
  char c = Serial.read();
  if      (c == '1') { digitalWrite(LED_PIN, HIGH); Serial.println("led on"); }
  else if (c == '0') { Serial.println("led stays on (always-on build)"); }   // ignored on purpose
  else if (c == 'i') scanI2C();
  else if (c == 'r') serialMeasure(N_R);
  else if (c == 'x') serialMeasure(N_SENSOR);
  else if (c == 'g') {
    setGainIdx((gainIdx + 1) % 3);
    Serial.print("gain "); Serial.println(GAIN_NAMES[gainIdx]);
  }
  else if (c == 't') {
    setIntIdx((intIdx + 1) % 4);
    Serial.print("int "); Serial.println(INT_NAMES[intIdx]);
  }
}

// ===========================================================================
// Button path: features and classifier, as in juice_classifier.ino
// ===========================================================================
// Shape features: the same calculation as section 6 of the notebook, on the 10 model bands.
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

// One-vs-one linear SVM. The label is the hard vote winner (ties go to the lower index), as
// validated against scikit-learn. Confidence is softmax(soft votes / TEMPERATURE), where each
// pair gives sigmoid(decision value) to the juice it favours and the rest to the other.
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

  uint8_t best = 0;
  for (uint8_t c = 1; c < N_CLASSES; c++) {
    if (votes[c] > votes[best]) best = c;
  }

  float sum = 0;
  for (uint8_t c = 0; c < N_CLASSES; c++) {
    confidence[c] = expf((soft[c] - soft[best]) / TEMPERATURE);
    sum += confidence[c];
  }
  for (uint8_t c = 0; c < N_CLASSES; c++) confidence[c] /= sum;
  return best;
}

// Takes N_READINGS measurements at the current setting, discards the first N_DISCARD (now 0),
// and averages the rest per model band. Returns false if a read fails or a model band is flagged weak or
// saturated, with the reason in resultDetail.
bool measureSpectrum(float meanNet[N_BANDS], const char *label) {
  const uint8_t kept = N_READINGS - N_DISCARD;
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

    uint16_t dark[N_SENSOR], lit[N_SENSOR];
    if (darkLit(dark, lit, N_SENSOR) != 0) {
      resultDetail = "sensor read failed";
      return false;
    }
    if (r < N_DISCARD) continue;
    for (uint8_t b = 0; b < N_BANDS; b++) {
      uint8_t s = BAND_SENSOR_INDEX[b];
      int32_t net = (int32_t)lit[s] - (int32_t)dark[s];
      sum[b] += net;
      if (net < minNet[b]) minNet[b] = net;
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

// Runs measureSpectrum at 256x and 4x whatever the serial setting is, then restores it.
bool measureAtTrainingSetting(float meanNet[N_BANDS], const char *label) {
  uint8_t savedGain = gainIdx, savedInt = intIdx;
  if (savedGain != GAIN_256X) setGainIdx(GAIN_256X);
  if (savedInt != INT_4X) setIntIdx(INT_4X);
  bool ok = measureSpectrum(meanNet, label);
  if (savedGain != GAIN_256X) setGainIdx(savedGain);
  if (savedInt != INT_4X) setIntIdx(savedInt);
  return ok;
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
  if (!measureAtTrainingSetting(net, "Blank")) {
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
  if (!measureAtTrainingSetting(net, "Sample")) {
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

  // Serial output for checking against src/device_model/test_vectors.csv (same as juice_classifier).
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

void pollButton() {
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

// ===========================================================================
void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, BUTTON_ACTIVE_LOW ? INPUT_PULLUP : INPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, HIGH);   // always-on LED: on from power-up
  Wire.begin();

  oledOk = display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  if (!oledOk) Serial.println("oled not found at 0x3C: serial commands only, button off");

  if (!as7343.begin()) {
    // The Python loggers recognise this line.
    Serial.println("as7343 not found: check wiring (3V3, GND, A4, A5)");
    if (oledOk) showMessage(F("No sensor"), F("Check AS7343 wiring"));
    while (true) delay(1000);
  }
  setIntIdx(INT_4X);
  setGainIdx(GAIN_256X);
  Serial.println("ready: juice_device, gain 256x, int 4x, LED always on (off only during dark reads), "
                 "x measure 12, r measure 8, g gain, t integration, i scan; button: blank, sample, result");
  if (oledOk) drawScreen();
}

void loop() {
  if (Serial.available()) handleSerial();
  if (oledOk) pollButton();
}
