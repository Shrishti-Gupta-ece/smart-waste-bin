"""MQTT -> ThingSpeak bridge (works with the simulator or real bins).
ThingSpeak free tier = ~1 update / 15 s per channel, so one channel carries ONE bin.
Usage: python analytics/thingspeak_bridge.py --bin bin01 --key YOUR_WRITE_API_KEY [--host broker.hivemq.com]
Channel fields: 1=level 2=temp 3=hum 4=distance
"""
import argparse, json, time, urllib.parse, urllib.request
import paho.mqtt.client as mqtt

ap = argparse.ArgumentParser()
ap.add_argument("--bin", default="bin01"); ap.add_argument("--key", required=True)
ap.add_argument("--host", default="localhost"); ap.add_argument("--port", type=int, default=1883)
ap.add_argument("--prefix", default="smartbin_demo_x7k2")
ap.add_argument("--interval", type=float, default=16.0)
a = ap.parse_args()

latest = {}
def on_message(c, u, m):
    try: latest.update(json.loads(m.payload))
    except ValueError: pass

try: c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
except AttributeError: c = mqtt.Client()
c.on_message = on_message
c.connect(a.host, a.port, 60)
c.subscribe(f"{a.prefix}/{a.bin}/data")
c.loop_start()
print(f"Bridging {a.prefix}/{a.bin}/data -> ThingSpeak every {a.interval}s (Ctrl+C to stop)")
while True:
    time.sleep(a.interval)
    if not latest: print("waiting for data..."); continue
    params = {"api_key": a.key}
    for n, k in enumerate(["level", "temp", "hum", "dist"], start=1):
        if latest.get(k) is not None: params[f"field{n}"] = latest[k]
    try:
        r = urllib.request.urlopen("https://api.thingspeak.com/update", urllib.parse.urlencode(params).encode(), timeout=10)
        print("ThingSpeak entry id:", r.read().decode(), "(0 = rejected / rate-limited)")
    except Exception as e:
        print("ThingSpeak error:", e)
