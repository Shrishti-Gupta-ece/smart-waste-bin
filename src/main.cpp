#include <WiFi.h>
#include <PubSubClient.h>
#include "DHT.h"

#define DHTPIN 4
#define DHTTYPE DHT22
#define NBINS 4

const char* ssid = "Wokwi-GUEST";
const char* pass = "";
const char* MQTT_HOST = "34.243.217.54";   // Wokwi can only reach public brokers
const char* PREFIX = "smartbin_shrishti_2026"; // keep same everywhere

const float DEPTH_CM = 50.0;                   // empty bin = 50 cm, full = 5 cm
const float FULL_AT = 80.0, CLEAR_AT = 60.0;

const char* IDS[NBINS]  = {"BIN-001", "BIN-002", "BIN-003", "BIN-004"};
const int TRIGS[NBINS]  = {5, 19, 22, 25};
const int ECHOS[NBINS]  = {18, 21, 23, 26};
const float BATT[NBINS] = {3.58, 3.91, 4.05, 3.77};

DHT dht(DHTPIN, DHTTYPE);
WiFiClient wc[NBINS];
PubSubClient mq[NBINS];
bool latched[NBINS] = {false, false, false, false};

String topic(int i, const char* leaf) {
  return String(PREFIX) + "/" + IDS[i] + "/" + leaf;
}

void connectWiFi() {
  WiFi.begin(ssid, pass);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\nWiFi connected");
}

void ensureMqtt(int i) {
  if (mq[i].connected()) return;
  String cid = String("esp-") + IDS[i] + "-" + String(random(0xffff), HEX);
  String st = topic(i, "status");
  if (mq[i].connect(cid.c_str(), st.c_str(), 1, true, "offline")) {
    mq[i].publish(st.c_str(), "online", true);
    Serial.printf("%s MQTT connected\n", IDS[i]);
  } else {
    Serial.printf("%s MQTT failed rc=%d\n", IDS[i], mq[i].state());
  }
}

float readDistance(int i) {
  digitalWrite(TRIGS[i], LOW); delayMicroseconds(2);
  digitalWrite(TRIGS[i], HIGH); delayMicroseconds(10);
  digitalWrite(TRIGS[i], LOW);
  long d = pulseIn(ECHOS[i], HIGH, 30000);
  if (d == 0) return DEPTH_CM;
  return d * 0.034 / 2;
}

void setup() {
  Serial.begin(115200);
  dht.begin();
  for (int i = 0; i < NBINS; i++) {
    pinMode(TRIGS[i], OUTPUT);
    pinMode(ECHOS[i], INPUT);
    mq[i].setClient(wc[i]);
    mq[i].setServer(MQTT_HOST, 1883);
    mq[i].setBufferSize(512);
  }
  connectWiFi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();

  float t = dht.readTemperature();
  float h = dht.readHumidity();
  bool fault = isnan(t) || isnan(h);
  if (isnan(t)) t = 0;
  if (isnan(h)) h = 0;

  for (int i = 0; i < NBINS; i++) {
    ensureMqtt(i);
    if (!mq[i].connected()) continue;
    mq[i].loop();

    float dist = readDistance(i);
    float level = (DEPTH_CM - dist) / (DEPTH_CM - 5.0) * 100.0;
    level = constrain(level, 0, 100);

    char payload[256];
    snprintf(payload, sizeof(payload),
      "{\"id\":\"%s\",\"level\":%.1f,\"dist_cm\":%.1f,\"temp\":%.1f,\"hum\":%.1f,"
      "\"batt_v\":%.2f,\"rssi\":%d,\"fault\":%s}",
      IDS[i], level, dist, t + i * 0.7, h, BATT[i], WiFi.RSSI(),
      fault ? "true" : "false");
    mq[i].publish(topic(i, "data").c_str(), payload);
    Serial.println(payload);

    if (level >= FULL_AT && !latched[i]) {
      mq[i].publish(topic(i, "alert").c_str(), "{\"type\":\"FULL\"}", true);
      latched[i] = true;
    } else if (level <= CLEAR_AT && latched[i]) {
      mq[i].publish(topic(i, "alert").c_str(), "{\"type\":\"CLEARED\"}", true);
      latched[i] = false;
    }
  }
  delay(5000);
}
