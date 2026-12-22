"""Bouwt een .kicad_pcb uit ontwerp.py: plaatsing, netten, vlakken. Draaien met de python van KiCad."""
import sys, os, re, math, json
import pcbnew
from pcbnew import VECTOR2I, FromMM, ToMM, EDA_ANGLE, DEGREES_T
import ontwerp as O

FP = "/usr/share/kicad/footprints/"
Y0 = 60.0
PRIO = ["C21", "C19", "C20", "C11", "C12", "C9", "C10", "C2", "C3", "C5", "C6", "D2", "R9", "R16", "R17", "Q3", "C7", "R12"]
BOARDS = {
    "hoofdprint": dict(parts=O.HOOFD, box=(36.0, 2.4, 95.5, 35.6), layers=4, t=1.6, holes=[(93.4, 23.6, 2.4)], keep=[(88.9, 2.0, 96, 21.9)], vrij=[(88.4, 21.9, 96, 36)], gap=0.05),
    "sensorprint": dict(parts=O.SENSOR, box=(5.4, 28.2, 17.4, 35.6), layers=2, t=1.0, holes=[(6.7, 34.3, 1.9), (16.1, 34.3, 1.9)], keep=[], gap=0.0),
    "kopadapter": dict(parts=O.ADAPTER, box=(0.0, 0.0, 65.0, 31.0), layers=2, t=1.6, holes=[(3.0, 14.0, 3.2), (62.0, 14.0, 3.2)], keep=[], gap=0.1),
}
P = lambda x, y: VECTOR2I(FromMM(x), FromMM(Y0 - y))


def courtyard(lib):
    a, b = lib.split(":")
    s = open(f"{FP}{a}.pretty/{b}.kicad_mod").read()
    if "ESP32-S3-WROOM" in b:
        return (-9.75, 9.75, -12.75, 13.6)
    xs, ys = [], []
    for m in re.finditer(r'\((fp_line|fp_rect|fp_circle) \((?:start|center) ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\)(?:(?!\(fp_).)*?F\.CrtYd', s, re.S):
        k, *g = m.groups()
        g = list(map(float, g))
        if k == "fp_circle":
            r = math.hypot(g[2] - g[0], g[3] - g[1]); xs += [g[0] - r, g[0] + r]; ys += [g[1] - r, g[1] + r]
        else:
            xs += g[::2]; ys += g[1::2]
    return min(xs), max(xs), min(ys), max(ys)


def placed_box(lib, x, y, a):
    x0, x1, y0, y1 = courtyard(lib)
    t = math.radians(a)
    pts = [(px * math.cos(t) + py * math.sin(t), -px * math.sin(t) + py * math.cos(t)) for px in (x0, x1) for py in (y0, y1)]   # KiCad: y omlaag
    return x + min(p[0] for p in pts), y - max(p[1] for p in pts), x + max(p[0] for p in pts), y - min(p[1] for p in pts)


def hit(a, b, g):
    return a[0] < b[2] + g and b[0] < a[2] + g and a[1] < b[3] + g and b[1] < a[3] + g


def place(cfg, name):
    x0, y0, x1, y1 = cfg["box"]
    boxes, out, bad = [], {}, []
    for h in cfg["holes"]:
        r = h[2] / 2 + 0.75
        boxes.append(("gat", (h[0] - r, h[1] - r, h[0] + r, h[1] + r), 0))
    order = [p for p in cfg["parts"] if p[5][2] is not None] + sorted((p for p in cfg["parts"] if p[5][2] is None), key=lambda p: PRIO.index(p[0]) if p[0] in PRIO else 99)
    for ref, val, lib, _, _, (x, y, a) in order:
        side = 0
        if isinstance(a, str):
            side, a = 1, float(a[1:])
        if a is not None:
            b = placed_box(lib, x, y, a)
            for r2, b2, s2 in boxes:
                if s2 == side and hit(b, b2, -0.02):
                    bad.append((ref, r2))
        else:
            best = None
            for i in range(0, 16000):
                rr, th = 0.22 * math.sqrt(i), i * 2.39996
                xx, yy = round((x + rr * math.cos(th)) * 20) / 20, round((y + rr * math.sin(th)) * 20) / 20
                for aa in (0, 90):
                    b = placed_box(lib, xx, yy, aa)
                    if b[0] < x0 + 0.35 or b[2] > x1 - 0.35 or b[1] < y0 + 0.75 or b[3] > y1 - 0.75:
                        continue
                    if any(hit(b, k, 0) for k in cfg["keep"] + cfg.get("vrij", [])) or any(s2 == side and hit(b, b2, cfg["gap"]) for _, b2, s2 in boxes):
                        continue
                    best = (xx, yy, aa); break
                if best:
                    break
            if not best:
                bad.append((ref, "geen plaats")); continue
            x, y, a = best
            b = placed_box(lib, x, y, a)
        boxes.append((ref, b, side)); out[ref] = (x, y, a, side)
    print(name, "geplaatst", len(out), "overlap:", bad or "geen")
    return out


