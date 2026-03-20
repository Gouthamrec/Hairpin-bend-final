#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "Goutham";
const char* password = "goutham@18092006";

const char* server = "http://10.15.190.39:5000/ultrasonic";

#define TRIG 5
#define ECHO 18

void setup() {

  Serial.begin(115200);

  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);

  WiFi.begin(ssid, password);

  while(WiFi.status() != WL_CONNECTED){
    delay(500);
    Serial.print(".");
  }

  Serial.println("WiFi Connected");
}

float getDistance(){

  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);

  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);

  long duration = pulseIn(ECHO, HIGH);

  float distance = duration * 0.034 / 2;

  return distance;
}

void loop(){

  float distance = getDistance();

  Serial.println(distance);

  if(WiFi.status() == WL_CONNECTED){

    HTTPClient http;

    http.begin(server);

    http.addHeader("Content-Type","application/json");

    String json = "{\"distance\":" + String(distance) + "}";

    int code = http.POST(json);

    http.end();
  }

  delay(1000);
}