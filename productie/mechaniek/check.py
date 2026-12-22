"""Botsingscontrole: snijdt elk paar onderdelen, klem dicht en klem open."""
import sys, itertools, time
from model import *
from concurrent.futures import ProcessPoolExecutor

ALLOW = [("drukveer", "juk"), ("drukveer", "onderschaal"), ("draaipen", "tussenschot"), ("as tussenwiel", "tussenschot"), ("as tussenwiel", "motorplaat"), ("rolas", "rolwiel")]


def run(open_):
    parts = {**printed(open_), **koopdelen(open_), "printplaat": printplaat(), "sensorprint": sensorprint(), "label": label(closed=not open_)}
    out = [(n, len(p.solids().vals()), round(p.val().Volume() if p.solids().size() == 1 else sum(s.Volume() for s in p.solids().vals()))) for n, p in parts.items()]
    bb = {n: p.val().BoundingBox() if p.solids().size() == 1 else p.combine().val().BoundingBox() for n, p in parts.items()}
    hits = []
    for a, b in itertools.combinations(parts, 2):
        A, B = bb[a], bb[b]
        if A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax:
            continue
        i = parts[a].intersect(parts[b])
        v = sum(s.Volume() for s in i.solids().vals())
        if v > 0.02:
            ib = i.combine().val().BoundingBox()
            hits.append((round(v, 2), a, b, f"x {ib.xmin:.1f}..{ib.xmax:.1f} y {ib.ymin:.1f}..{ib.ymax:.1f} z {ib.zmin:.1f}..{ib.zmax:.1f}"))
    return open_, out, sorted(hits, reverse=True)


def total(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def sweeps():
    """Bewegingen die in gebruik voorkomen."""
    msgs = []
    P, K = printed(True), koopdelen(True)
    cas = P["11-cassette"].union(P["12-cassettedeksel-links"]).union(P["13-cassettedeksel-rechts"]).union(P["09-spoel-aanvoer"]).union(P["10-spoel-opwikkel"])
    rest = {**{n: p for n, p in P.items() if n[:2] not in ("03", "09", "10", "11", "12", "13")}, **{n: p for n, p in K.items() if not n.startswith("lint")}}
    for d in (3, 7, 11, 15, 19):
        m = cas.translate((-d, 0, 0))
        for n, p in rest.items():
            v = total(m, p)
            if v > 0.02:
                msgs.append(f"cassette {d} mm uitgeschoven raakt {n}: {v:.2f} mm3")
    allp = {**P, **K, "sensorprint": sensorprint()}
    for s in (-14, -6, 0, 6, 11):
        l = label(s, closed=False)
        for n, p in allp.items():
            v = total(l, p)
            if v > 0.02:
                msgs.append(f"label insteken ({s}) raakt {n}: {v:.2f} mm3")
    # montage: aandrijfmodule van boven in de onderschaal, daarna de labelgoot
    mod = {**{n: p for n, p in P.items() if n[:2] in ("04", "05", "06", "08") or n[0] == "2"}, **{n: p for n, p in K.items() if n.startswith(("drukrol", "rolas", "draaipen", "as ", "motor", "printkop"))}}
    for d in (0.8, 4, 9, 14, 20):
        for n, p in mod.items():
            v = total(p.translate((0, 0, d)), P["01-onderschaal"])
            if v > 0.02:
                msgs.append(f"module inzetten {d} mm: {n} raakt onderschaal {v:.2f} mm3")
    goot = P["16-labelgoot"].union(sensorprint())
    # van voren inschuiven, 1,3 mm opgetild, daarna laten zakken
    PC, KC = printed(False), koopdelen(False)
    for tag, src in (("dicht", {**PC, **KC}), ("open", {**P, **K})):
        near = {n: p for n, p in src.items() if n[:2] in ("01", "04", "06", "07", "08") or n.startswith(("drukrol", "rolas", "draaipen", "printkop", "drukveer"))}
        for dx, dz in ((-20, 1.3), (-15, 1.3), (-10, 1.3), (-6, 1.3), (-3, 1.3), (-1, 1.3), (0, 1.3), (0, 0.6)):
            for n, p in near.items():
                v = total(goot.translate((dx, 0, dz)), p)
                if v > 0.02:
                    msgs.append(f"labelgoot inschuiven ({tag}, {dx}, {dz}) raakt {n}: {v:.2f} mm3")
    cell = K["accu 14500"]
    for d in (4, 9, 14):
        v = total(cell.translate((0.6, 0, -d)), P["01-onderschaal"])
        if v > 0.02:
            msgs.append(f"accu {d} mm uitgenomen raakt onderschaal: {v:.2f} mm3")
    pc = {**printed(False), **koopdelen(False)}
    for a, b, need in (("06-juk", "01-onderschaal", 0.2), ("21-rolwiel-16t", "01-onderschaal", 0.3), ("21-rolwiel-16t", "04-tussenschot", 0.3), ("21-rolwiel-16t", "05-motorplaat", 0.3),
                       ("23-tussenwiel-b-15t", "04-tussenschot", 0.3), ("22-tussenwiel-a-16t", "21-rolwiel-16t", 0.3), ("23-tussenwiel-b-15t", "21-rolwiel-16t", 0.3), ("22-tussenwiel-a-16t", "24-opwikkelwiel-12t", 0.3),
                       ("09-spoel-aanvoer", "04-tussenschot", 0.14), ("10-spoel-opwikkel", "04-tussenschot", 0.2), ("10-spoel-opwikkel", "11-cassette", 0.2), ("09-spoel-aanvoer", "11-cassette", 0.2),
                       ("06-juk", "04-tussenschot", 0.2), ("11-cassette", "02-bovenschaal", 0.15), ("printkop (donor)", "11-cassette", 0.2), ("accu 14500", "motor N20 met encoder", 0.5)):
        for tag, src in (("dicht", pc), ("open", {**P, **K})):
            dist = src[a].val().distance(src[b].val())
            if dist < need:
                msgs.append(f"speling {tag} {a} / {b}: {dist:.2f} mm, gewenst {need}")
    print("tandwiel B:", tuple(round(v, 2) for v in GB), "top", round(GB[1] + N_B * MOD / 2 + MOD, 2), " A:", tuple(round(v, 2) for v in GA))
    return msgs


if __name__ == "__main__":
    t = time.time()
    with ProcessPoolExecutor(3) as ex:
        sw = ex.submit(sweeps)
        res = list(ex.map(run, (False, True)))
        msgs = sw.result()
    bad = 0
    for open_, out, hits in res:
        print("== klem", "OPEN" if open_ else "DICHT")
        if not open_:
            for n, s, v in out:
                print(f"   {n:32s} lichamen {s}  {v/1000:6.2f} cm3" + ("   <-- LOSSE DELEN" if s != 1 else ""))
        for h in hits:
            ok = any((p in h[1] and q in h[2]) or (p in h[2] and q in h[1]) for p, q in ALLOW)
            bad += not ok
            print("  ", "perspassing" if ok else "BOTSING", *h)
    for m in msgs:
        print("  BEWEGING", m)
    bad += len(msgs)
    print("botsingen:", bad, f"({time.time()-t:.0f} s)")
    sys.exit(bool(bad))