def zone(bd, net, layer, pts, prio, clr=0.2, conn=pcbnew.ZONE_CONNECTION_THERMAL, minw=0.2):
    z = pcbnew.ZONE(bd)
    z.SetLayer(layer)
    if net:
        z.SetNet(net)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(P(x, y))
    z.SetAssignedPriority(prio); z.SetLocalClearance(FromMM(clr)); z.SetPadConnection(conn); z.SetMinThickness(FromMM(minw))
    z.SetThermalReliefGap(FromMM(0.2)); z.SetThermalReliefSpokeWidth(FromMM(0.35))
    bd.Add(z)
    return z


def uitwaaier(bd, nets, cfg):
    """Geeft elke losse GND- en 3V3-pad een eigen via naar het binnenvlak."""
    x0, y0, x1, y1 = cfg["box"]
    pads = [(p, p.GetNetname()) for f in bd.GetFootprints() for p in f.Pads()]
    segs, vias, mis = [], [], []
    pos = {(p.GetParent().GetReference(), p.GetNumber()): p.GetPosition() for p, _ in pads}
    a, b = pos[("U8", "11")], pos[("C20", "1")]                     # vaste verbinding ladingspomp, 2 mm
    k = VECTOR2I(b.x - abs(b.y - a.y), a.y)
    for s, e in ((a, k), (k, b)):
        t = pcbnew.PCB_TRACK(bd); t.SetStart(s); t.SetEnd(e); t.SetWidth(FromMM(0.2)); t.SetLayer(pcbnew.F_Cu); t.SetNet(nets["MOT_VCP"]); bd.Add(t)
        segs.append(([VECTOR2I(int(s.x + (e.x - s.x) * i / 10), int(s.y + (e.y - s.y) * i / 10)) for i in range(11)], "MOT_VCP"))
    keep = [z for z in bd.Zones() if z.GetIsRuleArea()]
    def ok(q, w, eigen, net):
        for p, n in pads:
            if p is eigen:
                continue
            c = 0.17 if n != net else 0.05
            if p.GetEffectiveShape().Collide(q, FromMM(w + c)):
                return False
        return True
    for p, n in sorted(pads, key=lambda t: -t[0].GetSize().x):
        if n not in (("GND",) if "--v2" in sys.argv else ("GND", "3V3")) or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or (p.GetParent().GetReference() in ("U1", "U3", "U8") and p.GetNumber() in ("41", "9", "17") and n == "GND" and p.GetSize().x > FromMM(1.6)):
            continue
        c = p.GetPosition(); best = None
        for i in range(24, 340):
            r, th = 0.045 * i, i * 2.39996
            if r > 3.0:
                break
            q = VECTOR2I(int(c.x + FromMM(r * math.cos(th))), int(c.y + FromMM(r * math.sin(th))))
            qx, qy = ToMM(q.x), Y0 - ToMM(q.y)
            if not (x0 + 0.6 < qx < x1 - 0.6 and y0 + 0.6 < qy < y1 - 0.6) or any(z.Outline().Collide(q, FromMM(0.3)) for z in keep):
                continue
            if any(math.hypot(qx - h[0], qy - h[1]) < h[2] / 2 + 0.6 for h in cfg["holes"]):
                continue
            if any((q - v).EuclideanNorm() < FromMM(0.72) for v, _ in vias) or not ok(q, 0.25, None, None):
                continue
            pts = [VECTOR2I(int(c.x + (q.x - c.x) * t / 10), int(c.y + (q.y - c.y) * t / 10)) for t in range(11)]
            if not all(ok(a, 0.1, p, n) for a in pts):
                continue
            if any(m != n and min((a - v).EuclideanNorm() for a in pts) < FromMM(0.55) for v, m in vias) or any(m != n and min((a - b).EuclideanNorm() for a in pts for b in s) < FromMM(0.45) for s, m in segs):
                continue
            if any(m != n and min((q - b).EuclideanNorm() for b in s) < FromMM(0.6) for s, m in segs):
                continue
            best = (q, pts); break
        if not best:
            mis.append(f"{p.GetParent().GetReference()}.{p.GetNumber()}"); continue
        q, pts = best
        v = pcbnew.PCB_VIA(bd); v.SetPosition(q); v.SetDrill(FromMM(0.3)); v.SetWidth(FromMM(0.5)); v.SetNet(nets[n]); bd.Add(v)
        t = pcbnew.PCB_TRACK(bd); t.SetStart(c); t.SetEnd(q); t.SetWidth(FromMM(0.2 if p.GetSize().x < FromMM(0.35) or p.GetSize().y < FromMM(0.35) else 0.3)); t.SetLayer(pcbnew.F_Cu); t.SetNet(nets[n]); bd.Add(t)
        vias.append((q, n)); segs.append((pts, n))
    print("uitwaaier:", len(vias), "via's; zonder plek:", mis or "geen")


