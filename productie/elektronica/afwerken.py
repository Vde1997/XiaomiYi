"""Leest de gerouteerde sessie terug, legt vlakken, plaatst massavia's, draait DRC en schrijft productiebestanden."""
import sys, subprocess, os, re, csv, json, math, zipfile, glob
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I
import ontwerp as O
from maak_print import BOARDS, zone, P, Y0

name = sys.argv[1]
cfg = BOARDS[name]
fn = f"uit/{name}-leeg.kicad_pcb"       # zonder sporen: de sessie bevat alles
bd = pcbnew.LoadBoard(fn)
net = {str(k): v for k, v in bd.GetNetsByName().items()}


def lees_ses(pad):
    tok = re.findall(r'"[^"]*"|[()]|[^\s()]+', open(pad).read())
    st = [[]]
    for t in tok:
        if t == "(":
            st.append([])
        elif t == ")":
            q = st.pop(); st[-1].append(q)
        else:
            st[-1].append(t.strip('"'))
    routes = next(q for q in st[0][0] if isinstance(q, list) and q[0] == "routes")
    res = next(q for q in routes if q[0] == "resolution"); k = 1000 / float(res[2])          # um -> nm
    XY = lambda a, b: VECTOR2I(round(float(a) * k), round(-float(b) * k))
    for nt in next(q for q in routes if q[0] == "network_out")[1:]:
        for it in nt[2:]:
            if it[0] == "wire":
                p = it[1]; assert p[0] == "path"
                pts = [XY(p[i], p[i + 1]) for i in range(3, len(p) - 1, 2)]
                for a, b in zip(pts, pts[1:]):
                    t = pcbnew.PCB_TRACK(bd); t.SetStart(a); t.SetEnd(b); t.SetWidth(round(float(p[2]) * k)); t.SetLayer(bd.GetLayerID(p[1])); t.SetNet(net[nt[1]]); bd.Add(t)
            elif it[0] == "via":
                v = pcbnew.PCB_VIA(bd); v.SetPosition(XY(it[2], it[3])); w, d = re.search(r"_(\d+):(\d+)_um", it[1]).groups()
                v.SetWidth(FromMM(int(w) / 1000)); v.SetDrill(FromMM(int(d) / 1000)); v.SetNet(net[nt[1]]); bd.Add(v)


lees_ses(f"uit/{name}.ses")
onder = {(p.GetPosition().x, p.GetPosition().y): p.GetNetname() for f in bd.GetFootprints() if f.IsFlipped() for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD}
for t in bd.GetTracks():                 # stompjes van meetpunten horen op de onderkant
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetLayer() == pcbnew.F_Cu and any(onder.get((q.x, q.y)) == t.GetNetname() for q in (t.GetStart(), t.GetEnd())):
        t.SetLayer(pcbnew.B_Cu)
if os.path.exists(f"uit/{name}-herstel.json"):
    from herstel import verbind
    b = cfg["box"]
    for n_, van, naar in json.load(open(f"uit/{name}-herstel.json")):
        ok = verbind(bd, n_, tuple(van), tuple(naar), (b[0], Y0 - b[3], b[2], Y0 - b[1]), [(k[0], Y0 - k[3], k[2], Y0 - k[1]) for k in cfg["keep"]])
        print("herstel", n_, van, naar, "gelukt" if ok else "GEEN PAD")
x0, y0, x1, y1 = cfg["box"]
rect = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
full = rect(x0 + 0.35, y0 + 0.35, x1 - 0.35, y1 - 0.35)
F, B = pcbnew.F_Cu, pcbnew.B_Cu
if name == "hoofdprint":
    zone(bd, net["3V3"], pcbnew.In2_Cu, full, 0)
    zone(bd, net["VH"], F, rect(37.0, 2.8, 52.5, 24.0), 5, conn=pcbnew.ZONE_CONNECTION_FULL)
    zone(bd, net["VH_RAW"], F, rect(50.0, 2.8, 69.2, 17.0), 4, conn=pcbnew.ZONE_CONNECTION_FULL)
    zone(bd, net["SW"], F, rect(50.5, 11.5, 60.5, 17.0), 6, conn=pcbnew.ZONE_CONNECTION_FULL)
    zone(bd, net["CELL_N"], F, rect(41.0, 24.0, 52.0, 35.2), 5, conn=pcbnew.ZONE_CONNECTION_FULL)
    zone(bd, net["VBAT"], B, rect(41.0, 13.0, 74.0, 35.2), 5, conn=pcbnew.ZONE_CONNECTION_FULL)
for l in (F, B):
    if "GND" in net:
        zone(bd, net["GND"], l, full, 0)
bd.BuildConnectivity()
filler = pcbnew.ZONE_FILLER(bd)
filler.Fill(bd.Zones())


def vrij(x, y, r):
    p = P(x, y)
    for t in bd.GetTracks():
        if t.GetNetname() != "GND" and t.HitTest(p, FromMM(r + 0.17)):
            return False
        if t.Type() == pcbnew.PCB_VIA_T and (t.GetPosition() - p).EuclideanNorm() < FromMM(0.8):
            return False
    for f in bd.GetFootprints():
        for q in f.Pads():
            if q.HitTest(p, ) or (q.GetEffectiveShape().Collide(p, FromMM(r + 0.25))):
                return False
    for z in bd.Zones():
        if z.GetIsRuleArea() and z.Outline().Collide(p, FromMM(r + 0.2)):
            return False
        if not z.GetIsRuleArea() and z.GetNetname() != "GND" and z.GetLayer() in (F, B) and z.HitTestFilledArea(z.GetLayer(), p, FromMM(r + 0.25)):
            return False
    return True


