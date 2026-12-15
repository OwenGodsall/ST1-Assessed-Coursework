// Juice device with on-board storage (14 December 2026).
//
// Same as sketches/juice_device (serial commands from the Python loggers, plus the button,
// OLED and on-device classifier), with one addition: every button blank and sample is stored
// in the board's flash memory, so the device can be used away from the laptop and the readings
// downloaded later. Read juice_device.ino's header for everything else; it all applies here.
//
// What is stored: one record per button blank or sample, numbered from 1 (the number is shown
// on the screen; write it down with what was in the cuvette). Each record holds the raw dark
// and lit counts of all 12 channels for all five readings (none discarded), the
// gain and integration (always 256x, 4x for the button), blank or sample, the number of the
// blank the sample was divided by, the outcome (ok, band weak or saturated, flat spectrum, read
// failed), the classifier result, a power-up count and the milliseconds since power-up. The
// board has no clock, so there are no dates or times. Serial-command readings are not stored:
// the Python loggers already save those.
//
// Where: the top 256 KB of the 1 MB flash, as fixed-size records (978 of 268 bytes). Written with
// mbed::FlashIAP, part of the Arduino Mbed OS Nano Boards core; no extra library. Each record
// carries a CRC so a record cut short by power loss is reported, not misread. When the log is
// full the device still measures and classifies but stores nothing and says so on screen.
//
// Keep or discard (button): after each blank or sample the screen shows the outcome (juice and
// confidence, or why it is not valid) with "Tap: keep / Hold 1.5 s: discard", and waits for a
// press (no timeout). A tap (released before 1.5 s) stores the record; holding for 1.5 s
// discards it and nothing is written to flash, so a discarded measurement cannot be recovered.
// Record numbers count stored records only, so discarding does not leave a gap. A kept blank
// that passed is used for the next samples; a discarded blank is never used, and the device
// returns to the blank screen (an earlier kept blank stays in use). A blank that failed
// (weak or saturated band, read failed) cancels the earlier blank whichever is chosen, as in
// juice_classifier. A measurement waiting for the choice is lost if the board is unplugged.
//
// Serial commands added (the manual_read commands are unchanged):
//   d   dump the log: "log,begin,<n>", then per record a "rec,..." line and its "row,..." lines,
//       then "log,end,<n>". src/device_log_download.py saves this to CSV.
//   n   log status: "log,records,<n>,capacity,<m>,boot,<b>,state,<ok|full|error: ...>"
//   E   erase the log. Asks for YES (typed and sent within 15 s), then erases. Cannot be undone:
//       download first.
//
// Uploading a sketch may erase the whole flash, including the log (the upload tool erases
// before writing). Download the log before reflashing.
//
// Power: away from the laptop, power the board from USB (power bank). Serial output from the
// button path is sent only when a computer has the port open.
//
// Model: model_params.h in this folder is a copy of sketches/juice_classifier/model_params.h
// (copied 14 December 2026). src/export_device_model.py writes only the juice_classifier copy,
// so copy it here again after any retraining. Do not edit it by hand.
//
// Status: written 14 December 2026; not yet compiled with the Arduino toolchain or run on the
// board. Checked only for C++ syntax and with a host simulation of the flash log.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_AS7343.h>
#include <math.h>
#include <string.h>
#include <stddef.h>
#include "mbed.h"   // mbed::FlashIAP (Arduino Mbed OS Nano Boards core)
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
enum Screen { SCREEN_BLANK, SCREEN_SAMPLE, SCREEN_DECIDE, SCREEN_RESULT, SCREEN_COUNT };
Screen current = SCREEN_BLANK;
bool blankTaken = false;
float blankNet[N_BANDS];     // mean net counts per model band, from the blank
String resultText;
String resultDetail;

void drawScreen();
bool lastStable = false;
bool lastReading = false;
unsigned long lastChange = 0;

// ===========================================================================
// Flash log
// ===========================================================================
enum Status : uint8_t { ST_OK = 0, ST_BAND_FLAGGED = 1, ST_FLAT = 2, ST_READ_FAILED = 3 };
const char *STATUS_NAMES[] = {"ok", "band_flagged", "flat_spectrum", "read_failed"};
const uint8_t NO_RESULT = 255;

