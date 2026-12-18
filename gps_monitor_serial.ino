void setup() {
  Serial.begin(115200);   // hacia la computadora
  Serial1.begin(9600);    // GPS NEO-6M
}

void loop() {
  while (Serial1.available()) {
    Serial.write(Serial1.read());
  }
}