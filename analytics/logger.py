"""Subscribe to all bins and append readings to data/readings.csv"""
import csv, json, os, time, argparse
import paho.mqtt.client as mqtt

ap = argparse.ArgumentParser()
ap.add_argument("--host", default="localhost"); ap.add_argument("--port", type=int, default=1883)
ap.add_argument("--prefix", default="smartbin_demo_x7k2")
a = ap.parse_args()

os.makedirs("data", exist_ok=True)
path = "data/readings.csv"
new = not os.path.exists(path)
f = open(path, "a", newline=""); w = csv.writer(f)
if new: w.writerow(["timestamp", "id", "level", "dist", "temp", "hum"]); f.flush()

def on_message(c, u, m):
    try: d = json.loads(m.payload)
    except ValueError: return
    w.writerow([time.time(), d.get("id"), d.get("level"), d.get("dist"), d.get("temp"), d.get("hum")])
    f.flush(); print(d.get("id"), d.get("level"))

try: c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
except AttributeError: c = mqtt.Client()
c.on_message = on_message
c.connect(a.host, a.port, 60)
c.subscribe(f"{a.prefix}/+/data")
c.loop_forever()