struct LogRecord {
  uint32_t magic;
  uint16_t seq;                        // record number, from 1 (slot index + 1)
  uint16_t blankSeq;                   // samples: record number of the blank used; 0 if none stored
  uint16_t boot;                       // power-up count, to tell sessions apart
  uint8_t kind;                        // 0 blank, 1 sample
  uint8_t status;                      // Status
  uint8_t result;                      // samples: index into CLASS_NAMES, or NO_RESULT
  uint8_t gainIdx;                     // index into GAINS
  uint8_t intIdx;                      // index into INT_ASTEP
  uint8_t nReadings;                   // readings stored (N_READINGS unless a read failed)
  uint32_t msSinceBoot;                // millis() when the measurement started
  uint16_t dark[N_READINGS][N_SENSOR];
  uint16_t lit[N_READINGS][N_SENSOR];
  uint32_t reserved;
  uint32_t crc;                        // CRC-32 of every byte before this field
};
static_assert(sizeof(LogRecord) % 4 == 0, "record size must be a multiple of the flash page");

const uint32_t LOG_BYTES = 256UL * 1024UL;   // top of flash; a multiple of the 4 KB sector
const uint32_t LOG_MAGIC = 0x4A4C4732UL;     // "JLG2": 5-reading records (14 December 2026).
                                             // "JLG1" (6 readings) is reported as unknown data.

mbed::FlashIAP flash;
bool logOk = false;
String logProblem = "not started";
uint32_t logStart = 0;
uint16_t logCapacity = 0;
uint16_t logCount = 0;       // slots used (valid or not)
uint16_t bootNo = 1;
uint16_t currentBlankSeq = 0;
String saveLine;             // shown on the result screen

uint32_t crc32(const uint8_t *p, size_t n) {
  uint32_t c = 0xFFFFFFFFUL;
  while (n--) {
    c ^= *p++;
    for (uint8_t k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320UL & (0UL - (c & 1UL)));
  }
  return ~c;
}

uint32_t recordCrc(const LogRecord &r) {
  return crc32((const uint8_t *)&r, offsetof(LogRecord, crc));
}

uint32_t slotAddr(uint16_t i) { return logStart + (uint32_t)i * sizeof(LogRecord); }

uint32_t erasedWord() {
  uint8_t e = flash.get_erase_value();
  return (uint32_t)e * 0x01010101UL;
}

void logInit() {
  if (flash.init() != 0) { logProblem = "flash init failed"; return; }
  uint32_t start = flash.get_flash_start();
  uint32_t size = flash.get_flash_size();
  logStart = start + size - LOG_BYTES;
  if (size < 2 * LOG_BYTES || logStart % flash.get_sector_size(logStart) != 0
      || sizeof(LogRecord) % flash.get_page_size() != 0) {
    logProblem = "unexpected flash layout";
    return;
  }
  logCapacity = LOG_BYTES / sizeof(LogRecord);
  uint16_t lastBoot = 0;
  uint32_t erased = erasedWord();
  logCount = 0;
  for (uint16_t i = 0; i < logCapacity; i++) {
    uint32_t m;
    flash.read(&m, slotAddr(i), sizeof m);
    if (m == erased) break;
    if (i == 0 && m != LOG_MAGIC) {
      logProblem = "unknown data in log area; erase with E";
      return;
    }
    logCount = i + 1;
    if (m == LOG_MAGIC) {
      LogRecord r;
      flash.read(&r, slotAddr(i), sizeof r);
      if (r.crc == recordCrc(r) && r.boot > lastBoot) lastBoot = r.boot;
    }
  }
  bootNo = lastBoot + 1;
  logOk = true;
  logProblem = "";
}

