# Viva / interview Q&A
**Q: Objective?** Monitor bin fill levels automatically with IoT sensors and alert staff for timely pickup, preventing overflow and cutting fuel/labour.
**Q: Sensor?** HC-SR04 ultrasonic: distance = (echo time x 0.0343) / 2. Mounted in the lid facing down; distance shrinks as the bin fills.
**Q: Microcontroller?** ESP32 (built-in WiFi, deep sleep, more power than NodeMCU/Arduino; the same logic runs on NodeMCU ESP8266).
**Q: Why MQTT?** Lightweight publish/subscribe, QoS, retained messages and Last Will; ideal for many low-power nodes.
**Q: Dashboard?** Node-RED (gauge, trends, map, table); Blynk and ThingSpeak are supported as alternatives.
**Q: Why a 1k/2k divider on ECHO?** HC-SR04 outputs 5 V but ESP32 GPIOs tolerate 3.3 V.
**Q: How do you handle noisy readings?** Median of 5 samples, pulseIn timeout, ignore < 2 cm blind zone.
**Q: Why hysteresis (80 % on / 70 % off)?** Prevents alert flapping and notification spam when the level hovers near the threshold.
**Q: How is the route optimised?** Nearest-neighbour over full bins, exported as a Google Maps link; time-to-full uses linear regression of level vs time.
**Q: Battery life?** Deep sleep wakes every 15 min; solar + TP4056 + 18650 keeps it running outdoors.
**Q: Security?** Demo uses a public broker; production needs a private broker with TLS and username/password.
**Q: Future work?** LoRaWAN, GPS tracking, fire/tilt detection, ML fill prediction, OR-Tools route optimisation.
