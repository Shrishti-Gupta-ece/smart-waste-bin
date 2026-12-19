<div align="center">

# Smart Waste Management & Bin Level Detection System

**IoT-based garbage bin monitoring with live dashboard, automatic alerts and cloud analytics**

![ESP32](https://img.shields.io/badge/MCU-ESP32-blue)
![MQTT](https://img.shields.io/badge/Protocol-MQTT-660066)
![Node-RED](https://img.shields.io/badge/Automation-Node--RED-8f0000)
![ThingSpeak](https://img.shields.io/badge/Cloud-ThingSpeak-2c7bb6)
![Wokwi](https://img.shields.io/badge/Simulation-Wokwi-green)
![PlatformIO](https://img.shields.io/badge/Build-PlatformIO-orange)
![Docker](https://img.shields.io/badge/Broker-Docker%20Mosquitto-2496ed)

![System overview](docs/screenshots/01-overview-flowchart.png)

</div>

---

## Table of Contents

1. [Overview](#overview)
2. [Key Features](#key-features)
3. [System Architecture](#system-architecture)
4. [Hardware and Wiring](#hardware-and-wiring)
5. [How It Works](#how-it-works)
6. [MQTT Interface](#mqtt-interface)
7. [Screenshots](#screenshots)
8. [Getting Started](#getting-started)
9. [Configuration Reference](#configuration-reference)
10. [Testing and Validation](#testing-and-validation)
11. [Project Structure](#project-structure)
12. [Troubleshooting](#troubleshooting)
13. [Security Notes](#security-notes)
14. [Roadmap](#roadmap)
15. [Author](#author)

---

## Overview

Overflowing garbage bins create health, hygiene and cost problems on campuses, in corporate parks and across cities. Fixed collection schedules waste fuel and labour because many bins are collected while still half empty, while others overflow before the truck arrives.

This project monitors the fill level of garbage bins with ultrasonic sensors, publishes the data in real time over MQTT, shows it on a live dashboard with a map, and notifies staff by e-mail when a bin is nearly full, so pickups can be planned only where they are needed.

The complete system runs in simulation with **Wokwi**: one ESP32 reads four HC-SR04 ultrasonic sensors, and each sensor represents one bin (BIN-001 to BIN-004).

**Objectives**

- Measure bin fill level automatically and continuously
- Deliver real-time updates to a dashboard
- Alert staff before overflow, without repeated alert spam
- Store data in the cloud for fill-rate analysis and route planning

**Industry relevance:** smart waste monitoring is used in Smart Cities, universities and corporate parks. Companies such as Enevo, Bigbelly and Ecube Labs deploy IoT sensors and analytics for the same purpose.

## Key Features

| Area | What it does |
|---|---|
| Sensing | 4 bins from a single ESP32 (HC-SR04 per bin, DHT22 for temperature and humidity) |
| Messaging | MQTT telemetry in JSON, per-bin online/offline status using MQTT Last Will |
| Dashboard | Map with colour-coded markers, level bars, battery and Wi-Fi info, hours-to-full forecast, Google Maps pickup route |
| Alerts | FULL alert at 80 %, cleared at 60 % (hysteresis), dashboard toast and e-mail, 2 h rate limit per bin |
| Automation | Node-RED flow with live trend chart, alert logic and ThingSpeak upload |
| Cloud | ThingSpeak channel with level, temperature, humidity and battery charts |
| Extras | Local Mosquitto broker in Docker, CSV logger, time-to-full script, AWS Lambda alert example |

## System Architecture

```
 HC-SR04 x4 + DHT22
        |
     ESP32 (Wokwi)  --MQTT-->  Broker (EMQX public, optional Mosquitto in Docker)
                                  |
                  +---------------+----------------+
                  |               |                |
          Web dashboard       Node-RED         analytics/
       (map, levels, ETA)  (chart, e-mail,    (CSV logger,
                            ThingSpeak)       time-to-full)
```

| Layer | Technology |
|---|---|
| Firmware | ESP32, Arduino framework, PlatformIO, PubSubClient, DHT sensor library |
| Simulation | Wokwi for VS Code |
| Messaging | MQTT, `broker.emqx.io` (optional Mosquitto bridge) |
| Dashboard | HTML, JavaScript, MQTT.js, Leaflet |
| Automation | Node-RED (`node-red-dashboard`, `node-red-node-email`) |
| Cloud | ThingSpeak, optional AWS Lambda and SNS |

## Hardware and Wiring

![Wokwi circuit](docs/screenshots/07-wokwi-circuit-4-bins.png)

| Component | Qty | Notes |
|---|---|---|
| ESP32 DevKit | 1 | Wi-Fi microcontroller |
| HC-SR04 ultrasonic sensor | 4 | One per bin, mounted in the lid facing down |
| DHT22 | 1 | Temperature and humidity |

| Bin | TRIG | ECHO |
|---|---|---|
| BIN-001 | GPIO 5 | GPIO 18 |
| BIN-002 | GPIO 19 | GPIO 21 |
| BIN-003 | GPIO 22 | GPIO 23 |
| BIN-004 | GPIO 25 | GPIO 26 |

- DHT22 data pin: GPIO 4, powered from 3V3
- HC-SR04 VCC: 5V, GND: GND
- **Real hardware:** the HC-SR04 ECHO pin outputs 5 V. Use a voltage divider (for example 1 kOhm + 2 kOhm) before the ESP32 input.

More detail: [docs/wiring.md](docs/wiring.md)

## How It Works

1. **Sense.** Each HC-SR04 measures the distance from the lid to the waste surface. The DHT22 adds temperature and humidity.
2. **Compute.** The ESP32 converts distance to fill level. Bin depth is 50 cm when empty and 5 cm when full:

   ```
   level % = (50 - distance) / (50 - 5) x 100      (clamped to 0-100)
   ```

3. **Publish.** Every 5 seconds each bin publishes one JSON message. Every bin has its own MQTT connection with a Last Will, so the dashboard can show online or offline per bin.
4. **Alert.** The alert logic uses two thresholds to avoid repeated messages:

   | Condition | Action |
   |---|---|
   | level >= 80 % (and not already alerted) | Retained `FULL` alert, dashboard toast, e-mail (max one per bin every 2 h) |
   | level <= 60 % | `CLEARED`, bin can alert again |

5. **Visualize.** The dashboard colours bins green (below 50 %), yellow (50 to 80 %) and red (80 % and above), and estimates hours-to-full from the recent fill-rate slope.
6. **Analyze.** Node-RED forwards BIN-001 readings to ThingSpeak (free plan limit: one update per 15 s) for storage and charts.

## MQTT Interface

The topic prefix used in this project is `smartbin_shrishti_2026`. The broker is public, so use your own unique prefix.

| Topic | Content |
|---|---|
| `<prefix>/BIN-00X/data` | JSON telemetry |
| `<prefix>/BIN-00X/status` | `online` or `offline` (retained, Last Will) |
| `<prefix>/BIN-00X/alert` | `{"type":"FULL"}` or `{"type":"CLEARED"}` (retained) |

Example telemetry message:

```json
{"id":"BIN-001","level":100.0,"dist_cm":5.0,"temp":24.0,"hum":40.0,"batt_v":3.58,"rssi":-68,"fault":false}
```

| Field | Meaning |
|---|---|
| `id` | Bin identifier |
| `level` | Fill level in % |
| `dist_cm` | Measured distance in cm |
| `temp`, `hum` | Temperature (deg C) and humidity (%) |
| `batt_v` | Battery voltage (fixed demo value in simulation) |
| `rssi` | Wi-Fi signal strength in dBm |
| `fault` | `true` if the DHT22 read failed |

## Screenshots

| | |
|---|---|
| ![Web dashboard](docs/screenshots/02-web-dashboard-map.png) **Web dashboard** with map, level bars, forecast and pickup route | ![Node-RED flow](docs/screenshots/03-nodered-flow.png) **Node-RED flow** with alert logic, e-mail and ThingSpeak upload |
| ![Wokwi serial output](docs/screenshots/04-wokwi-serial-output.png) **ESP32 serial output** with JSON for all four bins | ![Node-RED chart](docs/screenshots/05-nodered-dashboard-chart.png) **Node-RED dashboard** with live trend chart |
| ![ThingSpeak](docs/screenshots/06-thingspeak-channel.png) **ThingSpeak** channel with level, temperature, humidity and battery | ![E-mail alert](docs/screenshots/08-email-alert.png) **E-mail alert** when BIN-001 is full |

## Getting Started

### Prerequisites

- VS Code with the **PlatformIO** and **Wokwi** extensions (a Wokwi licence is needed for the VS Code simulator)
- Node.js, for Node-RED
- Python 3, optional, for analytics
- Docker Desktop, optional, for the local broker
- A Gmail account with an App Password (for e-mail alerts) and a ThingSpeak account

### 1. Clone

```bash
git clone https://github.com/<your-username>/smart-waste-bin.git
cd smart-waste-bin
```

### 2. Set the same prefix and broker everywhere

Use one unique prefix in `src/main.cpp`, `dashboard/index.html` and `node-red/flow.json`.

| Place | Broker setting |
|---|---|
| Firmware (`src/main.cpp`) | `broker.emqx.io`, port 1883 |
| Node-RED MQTT node | `broker.emqx.io`, port 1883 |
| Dashboard (`dashboard/index.html`) | `wss://broker.emqx.io:8084/mqtt` |

### 3. Run the simulation

1. Run PlatformIO **Build**.
2. Open `diagram.json` and press **Play** in the Wokwi simulator.
3. The terminal should show `BIN-00X MQTT connected` for all four bins, followed by JSON lines.
4. Click an HC-SR04 in Wokwi and move its distance slider to change that bin's level.

Keep the Wokwi tab visible. The simulator can pause in the background, and the bins will then appear offline.

### 4. Open the web dashboard

Open `dashboard/index.html` in a browser, or serve it locally:

```bash
cd dashboard
python -m http.server 8000
# open http://localhost:8000/index.html
```

All four bins should show **online** within a few seconds.

### 5. Node-RED (chart, alerts, ThingSpeak)

```bash
npm install -g --unsafe-perm node-red
node-red
```

1. Open `http://localhost:1880`, menu, **Manage palette**, install `node-red-dashboard` and `node-red-node-email`.
2. Menu, **Import**, select `node-red/flow.json`, and set the MQTT broker to `broker.emqx.io:1883`.
3. **E-mail node:** `smtp.gmail.com`, port 465, secure, your Gmail address, and a Gmail **App Password** (2-Step Verification is required). Do not use your normal password.
4. **Function node:** set `TS_KEY` to your ThingSpeak Write API Key.
5. Click **Deploy**. The live chart is at `http://localhost:1880/ui`.

### 6. ThingSpeak

Create a channel with these fields:

| Field | Data |
|---|---|
| Field 1 | Level (%) |
| Field 2 | Temperature |
| Field 3 | Humidity |
| Field 4 | Battery |

### 7. Optional extras

**Local broker with Docker**

```bash
docker-compose up -d
```

Mosquitto listens on 1883 (MQTT) and 9001 (WebSocket) and bridges `<prefix>/#` to EMQX. Set the dashboard to `ws://localhost:9001` and Node-RED to `localhost:1883` to use it.

**Analytics**

```bash
pip install -r requirements.txt
python analytics/mqtt_logger.py      # log readings to data/readings.csv
python analytics/time_to_full.py     # fill-rate forecast per bin
```

**Other:** `aws/lambda_alert.py` shows an IoT Core to Lambda to SNS alert path. `multi_bin_simulator.py` publishes fake bins and must **not** run together with Wokwi (the data would mix).

## Configuration Reference

| What | Where | Default |
|---|---|---|
| Topic prefix | `src/main.cpp`, `dashboard/index.html`, `node-red/flow.json` | `smartbin_shrishti_2026` |
| Bin depth, full and clear thresholds | `src/main.cpp` (`DEPTH_CM`, `FULL_AT`, `CLEAR_AT`) | 50 cm, 80 %, 60 % |
| Publish interval | `src/main.cpp` (`delay`) | 5 s |
| Dashboard broker URL | `dashboard/index.html` (`BROKER_WS`) | `wss://broker.emqx.io:8084/mqtt` |
| Offline timeout | `dashboard/index.html` (`STALE_MS`) | about 20 s |
| E-mail rate limit | Node-RED function node (`LIMIT`) | 2 hours per bin |
| ThingSpeak key | Node-RED function node (`TS_KEY`) | placeholder |
| Bin names and map coordinates | `dashboard/index.html` (`BINS`) | demo values |

## Testing and Validation

Level calculation checked against the Wokwi serial output (depth 50 cm, full at 5 cm):

| Bin | Distance (cm) | Expected level | Measured level |
|---|---|---|---|
| BIN-001 | 5.0 | 100 % | 100.0 % |
| BIN-002 | 44.0 | 13.3 % | 13.3 % |
| BIN-003 | 44.0 | 13.3 % | 13.3 % |
| BIN-004 | 47.0 | 6.7 % | 6.7 % |

Functional checks:

- [x] All four bins publish JSON and appear on the dashboard
- [x] Online and offline status per bin (MQTT Last Will)
- [x] FULL alert and e-mail when a bin reaches 80 %
- [x] Live chart in Node-RED
- [x] Readings stored in ThingSpeak
- [ ] Alert reset at 60 % verified with a slider sweep
- [ ] Hours-to-full forecast verified against a slow fill

More notes: [docs/testing.md](docs/testing.md)

## Project Structure

```
smart-waste-bin/
|-- src/main.cpp                ESP32 firmware (4 bins, MQTT, Last Will)
|-- diagram.json                Wokwi circuit
|-- wokwi.toml                  Wokwi configuration
|-- platformio.ini              PlatformIO environment and libraries
|-- dashboard/                  Web dashboards (index.html, dashboard-with-map.html)
|-- node-red/                   Node-RED flow (flow.json)
|-- mosquitto/                  Broker config (EMQX bridge)
|-- docker-compose.yml          Optional local Mosquitto broker
|-- analytics/                  CSV logger and time-to-full script
|-- aws/                        Lambda alert example
|-- simulator/                  Python bin simulator (not for use with Wokwi)
|-- data/                       Logged readings (git-ignored)
|-- docs/                       Wiring, testing, notes, screenshots
|   `-- screenshots/
`-- requirements.txt
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `MQTT failed rc=-2` in Wokwi | The simulator cannot reach the broker. Test with `Test-NetConnection broker.emqx.io -Port 1883`. If the hostname fails inside Wokwi, put the broker IP in `MQTT_HOST`. |
| Wokwi cannot reach `localhost` | Wokwi (free licence) reaches only public brokers. That is why the firmware uses EMQX and Docker is only an optional bridge. |
| Dashboard map shows "403 Access blocked" | OpenStreetMap blocks tiles for pages opened with `file://`. Use CARTO tiles or serve the page with `python -m http.server`. |
| Bins show offline | The Wokwi tab is hidden or stopped, or the prefix differs between firmware, dashboard and Node-RED. |
| `localhost:1880/ui` says "add some UI nodes" | Import `node-red/flow.json` and deploy. It contains the chart and toast nodes. |
| Alert text shows `undefined` | The bin id is missing in the payload. Use the provided firmware, which sends `"id"`. |
| No e-mail received | Check the Gmail App Password, the SMTP settings, the spam folder and the 2 h rate limit. |
| ThingSpeak result is `0` | ThingSpeak accepts one update per 15 s on the free plan. Wait and retry, and check the Write API Key. |

## Security Notes

- Never commit your Gmail App Password, ThingSpeak keys or `flows_cred.json`. Replace keys with placeholders before exporting a flow.
- EMQX is a public broker. Anyone can read the topics, so use a unique prefix and do not send sensitive data.

## Roadmap

- Real hardware node: IP65 enclosure in the lid, acrylic sensor shield, 5 V solar panel, TP4056 charger, 18650 cell
- Power saving with ESP32 deep sleep (15 minute wake-up)
- Gas sensor (MQ-135) for odour and decomposition monitoring
- LoRaWAN or NB-IoT for sites without Wi-Fi
- Authenticated MQTT with TLS
- Route optimisation across many bins and fill-rate prediction with machine learning

