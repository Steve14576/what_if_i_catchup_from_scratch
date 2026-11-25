// 第12讲：UNO R3 的 A0 电位器读数。依据 Arduino 官方 AnalogReadSerial。
// 串口监视器选择 9600。未在本课程上板测试；接线见讲义任务A。
void setup() {
  Serial.begin(9600);
}

void loop() {
  int sensorValue = analogRead(A0);
  Serial.println(sensorValue);
  delay(100);
}
