# Report talking points
- Problem: fixed-schedule collection wastes fuel/labour and causes overflow.
- Solution: demand-driven pickup using sensor data; optimize routes with time-to-full.
- Cost per node (approx): ESP32 400 + HC-SR04 80 + DHT11 100 + battery/solar/charger 500 + enclosure 200 = ~INR 1,300.
- Design choices: median filter (noise), hysteresis (alert spam), Last Will (node health), retained alerts (late subscribers), QoS 1.
- Future work: LoRaWAN, GPS, tilt/fire detection, route optimization (Google OR-Tools), ML fill prediction.

## Added features (matches project document steps)
Acknowledge + reminders, Telegram/webhook alerts, map with colored markers, Google Maps route (nearest-neighbour), time-to-full (linear regression), ThingSpeak/Blynk/AWS IoT options.
