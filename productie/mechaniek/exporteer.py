"""Schrijft STEP en STL per onderdeel, een samenstelling, en een volumelijst."""
import os, json, csv
from model import *
MAT = lambda n: "SLA taaie hars" if n[0] == "2" or n[:2] in ("08", "09", "10") else "MJF PA12"
os.makedirs("step", exist_ok=True); os.makedirs("stl", exist_ok=True)
P = printed(); rows = []; asm = cq.Assembly()
for n, p in P.items():
    s = p.solids().val(); assert p.solids().size() == 1 and s.isValid(), n
    b = s.BoundingBox()
    q = cq.Workplane(obj=s).translate((-b.xmin, -b.ymin, -b.zmin))
    cq.exporters.export(q, f"step/{n}.step"); cq.exporters.export(q, f"stl/{n}.stl", tolerance=0.02, angularTolerance=0.15)
    rows.append((n, MAT(n), round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1), round(s.Volume() / 1000, 2)))
    asm.add(p, name=n)
for n, p in {**koopdelen(), "printplaat": printplaat(), "sensorprint": sensorprint()}.items():
    asm.add(p, name=n.replace(" ", "_").replace(",", "."))
asm.save("pocketprinter-revA-samenstelling.step")
with open("onderdelen.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["onderdeel", "materiaal", "x mm", "y mm", "z mm", "cm3"]); w.writerows(rows)
for m in ("MJF PA12", "SLA taaie hars"):
    print(m, sum(r[1] == m for r in rows), "delen", round(sum(r[5] for r in rows if r[1] == m), 1), "cm3")
