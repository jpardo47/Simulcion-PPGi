// ESP32 PPG Firmware Template
// Sends: "adc660,adc940\n" at 250 Hz over Serial

#define LED_660_PIN  25
#define LED_940_PIN  26
#define PD_660_PIN   34
#define PD_940_PIN   35
#define SAMPLE_RATE  250  // Hz

unsigned long lastSample = 0;
const unsigned long interval = 1000000 / SAMPLE_RATE;  // microseconds

void setup() {
  Serial.begin(115200);
  pinMode(LED_660_PIN, OUTPUT);
  pinMode(LED_940_PIN, OUTPUT);
  digitalWrite(LED_660_PIN, LOW);
  digitalWrite(LED_940_PIN, LOW);
}

void loop() {
  unsigned long now = micros();
  if (now - lastSample >= interval) {
    lastSample = now;

    // 660 nm measurement
    digitalWrite(LED_660_PIN, HIGH);
    delayMicroseconds(100);
    int adc660 = analogRead(PD_660_PIN);
    digitalWrite(LED_660_PIN, LOW);

    // 940 nm measurement
    digitalWrite(LED_940_PIN, HIGH);
    delayMicroseconds(100);
    int adc940 = analogRead(PD_940_PIN);
    digitalWrite(LED_940_PIN, LOW);

    Serial.print(adc660);
    Serial.print(",");
    Serial.println(adc940);
  }
}
