#include <SoftwareSerial.h>

// Pin definitions (matching Team Preserver prototype)
SoftwareSerial mySerial(3, 2); // RX = Pin 3 (to SIM900A TX), TX = Pin 2 (to SIM900A RX)
#define trigPin 8
#define echoPin 9
const int redLed = 13;

// Configuration
const int TRIGGER_DISTANCE_CM = 20;
const char ALERT_PHONE[] = "+916205575120";

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600); // SIM900A UART at 9600 baud
  Serial.println("Home Security System initialized.");

  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(redLed, OUTPUT);
  digitalWrite(redLed, LOW);
  delay(100);
}

void loop() {
  long time_duration, distance_in_cm;

  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  // 30 ms timeout (~5 m max range) prevents blocking if no echo is returned
  time_duration = pulseIn(echoPin, HIGH, 30000);
  distance_in_cm = (time_duration == 0) ? 0 : (time_duration / 29 / 2);

  Serial.print(distance_in_cm);
  Serial.println(" cm");

  // Ignore 0 cm (timeout / no echo) so open space does not cause false alarms
  if (distance_in_cm > 0 && distance_in_cm <= TRIGGER_DISTANCE_CM) {
    digitalWrite(redLed, HIGH);
    Serial.println("Motion detected! Sending SMS and placing call...");

    // 1. Handshake with SIM900A
    mySerial.println("AT");
    updateSerial();
    delay(1000);

    // 2. Send SMS Alert
    mySerial.println("AT+CMGF=1"); // Text mode
    updateSerial();
    mySerial.print("AT+CMGS=\"");
    mySerial.print(ALERT_PHONE);
    mySerial.println("\"");
    updateSerial();
    mySerial.print("Security Alert: Motion detected at main door!");
    updateSerial();
    mySerial.write(26); // Ctrl+Z to transmit SMS
    updateSerial();

    // Wait for SIM900A to finish transmitting SMS before dialing
    delay(5000);

    // 3. Place Voice Call (trailing ';' is required for voice calls on SIM900A)
    mySerial.print("ATD");
    mySerial.print(ALERT_PHONE);
    mySerial.println(";");
    updateSerial();

    delay(30000); // Ring/stay connected for 30 seconds
    mySerial.println("ATH"); // Hang up
    updateSerial();
  } else {
    digitalWrite(redLed, LOW);
  }

  delay(1000);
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