// Stores r in the next free slot and sets r.seq. Returns true if written and read back intact.
bool logAppend(LogRecord &r) {
  if (!logOk || logCount >= logCapacity) return false;
  r.magic = LOG_MAGIC;
  r.seq = logCount + 1;
  r.boot = bootNo;
  r.reserved = 0;
  r.crc = recordCrc(r);
  uint32_t addr = slotAddr(logCount);
  int rc = flash.program(&r, addr, sizeof r);
  logCount++;                    // the slot is used even if programming failed part-way
  if (rc != 0) return false;
  LogRecord back;
  flash.read(&back, addr, sizeof back);
  return memcmp(&back, &r, sizeof r) == 0;
}

void logDump() {
  Serial.print("log,begin,"); Serial.println(logCount);
  Serial.println("# rec,seq,boot,ms_since_boot,kind,blank_seq,status,result,gain,integration,n_readings,crc_ok");
  Serial.println("# row,seq,repeat_index,band,dark,lit");
  uint32_t erased = erasedWord();
  for (uint16_t i = 0; i < logCount; i++) {
    LogRecord r;
    flash.read(&r, slotAddr(i), sizeof r);
    bool ok = (r.magic == LOG_MAGIC) && (r.crc == recordCrc(r));
    if (r.magic == erased) ok = false;
    uint8_t n = (ok && r.nReadings <= N_READINGS) ? r.nReadings : 0;
    Serial.print("rec,"); Serial.print(i + 1); Serial.print(',');
    Serial.print(ok ? r.boot : 0); Serial.print(',');
    Serial.print(ok ? r.msSinceBoot : 0); Serial.print(',');
    Serial.print(ok ? (r.kind ? "sample" : "blank") : "unknown"); Serial.print(',');
    Serial.print(ok ? r.blankSeq : 0); Serial.print(',');
    Serial.print(ok && r.status <= ST_READ_FAILED ? STATUS_NAMES[r.status] : "unknown"); Serial.print(',');
    Serial.print(ok && r.result < N_CLASSES ? CLASS_NAMES[r.result] : "none"); Serial.print(',');
    Serial.print(ok && r.gainIdx < 3 ? GAIN_NAMES[r.gainIdx] : "unknown"); Serial.print(',');
    Serial.print(ok && r.intIdx < 4 ? INT_NAMES[r.intIdx] : "unknown"); Serial.print(',');
    Serial.print(n); Serial.print(',');
    Serial.println(ok ? 1 : 0);
    for (uint8_t k = 0; k < n; k++) {
      for (uint8_t b = 0; b < N_SENSOR; b++) {
        Serial.print("row,"); Serial.print(i + 1); Serial.print(',');
        Serial.print(k); Serial.print(',');
        Serial.print(SENSOR_NAMES[b]); Serial.print(',');
        Serial.print(r.dark[k][b]); Serial.print(',');
        Serial.println(r.lit[k][b]);
      }
    }
  }
  Serial.print("log,end,"); Serial.println(logCount);
}

void logStatus() {
  Serial.print("log,records,"); Serial.print(logCount);
  Serial.print(",capacity,"); Serial.print(logCapacity);
  Serial.print(",boot,"); Serial.print(bootNo);
  Serial.print(",state,");
  if (!logOk) { Serial.print("error: "); Serial.println(logProblem); }
  else Serial.println(logCount >= logCapacity ? "full" : "ok");
}

// Erase only after the word YES arrives within 15 s. Line endings around it are ignored.
void logEraseCommand() {
  Serial.print("erase: send YES within 15 s to erase "); Serial.print(logCount);
  Serial.println(" records (cannot be undone)");
  String line;
  unsigned long t0 = millis();
  while (millis() - t0 < 15000UL) {
    if (!Serial.available()) { delay(1); continue; }
    char c = Serial.read();
    if (c == '\r' || c == '\n') {
      if (line.length() > 0) break;
      continue;                  // skip the line ending sent after the E itself
    }
    line += c;
    if (line.length() > 8) break;
  }
  if (line != "YES") { Serial.println("erase: cancelled"); return; }
  if (logStart == 0 && flash.init() != 0) { Serial.println("erase: flash init failed"); return; }
  if (logStart == 0) logStart = flash.get_flash_start() + flash.get_flash_size() - LOG_BYTES;
  uint32_t sector = flash.get_sector_size(logStart);
  for (uint32_t a = logStart; a < logStart + LOG_BYTES; a += sector) {
    if (flash.erase(a, sector) != 0) { Serial.println("erase: failed"); logOk = false; logProblem = "erase failed"; return; }
  }
  logCount = 0;
  bootNo = 1;
  currentBlankSeq = 0;
  logCapacity = LOG_BYTES / sizeof(LogRecord);
  logOk = true;
  logProblem = "";
  Serial.println("erase: done");
  if (oledOk) drawScreen();
}

