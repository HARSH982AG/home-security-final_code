#include <SoftwareSerial.h>

// Team Preserver — Home Security System (Wokwi & Hardware Ready)
// Hardware pins:
//   SIM900A TX -> Arduino Pin 3 (SoftwareSerial RX)
//   SIM900A RX -> Arduino Pin 2 (SoftwareSerial TX)
//   HC-SR04 TRIG -> Pin 8 | ECHO -> Pin 9
//   Red Alert LED -> Pin 13 | Optional Piezo Buzzer -> Pin 7

SoftwareSerial mySerial(3, 2);
#define trigPin 8
#define echoPin 9
const int redLed = 13;
const int buzzerPin = 7;

const int TRIGGER_DISTANCE_CM = 20;
const char ALERT_PHONE[] = "+916205575120";

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600);
  Serial.println("=== Team Preserver Home Security System ===");
  Serial.println("Move the HC-SR04 slider <= 20 cm to trigger SMS & Call alert!");

  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(redLed, OUTPUT);
  pinMode(buzzerPin, OUTPUT);
  digitalWrite(redLed, LOW);
  noTone(buzzerPin);
  delay(100);
}

void loop() {
  long time_duration, distance_in_cm;

  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  time_duration = pulseIn(echoPin, HIGH, 30000);
  distance_in_cm = (time_duration == 0) ? 0 : (time_duration / 29 / 2);

  Serial.print("Distance: ");
  Serial.print(distance_in_cm);
  Serial.println(" cm");

  if (distance_in_cm > 0 && distance_in_cm <= TRIGGER_DISTANCE_CM) {
    digitalWrite(redLed, HIGH);
    tone(buzzerPin, 2200, 300);
    Serial.println("[ALERT] Motion detected! Sending SMS & placing call via SIM900A...");

    sendAT("AT");
    delay(1000);
    sendAT("AT+CMGF=1");
    sendAT(String("AT+CMGS=\"") + ALERT_PHONE + "\"");
    mySerial.print("Security Alert: Motion detected at main door!");
    Serial.println("  SIM900A TX -> Security Alert: Motion detected at main door! <Ctrl+Z>");
    mySerial.write(26);
    updateSerial();

    delay(5000); // Wait for SMS delivery before dialing
    sendAT(String("ATD") + ALERT_PHONE + ";");
    Serial.println("  [CALL] Ringing owner phone...");
    delay(10000); // Shortened for quick Wokwi simulation (30000 ms on real hardware)
    sendAT("ATH");
    Serial.println("  [CALL] Hung up.");
  } else {
    digitalWrite(redLed, LOW);
    noTone(buzzerPin);
  }

  delay(1000);
}

void sendAT(const String &cmd) {
  mySerial.println(cmd);
  Serial.print("  SIM900A TX -> ");
  Serial.println(cmd);
  updateSerial();
}

void updateSerial() {
  delay(500);
  while (Serial.available()) {
    mySerial.write(Serial.read());
  }
  while (mySerial.available()) {
    Serial.write(mySerial.read());
  }
}