BREED = {400: ("VBAT", "CELL_N", "FET_D", "SW", "VH_RAW"), 300: ("VH", "MOT_A", "MOT_B", "VBUS")}


def breed(fn, nets):
    """Zet stroomvoerende netten in een eigen klasse met bredere sporen."""
    s = open(fn).read()
    c = list(map(float, re.search(r"\(path pcb 0\s+([-\d.\s]+)\)", s).group(1).split()))       # sporen 0,35 mm van de rand houden
    a, b, d, e = min(c[::2]) + 350, max(c[::2]) - 350, min(c[1::2]) + 350, max(c[1::2]) - 350
    s = re.sub(r"\(path pcb 0\s+[-\d.\s]+\)", f"(path pcb 0  {a} {d}  {b} {d}  {b} {e}  {a} {e}  {a} {d})", s, count=1)
    i = s.index("(class kicad_default"); j = s.index("(circuit", i)
    kop, rest = s[i:j], s[j:]
    extra = ""
    k = s.index("\n    )", j) + len("\n    )")
    for w, ns in BREED.items():
        ns = [n for n in ns if n in nets]
        if not ns:
            continue
        for n in ns:
            kop = re.sub(r"(?<=[\s])" + re.escape(n) + r"(?=[\s])", "", kop, count=1)
        extra += f"\n    (class breed{w} {' '.join(ns)}\n      (circuit\n        (use_via Via[0-{3 if 'In1' in s else 1}]_500:300_um)\n      )\n      (rule\n        (width {w})\n        (clearance 150.1)\n      )\n    )"
    s = s[:i] + kop + s[j:k] + extra + s[k:]
    open(fn, "w").write(s)


