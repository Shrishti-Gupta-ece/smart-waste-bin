# Wiring (ESP32 + 4x HC-SR04 + DHT22)

| Bin | TRIG | ECHO |
|---|---|---|
| BIN-001 | GPIO 5 | GPIO 18 |
| BIN-002 | GPIO 19 | GPIO 21 |
| BIN-003 | GPIO 22 | GPIO 23 |
| BIN-004 | GPIO 25 | GPIO 26 |

DHT22 data -> GPIO 4, VCC -> 3V3. HC-SR04 VCC -> 5V, GND -> GND.
**Real hardware:** ECHO outputs 5 V. Use a voltage divider (1k + 2k) before the ESP32 pin.
Bin depth 50 cm: empty = 50 cm, full = 5 cm. Level % = (50 - d) / 45 * 100.
