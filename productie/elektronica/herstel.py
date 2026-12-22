"""Legt een ontbrekende verbinding met A* op een raster van 0,1 mm over F.Cu, In2.Cu en B.Cu."""
import heapq, math
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

ST = 0.1


def verbind(bd, net, van, naar, box, keep, w=0.2, clr=0.16):
    x0, y0, x1, y1 = box                                    # KiCad-mm
    nx, ny = int((x1 - x0) / ST) + 1, int((y1 - y0) / ST) + 1
    L = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
    blok = [bytearray(nx * ny) for _ in L]                  # 1 = spoor kan niet, 2 = via kan niet
    def verf(shape, bb, lagen, eigen_net, extra=0.0):
        rt, rv = w / 2 + clr + extra, 0.25 + clr + extra
        i0, i1 = max(0, int((ToMM(bb.GetLeft()) - rv - x0) / ST)), min(nx - 1, int((ToMM(bb.GetRight()) + rv - x0) / ST) + 1)
        j0, j1 = max(0, int((ToMM(bb.GetTop()) - rv - y0) / ST)), min(ny - 1, int((ToMM(bb.GetBottom()) + rv - y0) / ST) + 1)
        for j in range(j0, j1 + 1):
            for i in range(i0, i1 + 1):
                p = VECTOR2I(FromMM(x0 + i * ST), FromMM(y0 + j * ST)); k = j * nx + i
                if all(blok[l][k] == 3 for l in lagen):
                    continue
                if shape.Collide(p, FromMM(rv)):
                    v = 3 if shape.Collide(p, FromMM(rt)) else 2
                    for l in lagen:
                        blok[l][k] |= v
    for t in bd.GetTracks():
        if t.GetNetname() == net:
            continue
        lagen = [0, 1, 2] if t.Type() == pcbnew.PCB_VIA_T else [i for i, l in enumerate(L) if t.GetLayer() == l]
        if lagen:
            verf(t.GetEffectiveShape(), t.GetBoundingBox(), lagen, net)
    start, doel = set(), set()
    for f in bd.GetFootprints():
        for p in f.Pads():
            lagen = [0, 1, 2] if p.GetDrillSize().x else [i for i, l in enumerate(L) if p.IsOnLayer(l)]
            key = (f.GetReference(), p.GetNumber())
            if p.GetNetname() != net or not p.GetNumber():
                verf(p.GetEffectiveShape(), p.GetBoundingBox(), lagen, net, 0.05 if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else 0)
            if key in (van, naar):
                c = p.GetPosition(); q = (round((ToMM(c.x) - x0) / ST), round((ToMM(c.y) - y0) / ST))
                (start if key == van else doel).update((l, *q) for l in lagen)
                eind = c if key == naar else None
                begin = c if key == van else None
                if begin: s0 = begin
                if eind: d0 = eind
    for a, b, c, d in keep:
        for j in range(ny):
            for i in range(nx):
                if a - 0.3 < x0 + i * ST < c + 0.3 and b - 0.3 < y0 + j * ST < d + 0.3:
                    for l in range(3):
                        blok[l][j * nx + i] = 3
    gx, gy = next(iter(doel))[1:]
    h = lambda i, j: math.hypot(i - gx, j - gy)
    pq = [(h(s[1], s[2]), 0.0, s, None) for s in start]; heapq.heapify(pq)
    kwam = {}; g = {s: 0.0 for s in start}
    while pq:
        _, c, s, p = heapq.heappop(pq)
        if s in kwam:
            continue
        kwam[s] = p
        if s in doel:
            break
        l, i, j = s
        for di, dj, k in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            a, b = i + di, j + dj
            if 4 <= a < nx - 4 and 4 <= b < ny - 4 and (not blok[l][b * nx + a] & 1 or (l, a, b) in doel):
                n = (l, a, b); cc = c + k * (1.15 if l == 1 else 1)
                if cc < g.get(n, 1e9):
                    g[n] = cc; heapq.heappush(pq, (cc + h(a, b), cc, n, s))
        if not any(blok[m][j * nx + i] for m in range(3)):
            for m in range(3):
                n = (m, i, j)
                if m != l and c + 12 < g.get(n, 1e9):
                    g[n] = c + 12; heapq.heappush(pq, (c + 12 + h(i, j), c + 12, n, s))
    else:
        return False
    pad = [s]
    while kwam[pad[-1]] is not None:
        pad.append(kwam[pad[-1]])
    pad.reverse()
    ni = bd.FindNet(net); P = lambda s: VECTOR2I(FromMM(x0 + s[1] * ST), FromMM(y0 + s[2] * ST))
    def spoor(a, b, l):
        t = pcbnew.PCB_TRACK(bd); t.SetStart(a); t.SetEnd(b); t.SetWidth(FromMM(w)); t.SetLayer(L[l]); t.SetNet(ni); bd.Add(t)
    spoor(s0, P(pad[0]), pad[0][0]); spoor(P(pad[-1]), d0, pad[-1][0])
    a = pad[0]
    for k in range(1, len(pad)):
        b = pad[k]
        if b[0] != pad[k - 1][0]:
            v = pcbnew.PCB_VIA(bd); v.SetPosition(P(b)); v.SetWidth(FromMM(0.5)); v.SetDrill(FromMM(0.3)); v.SetNet(ni); bd.Add(v); a = b; continue
        volgende = pad[k + 1] if k + 1 < len(pad) else None
        if volgende is None or volgende[0] != b[0] or (volgende[1] - b[1], volgende[2] - b[2]) != (b[1] - pad[k - 1][1], b[2] - pad[k - 1][2]):
            spoor(P(a), P(b), b[0]); a = b
    return True
