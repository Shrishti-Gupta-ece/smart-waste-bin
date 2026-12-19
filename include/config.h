#pragma once
// ===================== USER CONFIGURATION =====================
// --- Identity ---
#define BIN_ID            "bin01"          // unique per bin -> topic smartbin/bin01/data
#define BIN_LAT           21.2514          // bin location (for the map)
#define BIN_LON           81.6296

// --- WiFi / MQTT ---
#define WIFI_SSID         "Your_SSID"
#define WIFI_PASS         "Your_Password"
#define MQTT_HOST         "broker.hivemq.com"  // public test broker; use your own Mosquitto (see docker-compose.yml)
#define MQTT_PORT         1883
#define MQTT_USER         ""               // leave empty for anonymous
#define MQTT_PASS         ""
#define TOPIC_PREFIX      "smartbin_demo_x7k2"  // make unique on a public broker!

// --- Bin geometry (cm) ---
#define BIN_DEPTH_CM      30.0f   // sensor to empty bin floor  => 0 % full
#define FULL_DISTANCE_CM  5.0f    // sensor to waste surface when full => 100 % full

// --- Alert logic (with hysteresis) ---
#define ALERT_ON_PCT      80.0f
#define ALERT_OFF_PCT     70.0f

// --- Pins ---
#define TRIG_PIN          5
#define ECHO_PIN          18      // through 1k/2k voltage divider!
#define DHT_PIN           4
#define MQ_PIN            34
#define LED_PIN           2       // onboard LED / external alert LED (via resistor)
#define BUZZER_PIN        -1      // set a GPIO to enable, -1 = disabled

// --- Optional sensors ---
#define USE_DHT           1
#define DHT_TYPE          DHT11
#define USE_MQ135         0

// --- Optional cloud integrations ---
// ThingSpeak (Step 6): fields 1=level 2=temp 3=hum 4=distance 5=gas
#define USE_THINGSPEAK    0
#define THINGSPEAK_API_KEY "YOUR_WRITE_API_KEY"
#define THINGSPEAK_MIN_INTERVAL_MS 20000UL   // free tier allows ~1 update / 15 s
// Blynk (Step 5, option B): V1=level V2=temp V3=hum V4=alert(0/1)
#define USE_BLYNK         0
#define BLYNK_TOKEN       "YOUR_BLYNK_TOKEN"
#define BLYNK_MIN_INTERVAL_MS 10000UL

// --- Timing / power ---
#define PUBLISH_INTERVAL_MS 5000UL    // continuous mode
#define USE_DEEP_SLEEP      0         // 1 = wake every SLEEP_MINUTES (field deployment)
#define SLEEP_MINUTES       15