String logFooter() {
  if (!logOk) return "Log error";
  if (logCount >= logCapacity) return "Log FULL";
  return "Log " + String((int)logCount) + "/" + String((int)logCapacity);
}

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
  else if (c == 'd') logDump();
  else if (c == 'n') logStatus();
  else if (c == 'E') logEraseCommand();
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
bool measureSpectrum(float meanNet[N_BANDS], const char *label, LogRecord &rec) {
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

    uint16_t *dark = rec.dark[r];
    uint16_t *lit = rec.lit[r];
    if (darkLit(dark, lit, N_SENSOR) != 0) {
      resultDetail = "sensor read failed";
      rec.status = ST_READ_FAILED;
      return false;
    }
    rec.nReadings = r + 1;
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
      rec.status = ST_BAND_FLAGGED;
      return false;
    }
    if (minNet[b] < WEAK_NET) {
      resultDetail = String(BAND_NAMES[b]) + " too weak";
      rec.status = ST_BAND_FLAGGED;
      return false;
    }
    meanNet[b] = (float)(sum[b] / kept);
  }
  return true;
}

// Runs measureSpectrum at 256x and 4x whatever the serial setting is, then restores it.
bool measureAtTrainingSetting(float meanNet[N_BANDS], const char *label, LogRecord &rec) {
  uint8_t savedGain = gainIdx, savedInt = intIdx;
  if (savedGain != GAIN_256X) setGainIdx(GAIN_256X);
  if (savedInt != INT_4X) setIntIdx(INT_4X);
  rec.gainIdx = GAIN_256X;
  rec.intIdx = INT_4X;
  rec.msSinceBoot = millis();
  bool ok = measureSpectrum(meanNet, label, rec);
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
  } else if (current == SCREEN_DECIDE) {
    display.setTextSize(resultText.length() <= 10 ? 2 : 1);   // longer names would wrap at size 2
    display.setCursor(0, 0);
    display.println(resultText);
    display.setTextSize(1);
    display.setCursor(0, 20);
    display.println(resultDetail);
    display.setCursor(0, 36);
    display.println(F("Tap: keep"));
    display.setCursor(0, 46);
    display.println(F("Hold 1.5 s: discard"));
  } else {
    display.setTextSize(resultText.length() <= 10 ? 2 : 1);
    display.setCursor(0, 0);
    display.println(resultText);
    display.setTextSize(1);
    display.setCursor(0, 32);
    display.println(resultDetail);
    display.setCursor(0, 44);
    display.println(saveLine);
  }
  display.setTextSize(1);
  display.setCursor(0, 56);
  display.print(logFooter());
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

// Stores the record and returns the line for the screen ("Saved #12" or why not).
String saveRecord(LogRecord &rec) {
  if (!logOk) return "NOT SAVED: log error";
  if (logCount >= logCapacity) return "NOT SAVED: log full";
  if (logAppend(rec)) return "Saved #" + String((int)rec.seq);
  return "NOT SAVED: write failed #" + String((int)rec.seq);
}

void newRecord(LogRecord &rec, uint8_t kind) {
  memset(&rec, 0, sizeof rec);
  rec.kind = kind;
  rec.status = ST_OK;
  rec.result = NO_RESULT;
}

// ---------------------------------------------------------------------------
// Keep or discard
// ---------------------------------------------------------------------------
const unsigned long HOLD_MS = 1500;   // hold this long on the decision screen to discard

LogRecord pendingRec;                 // measurement waiting for keep or discard
bool pendingOk = false;               // blank usable, or sample classified
float pendingNet[N_BANDS];            // blank: mean net counts per model band
bool decisionArmed = false;           // a press has begun on the decision screen
bool holdHandled = false;
unsigned long pressStart = 0;

