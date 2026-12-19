"""Logs every bin reading to data/readings.csv.   python analytics/mqtt_logger.py [prefix]"""
import csv, json, os, sys, time
import paho.mqtt.client as mqtt

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "smartbin_shrishti_2026"
HOST, PORT = "localhost", 1883            # or broker.hivemq.com
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "readings.csv")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
new = not os.path.exists(OUT)
f = open(OUT, "a", newline=""); w = csv.writer(f)
if new: w.writerow(["ts", "bin", "level", "dist_cm", "temp", "hum", "batt_v"])

def on_message(c, u, m):
    try: d = json.loads(m.payload)
    except ValueError: return
    w.writerow([int(time.time()), d.get("id"), d.get("level"), d.get("dist_cm"), d.get("temp"), d.get("hum"), d.get("batt_v")])
    f.flush(); print(d.get("id"), d.get("level"))

try: c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
except AttributeError: c = mqtt.Client()
c.on_message = on_message
c.connect(HOST, PORT, 60)
c.subscribe(f"{PREFIX}/+/data")
c.loop_forever()
