// Button-driven reading with on-device absorbance, for the AS7343 juice rig, with OLED display.
// Everything is calculated on the device. The computer only receives and saves the serial
// output (src/capture-serial.ps1). The computer is not needed to take readings.
//
// Button:
//   Tap (under 1.5 s): take one dark/lit reading on the current screen (BLANK or SAMPLE).
//   Hold 1.5 s to 4 s, then release: switch between BLANK and SAMPLE.
//   Hold 4 s or more, then release: clear all readings and start again on BLANK.
//
// Per run of the same kind (BLANK or SAMPLE), the first reading is not used, as in the
// earlier logger. Absorbance per band is -log10(mean sample net / mean blank net), using
// all kept readings so far. A band is excluded if any kept reading is weak or saturated.
//
// Fixed settings: 256x gain, 4x integration (ATIME 100, ASTEP 3999, about 1123 ms per cycle).
// Libraries (Library Manager): "Adafruit AS7343", "Adafruit SSD1306", "Adafruit GFX Library".
// Wiring: OLED SDA/SCL on A4/A5, powered from 3.3V (not 5V). Button on D6 as in
// oled_screen_test.ino (BUTTON_ACTIVE_LOW false: the button module outputs HIGH when pressed).
// LED on D7 is lit only during the lit half of a reading.
//
// Serial output (115200 baud), one block per reading:
//   reading,<blank|sample>,<index>,<kept 0 or 1>
//   gain,256x,int_4x
//   band,dark,lit,net,flag
//   <12 band rows>
//   end
// After each kept sample reading, when a blank exists:
//   absorbance,<band>,<value or excluded>   (12 lines)
//   end
// Other lines: mode,<blank|sample>, cleared, error: ..., ready: ...

#include <Wire.h>
#include <Adafruit_AS7343.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const uint8_t LED_PIN = 7;
const uint8_t BUTTON_PIN = 6;
const bool BUTTON_ACTIVE_LOW = false;
const uint8_t OLED_ADDR = 0x3C;
const uint16_t SETTLE_MS = 200;        // let the LED and sensor settle after switching
const uint16_t ASTEP_4X = 3999;        // 4x integration with ATIME 100
const unsigned long DEBOUNCE_MS = 40;
const unsigned long SWITCH_MS = 1500;  // hold at least this long to switch screen
const unsigned long CLEAR_MS = 4000;   // hold at least this long to clear
const uint16_t SATURATED = 65000;
const long WEAK_NET = 50;
const uint8_t N_BANDS = 12;

Adafruit_AS7343 as7343;
Adafruit_SSD1306 display(128, 64, &Wire, -1);

// The 12 bands, in the order the logger expects (same as manual_read.ino 'x').
const as7343_channel_t CHANNELS[] = {
  AS7343_CHANNEL_F1, AS7343_CHANNEL_F2, AS7343_CHANNEL_F3, AS7343_CHANNEL_F4,
  AS7343_CHANNEL_F5, AS7343_CHANNEL_F6, AS7343_CHANNEL_F7, AS7343_CHANNEL_F8,
  AS7343_CHANNEL_FZ, AS7343_CHANNEL_FY, AS7343_CHANNEL_FXL, AS7343_CHANNEL_NIR
};
const char *NAMES[] = {"F1_405", "F2_425", "F3_475", "F4_515",
                       "F5_550", "F6_640", "F7_690", "F8_745",
                       "FZ_450", "FY_555", "FXL_600", "NIR_855"};

// Bands shown on the OLED: F2 425, F3 475, F4 515, F6 640 nm.
const uint8_t SHOWN[] = {1, 2, 3, 5};

enum Mode { MODE_BLANK, MODE_SAMPLE };
Mode mode = MODE_BLANK;

int8_t lastKind = -1;                  // kind of the previous reading: 0 blank, 1 sample, -1 none
uint16_t nBlankRead = 0, nSampleRead = 0;    // all readings, for the index
uint16_t nBlankKept = 0, nSampleKept = 0;    // readings used for statistics
long sumBlank[N_BANDS], sumSample[N_BANDS];  // sums of kept net counts per band
bool badBlank[N_BANDS], badSample[N_BANDS];  // a kept reading was weak or saturated
char message[22] = "";

bool buttonDown() {
  bool raw = digitalRead(BUTTON_PIN);
  return BUTTON_ACTIVE_LOW ? !raw : raw;
}

// Replaces as7343.readAllChannels(), whose internal wait is fixed at 1000 ms.
// Same sequence as manual_read.ino: start, wait for AVALID, stop, read channels.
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
  for (uint8_t i = 0; i < N_BANDS; i++) out[i] = as7343.readChannel(CHANNELS[i]);
  as7343.stopMeasurement();
  return true;
}

// Absorbance of band i from the kept readings so far. Returns false if it cannot be calculated.
bool absorbanceOf(uint8_t i, float &A) {
  if (nBlankKept == 0 || nSampleKept == 0 || badBlank[i] || badSample[i]) return false;
  float meanBlank = (float)sumBlank[i] / nBlankKept;
  float meanSample = (float)sumSample[i] / nSampleKept;
  if (meanBlank <= 0 || meanSample <= 0) return false;
  A = -log10(meanSample / meanBlank);
  return true;
}

// Writes A to two decimal places, for the OLED.
void formatA(char *buf, size_t n, float A) {
  long h = lround(fabs(A) * 100.0f);
  snprintf(buf, n, "%s%ld.%02ld", (A < 0 && h != 0) ? "-" : "", h / 100, h % 100);
}

