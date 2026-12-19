"""Estimate time-to-full per bin from data/readings.csv (linear fit of last N minutes)."""
import csv, os, sys
import numpy as np

CSV = os.path.join(os.path.dirname(__file__), "..", "data", "readings.csv")
WINDOW_MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 30
rows = {}
with open(CSV) as f:
    for r in csv.DictReader(f):
        if r["level"] in ("", None): continue
        rows.setdefault(r["bin"], []).append((float(r["ts"]), float(r["level"])))
for b, pts in sorted(rows.items()):
    t_end = pts[-1][0]
    pts = [p for p in pts if p[0] >= t_end - WINDOW_MIN * 60]
    if len(pts) < 3: print(f"{b}: not enough data"); continue
    t = np.array([p[0] for p in pts]) / 3600.0
    l = np.array([p[1] for p in pts])
    slope, _ = np.polyfit(t, l, 1)                    # % per hour
    if slope <= 0.01: print(f"{b}: level {l[-1]:.0f}% - not filling")
    else: print(f"{b}: level {l[-1]:.0f}% - fills {slope:.2f} %/h - full in {(100-l[-1])/slope:.1f} h")
