"""Simulates extra smart bins (BIN-002..BIN-00N) publishing to the same MQTT topics
as the ESP32 node, so the dashboard shows a multi-bin network.

Setup:   pip install paho-mqtt
Run:     python multi_bin_simulator.py smartbin_demo_CHANGE_ME
(use the same prefix as TOPIC_PREFIX in main.cpp and the dashboard)
"""
import json, random, sys, time
import paho.mqtt.client as mqtt

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "smartbin_demo_CHANGE_ME"
HOST, PORT, INTERVAL = "broker.hivemq.com", 1883, 5
FULL, CLEAR = 80.0, 60.0

# id: [start level %, fill rate % per cycle]
bins = {"BIN-002": [20.0, 1.2], "BIN-003": [55.0, 2.0], "BIN-004": [5.0, 0.6]}
latched = {b: False for b in bins}

def make_client(bin_id):
    try:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"sim-{bin_id}-{random.randint(0, 9999)}")
    except AttributeError:                      # paho-mqtt 1.x
        c = mqtt.Client(client_id=f"sim-{bin_id}-{random.randint(0, 9999)}")
    c.will_set(f"{PREFIX}/{bin_id}/status", "offline", qos=1, retain=True)
    c.connect(HOST, PORT, 60)
    c.loop_start()
    c.publish(f"{PREFIX}/{bin_id}/status", "online", qos=1, retain=True)
    return c

clients = {b: make_client(b) for b in bins}
print(f"Simulating {list(bins)} on prefix '{PREFIX}'. Ctrl+C to stop.")

try:
    while True:
        for b, (level, rate) in bins.items():
            level = min(100.0, level + rate * random.uniform(0.5, 1.5))
            if level >= 100:                    # truck emptied the bin
                level = random.uniform(0, 5)
            bins[b][0] = level
            depth = 50.0
            dist = depth - (level / 100.0) * (depth - 5.0)
            payload = {"id": b, "level": round(level, 1), "dist_cm": round(dist, 1),
                       "temp": round(random.uniform(22, 32), 1), "hum": round(random.uniform(40, 70), 1),
                       "batt_v": round(random.uniform(3.7, 4.1), 2), "rssi": random.randint(-85, -55), "fault": False}
            c = clients[b]
            c.publish(f"{PREFIX}/{b}/data", json.dumps(payload))
            if level >= FULL and not latched[b]:
                c.publish(f"{PREFIX}/{b}/alert", json.dumps({"type": "FULL"}), retain=True); latched[b] = True
            elif level <= CLEAR and latched[b]:
                c.publish(f"{PREFIX}/{b}/alert", json.dumps({"type": "CLEARED"}), retain=True); latched[b] = False
            print(f"{b}: {level:5.1f}%")
        time.sleep(INTERVAL)
except KeyboardInterrupt:
    for b, c in clients.items():
        c.publish(f"{PREFIX}/{b}/status", "offline", qos=1, retain=True)
        c.loop_stop(); c.disconnect()
    print("Stopped.")
