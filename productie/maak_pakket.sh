#!/bin/sh
# Bouwt het bestelpakket opnieuw nadat maten of ontwerp zijn gewijzigd (CadQuery-python in $PY).
set -e
cd "$(dirname "$0")"
(cd mechaniek && ${PY:-python3} check.py && ${PY:-python3} exporteer.py 2>/dev/null)
rm -rf bestelpakket pocketprinter-revA.zip; mkdir -p bestelpakket
for b in hoofdprint sensorprint kopadapter; do mkdir bestelpakket/$b; cp elektronica/productie/$b/*.* bestelpakket/$b/; done
python3 - <<'P'
import zipfile, os, csv
mat = {r["onderdeel"]: r["materiaal"] for r in csv.DictReader(open("mechaniek/onderdelen.csv"))}
for f, m in (("3d-delen-MJF-PA12", "MJF PA12"), ("3d-delen-SLA-hars", "SLA taaie hars")):
    with zipfile.ZipFile(f"bestelpakket/{f}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for n in sorted(k for k in mat if mat[k] == m):
            for e in ("stl", "step"):
                z.write(f"mechaniek/{e}/{n}.{e}", f"{e}/{n}.{e}")
with zipfile.ZipFile("pocketprinter-revA.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk("bestelpakket"):
        for f in fs:
            z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), "bestelpakket"))
    for f in ("BESTELLEN.md", "MONTAGE.md", "firmware/pinnen.h", "mechaniek/onderdelen.csv", "mechaniek/pocketprinter-revA-samenstelling.step"):
        z.write(f, os.path.basename(f))
P
