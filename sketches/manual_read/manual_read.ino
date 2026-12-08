#include <Wire.h>
#include <Adafruit_AS7343.h>

const uint8_t LED_PIN = 7;
const uint16_t SETTLE_MS = 200;   // let the LED and sensor settle after switching

Adafruit_AS7343 as7343;

// First 8 entries are the F1 to F8 bands used by 'r'; all 12 are used by 'x'.
const as7343_channel_t CHANNELS[] = {
  AS7343_CHANNEL_F1, AS7343_CHANNEL_F2, AS7343_CHANNEL_F3, AS7343_CHANNEL_F4,
  AS7343_CHANNEL_F5, AS7343_CHANNEL_F6, AS7343_CHANNEL_F7, AS7343_CHANNEL_F8,
  AS7343_CHANNEL_FZ, AS7343_CHANNEL_FY, AS7343_CHANNEL_FXL, AS7343_CHANNEL_NIR
};
const char *NAMES[] = {"F1_405", "F2_425", "F3_475", "F4_515",
                       "F5_550", "F6_640", "F7_690", "F8_745",
                       "FZ_450", "FY_555", "FXL_600", "NIR_855"};
const uint8_t N_R = 8;    // bands reported by 'r'
const uint8_t N_X = 12;   // bands reported by 'x'
const uint8_t N_MAX = 12;

const as7343_gain_t GAINS[] = {AS7343_GAIN_64X, AS7343_GAIN_128X, AS7343_GAIN_256X};
const char *GAIN_NAMES[] = {"64x", "128x", "256x"};
uint8_t gainIdx = 2;

// Integration presets: ATIME stays at 100 and ASTEP = 1000 * k - 1, so the
// integration time per cycle is (101)(ASTEP + 1) x 2.78 us, about 281 ms x k.
const uint16_t INT_ASTEP[] = {999, 1999, 3999, 7999};
const uint8_t INT_MULT[] = {1, 2, 4, 8};
const char *INT_NAMES[] = {"1x", "2x", "4x", "8x"};
uint8_t intIdx = 0;
bool ledHeld = false;     // set by '1' and '0'; the LED is restored to this state after each reading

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

// Replaces as7343.readAllChannels(), whose internal wait is fixed at 1000 ms.
// One 18-channel read is three integration cycles (about 843 ms at 1x), so
// that fixed wait would fail at 2x and above. This does the same start, wait
// for AVALID and stop sequence with a wait that scales with the integration
// time, then reads the latched data with readChannel().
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

// Dark then lit reading of the first n bands. 'r' uses n = 8, 'x' uses n = 12.
void measure(uint8_t n) {
  uint16_t dark[N_MAX], lit[N_MAX];

  digitalWrite(LED_PIN, LOW);
  delay(SETTLE_MS);
  if (!readBands(dark, n)) { Serial.println("error: dark read failed"); return; }

  digitalWrite(LED_PIN, HIGH);
  delay(SETTLE_MS);
  if (!readBands(lit, n)) { Serial.println("error: lit read failed"); return; }
  digitalWrite(LED_PIN, ledHeld ? HIGH : LOW);   // leave the LED as '1' or '0' set it

  Serial.print("gain,"); Serial.print(GAIN_NAMES[gainIdx]);
  Serial.print(",int_"); Serial.println(INT_NAMES[intIdx]);
  Serial.println("band,dark,lit,net,flag");
  for (uint8_t i = 0; i < n; i++) {
    long net = (long)lit[i] - (long)dark[i];
    const char *flag = (lit[i] >= 65000) ? "saturated" : (net < 50 ? "weak" : "ok");
    Serial.print(NAMES[i]); Serial.print(',');
    Serial.print(dark[i]);  Serial.print(',');
    Serial.print(lit[i]);   Serial.print(',');
    Serial.print(net);      Serial.print(',');
    Serial.println(flag);
  }
  Serial.println("end");
}

void applyGain() {
  as7343.setGain(GAINS[gainIdx]);
  Serial.print("gain "); Serial.println(GAIN_NAMES[gainIdx]);
}

void applyIntegration() {
  as7343.setATIME(100);
  as7343.setASTEP(INT_ASTEP[intIdx]);
  Serial.print("int "); Serial.println(INT_NAMES[intIdx]);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Wire.begin();

  if (!as7343.begin()) {
    Serial.println("as7343 not found: check wiring (3V3, GND, A4, A5)");
    while (true) delay(1000);
  }
  as7343.setATIME(100);
  as7343.setASTEP(INT_ASTEP[intIdx]);   // 1x: about 281 ms per cycle
  applyGain();
  Serial.println("ready: 1 on, 0 off, i scan, r measure 8, x measure 12, g gain, t integration");
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if      (c == '1') { ledHeld = true;  digitalWrite(LED_PIN, HIGH); Serial.println("led on"); }
  else if (c == '0') { ledHeld = false; digitalWrite(LED_PIN, LOW);  Serial.println("led off"); }
  else if (c == 'i') scanI2C();
  else if (c == 'r') measure(N_R);
  else if (c == 'x') measure(N_X);
  else if (c == 'g') { gainIdx = (gainIdx + 1) % 3; applyGain(); }
  else if (c == 't') { intIdx = (intIdx + 1) % 4; applyIntegration(); }
}