n = 0
if name == "hoofdprint":
    gz = {l: [z for z in bd.Zones() if z.GetNetname() == "GND" and z.GetLayer() == l][0] for l in (F, B)}
    y = y0 + 1.2
    while y < y1 - 1:
        x = x0 + 1.2
        while x < x1 - 1:
            p = P(x, y)
            if (gz[F].HitTestFilledArea(F, p) or gz[B].HitTestFilledArea(B, p)) and vrij(x, y, 0.25):
                v = pcbnew.PCB_VIA(bd); v.SetPosition(p); v.SetDrill(FromMM(0.3)); v.SetWidth(FromMM(0.5)); v.SetNet(net["GND"]); bd.Add(v); n += 1
            x += 2.4
        y += 2.4
bd.BuildConnectivity()
filler.Fill(bd.Zones())
for z in bd.Zones():
    if not z.GetIsRuleArea():
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
filler.Fill(bd.Zones())
uit = f"uit/{name}-gerouteerd.kicad_pcb"
pcbnew.SaveBoard(uit, bd)
con = bd.GetConnectivity(); con.RecalculateRatsnest()
open_ = con.GetUnconnectedCount(False)
rpt = f"uit/{name}-drc.txt"
pcbnew.WriteDRCReport(bd, rpt, pcbnew.EDA_UNITS_MILLIMETRES, False)
txt = open(rpt).read()
import collections
kinds = collections.Counter(re.findall(r"^\[(\w+)\]", txt, re.M))
L = sum(ToMM(t.GetLength()) for t in bd.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T)
print(name, "| massavia's", n, "| vias", sum(t.Type() == pcbnew.PCB_VIA_T for t in bd.GetTracks()), "| spoor", round(L), "mm | open verbindingen", open_, "| DRC", dict(kinds))

# ---------------------------------------------------------------- productiebestanden
ROT = [("SOT-23", 180), ("SOIC-8", 270), ("TSSOP", 270), ("HTSSOP", 270), ("CP_Elec", 180), ("USB_C_Receptacle_HRO", 180), ("ESP32", 270)]   # gangbare JLCPCB-correcties
HAND = {"J2", "J6"} if name == "hoofdprint" else {"U2"} if name == "sensorprint" else {"J3", "J4"}
doel = f"productie/{name}"
os.makedirs(doel + "/gerbers", exist_ok=True)
lagen = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" + (",In1.Cu,In2.Cu" if cfg["layers"] == 4 else "")
for old in glob.glob(doel + "/gerbers/*"):
    os.remove(old)
subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "--layers", lagen, "--subtract-soldermask", "-o", doel + "/gerbers/", uit], check=True, capture_output=True)
subprocess.run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--drill-origin", "absolute", "-u", "mm", "-o", doel + "/gerbers/", uit], check=True, capture_output=True)
with zipfile.ZipFile(f"{doel}/{name}-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for g in sorted(glob.glob(doel + "/gerbers/*")):
        z.write(g, os.path.basename(g))
pos = json.load(open(f"uit/{name}-plaatsing.json"))
regels, cpl = {}, []
for ref, val, lib, lcsc, _, _ in cfg["parts"]:
    if ref.startswith("TP") or (name == "sensorprint" and ref.startswith("P")):
        continue
    if ref in HAND:
        continue
    regels.setdefault((val, lib.split(":")[1], lcsc), []).append(ref)
    f = bd.FindFootprintByReference(ref); p = f.GetPosition()
    corr = next((c for k, c in ROT if k in lib), 0)
    # JLCPCB: midden van de pads, y omhoog
    b = pcbnew.BOX2I()
    xs = [q.GetPosition().x for q in f.Pads()]; ys = [q.GetPosition().y for q in f.Pads()]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    if "ESP32" in lib or "USB_C" in lib or "FFC" in lib or "JST" in lib:
        mx, my = p.x, p.y
    cpl.append((ref, f"{ToMM(int(mx)):.3f}mm", f"{-ToMM(int(my)):.3f}mm", "Bottom" if f.IsFlipped() else "Top", f"{(f.GetOrientationDegrees() + corr) % 360:.0f}"))
MPN = {"10uH 3A": "FNR5040S100MT (of gelijk 5x5x4 mm, >2 A)", "220u 10V": "RVT1A221M0605 (6,3x5,4 mm, 10 V)", "FFC 16p 0,5 mm": "Hirose FH12-16S-0.5SH(55)", "FFC 16p naar hoofdprint": "Hirose FH12-16S-0.5SH(55)", "FFC 24p 0,5 mm (donorkop)": "Hirose FH12-24S-0.5SH(55)",
       "motor + encoder": "JST BM06B-SRSS-TB(LF)(SN)", "sensorprint": "JST BM05B-SRSS-TB(LF)(SN)", "QRE1113GR": "onsemi QRE1113GR", "SS34": "SS34 (SMA)", "TS-1187A": "XKB TS-1187A-B-A-B", "NTC 10k B3380": "NCP18XH103F03RB", "MT3608": "MT3608 (SOT23-6)"}
with open(f"{doel}/{name}-BOM-jlcpcb.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "MPN"])
    for (v, fp, l), refs in regels.items():
        w.writerow([v, ",".join(refs), fp, l, MPN.get(v, v)])
with open(f"{doel}/{name}-CPL-jlcpcb.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]); w.writerows(cpl)
print(name, "stuklijst", sum(len(r) for r in regels.values()), "onderdelen,", len(regels), "soorten")
