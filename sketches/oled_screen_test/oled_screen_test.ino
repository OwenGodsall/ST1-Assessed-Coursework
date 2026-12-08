// OLED screen test: press the button to step through Blank, Sample and Detected screens.
// Display test only. No sensor reading and no classification. The juice name is a placeholder.
// Libraries (Library Manager): "Adafruit SSD1306" and "Adafruit GFX Library".
// Wiring: OLED SDA/SCL to the Nano 33 BLE I2C pins (A4 = SDA, A5 = SCL), power from 3.3V, not 5V.
// Button on D6 and GND (internal pull-up). For a Grove button module that outputs HIGH
// when pressed, set BUTTON_ACTIVE_LOW to false and remove the pull-up by using INPUT.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const uint8_t BUTTON_PIN = 6;
const bool BUTTON_ACTIVE_LOW = false;
const uint8_t OLED_ADDR = 0x3C;
const char* PLACEHOLDER_JUICE = "Apple";
const unsigned long DEBOUNCE_MS = 40;

Adafruit_SSD1306 display(128, 64, &Wire, -1);

enum Screen { SCREEN_BLANK, SCREEN_SAMPLE, SCREEN_DETECTED, SCREEN_COUNT };
Screen current = SCREEN_BLANK;

bool lastStable = false;
bool lastReading = false;
unsigned long lastChange = 0;

bool pressed() {
  bool raw = digitalRead(BUTTON_PIN);
  return BUTTON_ACTIVE_LOW ? !raw : raw;
}

void draw() {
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
    display.println(F("Juice in cuvette"));
    display.println(F("Press to measure"));
  } else {
    display.setTextSize(2);
    display.setCursor(0, 0);
    display.println(PLACEHOLDER_JUICE);
    display.println(F("detected"));
  }
  display.setTextSize(1);
  display.setCursor(0, 56);
  display.print(F("Screen "));
  display.print((int)current + 1);
  display.print(F("/"));
  display.print((int)SCREEN_COUNT);
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, BUTTON_ACTIVE_LOW ? INPUT_PULLUP : INPUT);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("OLED not found at 0x3C"));
    while (true) { delay(1000); }
  }
  draw();
}

void loop() {
  bool reading = pressed();
  if (reading != lastReading) {
    lastChange = millis();
    lastReading = reading;
  }
  if (millis() - lastChange > DEBOUNCE_MS && reading != lastStable) {
    lastStable = reading;
    if (lastStable) {
      current = (Screen)((current + 1) % SCREEN_COUNT);
      Serial.print(F("screen,"));
      Serial.println((int)current);
      draw();
    }
  }
}
