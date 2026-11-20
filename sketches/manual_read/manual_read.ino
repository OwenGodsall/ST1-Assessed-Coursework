#include <Wire.h>
#include <Adafruit_AS7343.h>

const uint8_t LED_PIN = 7;
const uint16_t SETTLE_MS = 200;   // let the LED and sensor settle after switching

Adafruit_AS7343 as7343;

const as7343_channel_t CHANNELS[] = {
  AS7343_CHANNEL_F1, AS7343_CHANNEL_F2, AS7343_CHANNEL_F3, AS7343_CHANNEL_F4,
  AS7343_CHANNEL_F5, AS7343_CHANNEL_F6, AS7343_CHANNEL_F7, AS7343_CHANNEL_F8
};
const char *NAMES[] = {"F1_405", "F2_425", "F3_475", "F4_515",
                       "F5_550", "F6_640", "F7_690", "F8_745"};
const uint8_t N = 8;

const as7343_gain_t GAINS[] = {AS7343_GAIN_64X, AS7343_GAIN_128X, AS7343_GAIN_256X};
const char *GAIN_NAMES[] = {"64x", "128x", "256x"};
uint8_t gainIdx = 2;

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

bool readBands(uint16_t *out) {
  uint16_t raw[18];
  if (!as7343.readAllChannels(raw)) return false;
  for (uint8_t i = 0; i < N; i++) out[i] = as7343.readChannel(CHANNELS[i]);
  return true;
}

void measure() {
  uint16_t dark[N], lit[N];

  digitalWrite(LED_PIN, LOW);
  delay(SETTLE_MS);
  if (!readBands(dark)) { Serial.println("error: dark read failed"); return; }

  digitalWrite(LED_PIN, HIGH);
  delay(SETTLE_MS);
  if (!readBands(lit)) { Serial.println("error: lit read failed"); return; }
  digitalWrite(LED_PIN, LOW);

  Serial.print("gain,"); Serial.println(GAIN_NAMES[gainIdx]);
  Serial.println("band,dark,lit,net,flag");
  for (uint8_t i = 0; i < N; i++) {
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
  as7343.setASTEP(999);   // integration of about 280 ms per cycle
  applyGain();
  Serial.println("ready: 1 on, 0 off, i scan, r measure, g gain");
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  if      (c == '1') { digitalWrite(LED_PIN, HIGH); Serial.println("led on"); }
  else if (c == '0') { digitalWrite(LED_PIN, LOW);  Serial.println("led off"); }
  else if (c == 'i') scanI2C();
  else if (c == 'r') measure();
  else if (c == 'g') { gainIdx = (gainIdx + 1) % 3; applyGain(); }
}