def build(name):
    cfg = BOARDS[name]
    pos = place(cfg, name)
    if '--plaats' in sys.argv:
        return
    bd = pcbnew.CreateEmptyBoard()
    bd.SetCopperLayerCount(cfg["layers"])
    ds = bd.GetDesignSettings()
    ds.SetBoardThickness(FromMM(cfg["t"]))
    ds.m_TrackMinWidth = FromMM(0.127); ds.m_MinClearance = FromMM(0.127); ds.m_ViasMinSize = FromMM(0.45); ds.m_MinThroughDrill = FromMM(0.2)
    ds.m_CopperEdgeClearance = FromMM(0.25); ds.m_HoleClearance = FromMM(0.2); ds.m_HoleToHoleMin = FromMM(0.25)
    ns = ds.m_NetSettings
    dn = ns.m_DefaultNetClass
    dn.SetClearance(FromMM(0.15)); dn.SetTrackWidth(FromMM(0.2)); dn.SetViaDiameter(FromMM(0.5)); dn.SetViaDrill(FromMM(0.3))
    if cfg['layers'] == 4:
        bd.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    nets = {}
    for ref, val, lib, _, pp, _ in cfg["parts"]:
        for _, n in pp.values():
            if n and n not in nets:
                ni = pcbnew.NETINFO_ITEM(bd, n); bd.Add(ni); nets[n] = ni
    keepalive = []
    for ref, val, lib, _, pp, _ in cfg["parts"]:
        a, b = lib.split(":")
        f = pcbnew.FootprintLoad(FP + a + ".pretty", b)
        f.SetReference(ref); f.SetValue(val)
        x, y, ang, side = pos[ref]
        f.SetPosition(P(x, y)); f.SetOrientation(EDA_ANGLE(ang, DEGREES_T))
        bd.Add(f)
        if side:
            f.Flip(P(x, y), True)
        for z in list(f.Zones()):
            f.Remove(z); keepalive.append(z)              # eigen antennezone hieronder
        f.Value().SetVisible(False)
        f.Reference().SetTextSize(VECTOR2I(FromMM(0.8), FromMM(0.8))); f.Reference().SetTextThickness(FromMM(0.12))
        if ref[0] in "RC" and name == "hoofdprint":
            f.Reference().SetVisible(False)
        for pad in f.Pads():
            num = pad.GetNumber()
            if num in pp and pp[num][1]:
                pad.SetNet(nets[pp[num][1]])
                if (ref, num) in (("U3", "9"), ("U8", "17"), ("U1", "41")):
                    pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
            elif num and num not in pp:
                raise SystemExit(f"{ref}: pad {num} ontbreekt in ontwerp")
        missing = set(pp) - {p.GetNumber() for p in f.Pads()}
        if missing:
            raise SystemExit(f"{ref}: pinnen zonder pad {missing}")
    x0, y0, x1, y1 = cfg["box"]
    r = 1.0
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(bd); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1)); bd.Add(s)
    def arc(c, s0, e0):
        s = pcbnew.PCB_SHAPE(bd); s.SetShape(pcbnew.SHAPE_T_ARC); m = (c[0] + (s0[0] + e0[0] - 2 * c[0]) / math.sqrt(2), c[1] + (s0[1] + e0[1] - 2 * c[1]) / math.sqrt(2))
        s.SetArcGeometry(P(*s0), P(*m), P(*e0)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1)); bd.Add(s)
    seg((x0 + r, y0), (x1 - r, y0)); arc((x1 - r, y0 + r), (x1 - r, y0), (x1, y0 + r)); seg((x1, y0 + r), (x1, y1 - r)); arc((x1 - r, y1 - r), (x1, y1 - r), (x1 - r, y1))
    seg((x1 - r, y1), (x0 + r, y1)); arc((x0 + r, y1 - r), (x0 + r, y1), (x0, y1 - r)); seg((x0, y1 - r), (x0, y0 + r)); arc((x0 + r, y0 + r), (x0, y0 + r), (x0 + r, y0))
    for i, (hx, hy, d) in enumerate(cfg["holes"]):
        f = pcbnew.FOOTPRINT(bd); f.SetReference(f"H{i + 1}"); f.Reference().SetVisible(False); f.Value().SetVisible(False)
        p = pcbnew.PAD(f); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetSize(VECTOR2I(FromMM(d), FromMM(d))); p.SetDrillSize(VECTOR2I(FromMM(d), FromMM(d))); p.SetLayerSet(p.UnplatedHoleMask())
        f.Add(p); f.SetPosition(P(hx, hy)); f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); bd.Add(f)
    for k in cfg["keep"]:
        z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(pcbnew.LSET.AllCuMask(cfg["layers"])); ol = z.Outline(); ol.NewOutline()
        for x, y in ((k[0], k[1]), (k[2], k[1]), (k[2], k[3]), (k[0], k[3])):
            ol.Append(P(x, y))
        z.SetZoneName("antenne vrijhouden"); bd.Add(z)
    m = 0.35
    full = [(x0 + m, y0 + m), (x1 - m, y0 + m), (x1 - m, y1 - m), (x0 + m, y1 - m)]
    if name == "hoofdprint":
        zone(bd, nets["GND"], pcbnew.In1_Cu, full, 0)      # het 3V3-vlak op In2 volgt na het routeren
        for t, x, y, h in (("POCKETPRINTER HOOFD REV A", 80, 24.0, 0.8),):
            tx = pcbnew.PCB_TEXT(bd); tx.SetText(t); tx.SetPosition(P(66, 27.9 + 0)); tx.SetLayer(pcbnew.B_SilkS); tx.SetMirrored(True); tx.SetTextSize(VECTOR2I(FromMM(1.2), FromMM(1.2))); tx.SetTextThickness(FromMM(0.18)); bd.Add(tx)
    os.makedirs("uit", exist_ok=True)
    pcbnew.SaveBoard(f"uit/{name}-leeg.kicad_pcb", bd)
    if name == "hoofdprint":
        uitwaaier(bd, nets, cfg)
    fn = f"uit/{name}.kicad_pcb"
    pcbnew.SaveBoard(fn, bd)
    json.dump(pos, open(f"uit/{name}-plaatsing.json", "w"))
    bd2 = pcbnew.LoadBoard(fn)
    print(name, "DSN", pcbnew.ExportSpecctraDSN(bd2, f"uit/{name}.dsn"))
    breed(f"uit/{name}.dsn", set(nets))
    if "--v3" in sys.argv:
        s = open(f"uit/{name}.dsn").read(); open(f"uit/{name}.dsn", "w").write(s.replace("(width 200)", "(width 160)"))


if __name__ == "__main__":
    build(sys.argv[1])
