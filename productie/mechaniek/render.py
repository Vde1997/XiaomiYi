"""Snelle controleplaatjes uit het CAD-model (three.js in Chromium)."""
import json, sys, os
from model import *
out = sys.argv[1]
COL_ = {"01": "#3a3d42", "02": "#3a3d42", "03": "#f2c200", "07": "#f2c200", "15": "#f2c200", "14": "#50545b", "04": "#8d939c", "05": "#8d939c", "06": "#c7b98c", "11": "#5d86b5", "12": "#5d86b5", "13": "#5d86b5"}
def col(n):
    if n.startswith("printkop"): return "#e4e6ea"
    for k, c in {"accu": "#3f7d4e", "motor": "#b9bcc2", "print": "#1f6b45", "sensor": "#1f6b45", "label": "#f6ca14", "drukrol": "#26282c", "lint": "#17181a", "as ": "#d5d8dc", "rolas": "#d5d8dc", "draai": "#d5d8dc", "drukveer": "#d5d8dc", "display": "#0c0d10"}.items():
        if n.startswith(k): return c
    
    return COL_.get(n[:2], "#e8e4d8" if n[0] == "2" else "#a9b0b9")
parts = {**printed(), **koopdelen(), "printplaat": printplaat(), "sensorprint": sensorprint(), "label": label()}
data = []
for n, p in parts.items():
    vs, ts = [], []
    for so in p.solids().vals():
        v, t = so.tessellate(0.08, 0.35); b = len(vs)
        vs += [(round(a.x, 2), round(a.y, 2), round(a.z, 2)) for a in v]; ts += [tuple(i + b for i in x) for x in t]
    data.append({"n": n, "c": "#1f6b45" if n == "printplaat" else col(n), "v": [c for a in vs for c in a], "t": [i for a in ts for i in a]})
json.dump(data, open(out, "w"), separators=(",", ":"))
print(os.path.getsize(out) // 1024, "kB")
