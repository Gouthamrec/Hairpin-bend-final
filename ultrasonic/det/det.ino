#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "Goutham";
const char* password = "goutham@18092006";

const char* server = "http://10.186.44.108:5000/ultrasonic";
#define TRIG 5
#define ECHO 18

void setup() {

  Serial.begin(115200);

  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);

  Serial.println("\nConnecting to WiFi...");
  WiFi.begin(ssid, password);

  while(WiFi.status() != WL_CONNECTED){
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi Connected!");
  Serial.print("ESP32 IP Address: ");
  Serial.println(WiFi.localIP());

  Serial.print("Sending data to server: ");
  Serial.println(server);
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

  Serial.print("Distance: ");
  Serial.print(distance);
  Serial.println(" cm");

  if(WiFi.status() == WL_CONNECTED){

    HTTPClient http;

    http.begin(server);

    http.addHeader("Content-Type","application/json");

    String json = "{\"distance\":" + String(distance) + "}";

    Serial.print("Sending JSON: ");
    Serial.println(json);

    int code = http.POST(json);

    Serial.print("Server Response Code: ");
    Serial.println(code);

    http.end();
  }

  delay(1000);
}