void enterDecision() {
  decisionArmed = false;              // the press that started the measurement does not count
  holdHandled = false;
  current = SCREEN_DECIDE;
}

void decide(bool keep) {
  bool isBlank = (pendingRec.kind == 0);
  saveLine = keep ? saveRecord(pendingRec) : String("Discarded: not saved");
  bool saved = saveLine.startsWith("Saved");
  if (Serial) {
    Serial.print(F("decision,"));
    Serial.print(keep ? "kept," : "discarded,");
    Serial.print(isBlank ? "blank," : "sample,");
    Serial.println(saveLine);
  }
  if (isBlank) {
    if (keep && pendingOk) {
      for (uint8_t b = 0; b < N_BANDS; b++) blankNet[b] = pendingNet[b];
      blankTaken = true;
      currentBlankSeq = saved ? pendingRec.seq : 0;
      showMessage(F("Blank kept"), saveLine);
      delay(2000);
      current = SCREEN_SAMPLE;
    } else {
      showMessage(keep ? F("Blank fail") : F("Discarded"),
                  keep ? saveLine : String("blank not used"));
      delay(2000);
      current = SCREEN_BLANK;
    }
  } else {
    current = SCREEN_RESULT;          // juice, confidence and what happened to the record
  }
  drawScreen();
}

void doBlank() {
  newRecord(pendingRec, 0);
  pendingOk = measureAtTrainingSetting(pendingNet, "Blank", pendingRec);
  if (pendingOk) {
    resultText = "Blank OK";
    resultDetail = "use for next samples?";
  } else {
    blankTaken = false;               // a failed blank cancels the earlier one, as before
    currentBlankSeq = 0;
    resultText = "Blank fail";        // resultDetail holds the reason
  }
  enterDecision();
}

void doSample() {
  if (!blankTaken) {
    resultText = "No blank";
    resultDetail = "measure a blank first";
    saveLine = "nothing measured";
    current = SCREEN_RESULT;
    return;
  }
  float net[N_BANDS];
  newRecord(pendingRec, 1);
  pendingRec.blankSeq = currentBlankSeq;
  pendingOk = false;
  if (!measureAtTrainingSetting(net, "Sample", pendingRec)) {
    resultText = "Not valid";         // resultDetail holds the reason
    enterDecision();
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
    pendingRec.status = ST_FLAT;
    enterDecision();
    return;
  }
  shapeFeatures(absorbance, features);
  uint8_t label = classify(features, confidence);

  resultText = CLASS_NAMES[label];
  resultDetail = "Confidence " + String((int)lroundf(confidence[label] * 100.0f)) + "%";
  pendingRec.result = label;
  pendingOk = true;

  // Serial output for checking against src/device_model/test_vectors.csv (same as juice_classifier),
  // sent only when a computer has the port open. The keep or discard choice follows as "decision,...".
  if (Serial) {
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
  }
  enterDecision();
}

// Press on the blank or sample screen: measure. Press on the result screen: back to blank.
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
    if (lastStable) {                                  // press
      pressStart = millis();
      holdHandled = false;
      if (current == SCREEN_DECIDE) decisionArmed = true;
      else onPress();
    } else if (current == SCREEN_DECIDE && decisionArmed && !holdHandled) {
      decide(true);                                    // released before HOLD_MS: keep
    }
  }
  if (current == SCREEN_DECIDE && decisionArmed && lastStable && !holdHandled
      && millis() - pressStart >= HOLD_MS) {
    holdHandled = true;
    decide(false);                                     // held for HOLD_MS: discard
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
  logInit();
  Serial.println("ready: juice_device, gain 256x, int 4x, LED always on (off only during dark reads), "
                 "x measure 12, r measure 8, g gain, t integration, i scan, d dump log, n log status, E erase log; "
                 "button: blank, sample, then tap to keep (stored in flash) or hold 1.5 s to discard");
  logStatus();
  if (oledOk) drawScreen();
}

void loop() {
  if (Serial.available()) handleSerial();
  if (oledOk) pollButton();
}
