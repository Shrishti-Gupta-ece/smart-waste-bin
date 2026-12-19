"""Simulate N smart bins publishing to MQTT - test the dashboard without hardware.
Usage:  python simulate_bins.py --bins 5 --host localhost --prefix smartbin_demo_x7k2 --speed 20
        python simulate_bins.py --dry-run          (print only, no broker needed)
"""
import argparse, json, random, time
try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None

BASE_LAT, BASE_LON = 21.2514, 81.6296   # Raipur

def make_client(host, port):
    try:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)   # paho-mqtt 2.x
    except AttributeError:
        c = mqtt.Client()                                   # paho-mqtt 1.x
    c.connect(host, port, 60)
    c.loop_start()
    return c

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bins", type=int, default=5)
    ap.add_argument("--host", default="localhost")
    ap.add_argument("--port", type=int, default=1883)
    ap.add_argument("--prefix", default="smartbin_demo_x7k2")
    ap.add_argument("--interval", type=float, default=3.0, help="seconds between publishes")
    ap.add_argument("--speed", type=float, default=20.0, help="time acceleration factor")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    client = None if a.dry_run else make_client(a.host, a.port)
    bins = [{"id": f"bin{i+1:02d}", "level": random.uniform(5, 60),
             "rate": random.uniform(1.0, 5.0),            # % per hour
             "lat": BASE_LAT + random.uniform(-0.01, 0.01),
             "lon": BASE_LON + random.uniform(-0.01, 0.01),
             "alert": False} for i in range(a.bins)]

    print(f"Simulating {a.bins} bins -> {a.host}:{a.port}  prefix={a.prefix}  (Ctrl+C to stop)")
    while True:
        for b in bins:
            b["level"] = min(100, b["level"] + b["rate"] * a.interval * a.speed / 3600 * random.uniform(0.5, 1.5))
            if b["level"] >= 100 and random.random() < 0.3:      # truck empties the bin
                b["level"] = random.uniform(0, 5)
            dist = 30 - (b["level"] / 100) * 25                  # matches firmware geometry
            payload = {"id": b["id"], "level": round(b["level"], 1), "dist": round(dist, 1),
                       "temp": round(random.uniform(26, 34), 1), "hum": round(random.uniform(50, 75), 1),
                       "gas": None, "rssi": random.randint(-80, -50),
                       "lat": round(b["lat"], 5), "lon": round(b["lon"], 5)}
            topic = f"{a.prefix}/{b['id']}/data"
            if client: client.publish(topic, json.dumps(payload))
            else: print(topic, payload)
            if b["level"] >= 80 and not b["alert"]:
                b["alert"] = True
                if client: client.publish(f"{a.prefix}/{b['id']}/alert", "FULL", retain=True)
                print(f"ALERT {b['id']} FULL ({b['level']:.0f}%)")
            elif b["level"] < 70 and b["alert"]:
                b["alert"] = False
                if client: client.publish(f"{a.prefix}/{b['id']}/alert", "OK", retain=True)
        time.sleep(a.interval)

if __name__ == "__main__":
    main()
