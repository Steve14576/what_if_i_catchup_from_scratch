// 第13讲低速核对：UNO R3、Adafruit ADS1115 QT、地址0x48。
// 核对依据：Adafruit_ADS1X15 2.5.0及Arduino AVR Boards 1.8.6。
// 这不是20次/秒采集程序；未目标编译、未上板验证，接线见讲义第9节。
#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;

void setup() {
  Serial.begin(9600);
  Wire.begin();
  ads.setGain(GAIN_TWOTHIRDS);
  ads.setDataRate(RATE_ADS1115_128SPS);
  if (!ads.begin(0x48)) {
    Serial.println("ADS init failed");
    while (1) { delay(1000); }
  }
}

void loop() {
  int16_t code;
  code = ads.readADC_SingleEnded(0);
  Serial.print("A0="); Serial.println(ads.computeVolts(code), 4);
  code = ads.readADC_SingleEnded(1);
  Serial.print("A1="); Serial.println(ads.computeVolts(code), 4);
  code = ads.readADC_SingleEnded(2);
  Serial.print("A2="); Serial.println(ads.computeVolts(code), 4);
  code = ads.readADC_SingleEnded(3);
  Serial.print("A3="); Serial.println(ads.computeVolts(code), 4);
  delay(1000);
}