// Dark then lit reading. Updates the statistics and prints the block for the computer.
void takeReading() {
  uint16_t dark[N_BANDS], lit[N_BANDS];

  digitalWrite(LED_PIN, LOW);
  delay(SETTLE_MS);
  bool ok = readBands(dark);
  if (ok) {
    digitalWrite(LED_PIN, HIGH);
    delay(SETTLE_MS);
    ok = readBands(lit);
  }
  digitalWrite(LED_PIN, LOW);

  if (!ok) {
    Serial.println("error: read failed");
    strcpy(message, "Read failed");
    return;
  }

  bool isBlank = (mode == MODE_BLANK);
  int8_t kind = isBlank ? 0 : 1;
  bool kept = (kind == lastKind);       // first reading of each run is not used
  lastKind = kind;
  uint16_t index = isBlank ? ++nBlankRead : ++nSampleRead;

  Serial.print("reading,");
  Serial.print(isBlank ? "blank" : "sample");
  Serial.print(',');
  Serial.print(index);
  Serial.print(',');
  Serial.println(kept ? 1 : 0);
  Serial.println("gain,256x,int_4x");
  Serial.println("band,dark,lit,net,flag");

  uint8_t sat = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    long net = (long)lit[i] - (long)dark[i];
    const char *flag;
    bool bad = false;
    if (lit[i] >= SATURATED) { flag = "saturated"; sat++; bad = true; }
    else if (net < WEAK_NET) { flag = "weak"; bad = true; }
    else flag = "ok";

    if (kept) {
      if (isBlank) {
        sumBlank[i] += net;
        if (bad) badBlank[i] = true;
      } else {
        sumSample[i] += net;
        if (bad) badSample[i] = true;
      }
    }

    Serial.print(NAMES[i]); Serial.print(',');
    Serial.print(dark[i]);  Serial.print(',');
    Serial.print(lit[i]);   Serial.print(',');
    Serial.print(net);      Serial.print(',');
    Serial.println(flag);
  }
  Serial.println("end");

  if (kept) {
    if (isBlank) nBlankKept++;
    else nSampleKept++;
  }

  if (!kept) strcpy(message, "Not used: first");
  else if (sat > 0) snprintf(message, sizeof(message), "Saved %u, %u sat", index, sat);
  else snprintf(message, sizeof(message), "Saved %u", index);

  // Absorbance after each kept sample, once a blank exists.
  if (!isBlank && kept && nBlankKept > 0) {
    for (uint8_t i = 0; i < N_BANDS; i++) {
      float A;
      Serial.print("absorbance,");
      Serial.print(NAMES[i]);
      Serial.print(',');
      if (absorbanceOf(i, A)) Serial.println(A, 3);
      else Serial.println("excluded");
    }
    Serial.println("end");
  }
}

void clearAll() {
  mode = MODE_BLANK;
  lastKind = -1;
  nBlankRead = nSampleRead = 0;
  nBlankKept = nSampleKept = 0;
  for (uint8_t i = 0; i < N_BANDS; i++) {
    sumBlank[i] = sumSample[i] = 0;
    badBlank[i] = badSample[i] = false;
  }
  strcpy(message, "Cleared");
  Serial.println("cleared");
}

void drawScreen() {
  char value[10];

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  display.setTextSize(2);
  display.setCursor(0, 0);
  display.println(mode == MODE_BLANK ? F("BLANK") : F("SAMPLE"));

  display.setTextSize(1);
  display.setCursor(0, 16);
  if (message[0]) display.print(message);
  else display.print(mode == MODE_BLANK ? F("Water in cuvette") : F("Juice in cuvette"));

  display.setCursor(0, 26);
  display.print(F("Blank "));
  display.print(nBlankKept);
  display.print(F("  Sample "));
  display.print(nSampleKept);

  // Absorbance, two bands per row. "--" until a blank and a sample are kept.
  for (uint8_t k = 0; k < 4; k++) {
    uint8_t i = SHOWN[k];
    float A;
    if (absorbanceOf(i, A)) formatA(value, sizeof(value), A);
    else strcpy(value, "--");
    display.setCursor((k % 2) * 64, 36 + (k / 2) * 10);
    display.print(&NAMES[i][3]);   // wavelength, for example "425" from "F2_425"
    display.print(' ');
    display.print(value);
  }

  display.setCursor(0, 56);
  display.print(F("Tap read  Hold switch"));

  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  pinMode(BUTTON_PIN, BUTTON_ACTIVE_LOW ? INPUT_PULLUP : INPUT);
  Wire.begin();

  if (!as7343.begin()) {
    Serial.println("as7343 not found: check wiring (3V3, GND, A4, A5)");
    while (true) delay(1000);
  }
  as7343.setATIME(100);
  as7343.setASTEP(ASTEP_4X);
  as7343.setGain(AS7343_GAIN_256X);

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println("OLED not found at 0x3C");
    while (true) delay(1000);
  }
  clearAll();
  drawScreen();
  Serial.println("ready: tap read, hold switch, hold 4 s clear");
}

void loop() {
  static bool lastRaw = false;
  static bool stable = false;
  static unsigned long changedAt = 0;
  static unsigned long pressedAt = 0;

  bool raw = buttonDown();
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = millis();
  }
  if (millis() - changedAt <= DEBOUNCE_MS || raw == stable) return;

  stable = raw;
  if (stable) {
    pressedAt = millis();
    return;
  }

  // Button released: the length of the press decides what happens.
  unsigned long held = millis() - pressedAt;
  if (held >= CLEAR_MS) {
    clearAll();
  } else if (held >= SWITCH_MS) {
    mode = (mode == MODE_BLANK) ? MODE_SAMPLE : MODE_BLANK;
    Serial.print("mode,");
    Serial.println(mode == MODE_BLANK ? "blank" : "sample");
    strcpy(message, mode == MODE_BLANK ? "Now BLANK" : "Now SAMPLE");
  } else {
    takeReading();
  }
  drawScreen();
}
