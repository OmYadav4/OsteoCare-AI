// Libraries: "Adafruit MPU6050" (install with its dependencies)
// Wiring: VCC->3V3, GND->GND, SDA->GPIO21, SCL->GPIO22
// Thigh sensor AD0->GND (0x68), shank sensor AD0->3V3 (0x69)
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 thigh, shank;

void send(Adafruit_MPU6050 &m) {
  sensors_event_t a, g, t;
  m.getEvent(&a, &g, &t);
  Serial.printf("%.3f,%.3f,%.3f,%.4f,%.4f,%.4f",
    a.acceleration.x, a.acceleration.y, a.acceleration.z,
    g.gyro.x, g.gyro.y, g.gyro.z);
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  while (!thigh.begin(0x68) || !shank.begin(0x69)) {
    Serial.println("Sensor not found");
    delay(1000);
  }
}

void loop() {
  send(thigh);
  Serial.print(",");
  send(shank);
  Serial.println();
  delay(18);  // about 50 Hz
}
