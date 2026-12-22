"""Pocketprinter rev A: parametrisch model in CadQuery. Zie params.py voor de maten."""
import math
import cadquery as cq
from params import *

V = cq.Vector


def ybox(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def xcyl(y, z, d, x0, x1):
    return cq.Workplane("YZ").center(y, z).circle(d / 2).extrude(x1 - x0).translate((x0, 0, 0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").center(x, y).circle(d / 2).extrude(z1 - z0).translate((0, 0, z0))


def profile(inset, x0, x1, r=None):
    r = max(0.3, (R_OUT - inset) if r is None else r)
    return (cq.Workplane("YZ").center(W / 2, T / 2).rect(W - 2 * inset, T - 2 * inset)
            .extrude(x1 - x0).edges("|X").fillet(r).translate((x0, 0, 0)))


def rot(p, about, deg):
    a = math.radians(deg)
    dy, dz = p[0] - about[0], p[1] - about[1]
    return about[0] + dy * math.cos(a) - dz * math.sin(a), about[1] + dy * math.sin(a) + dz * math.cos(a)


OPEN_DEG = -math.degrees(math.asin(OPEN_DROP / (NIP_Y - PIVOT[0])))


# ------------------------------------------------------------------ tandwielen
def involute_ring(n, m=MOD, backlash=BACKLASH, pa=20.0, clear=0.25, steps=7):
    """Omtrek van een recht evolvente tandwiel als lijst punten."""
    rp, ra, rf = n * m / 2, n * m / 2 + m, n * m / 2 - (1 + clear) * m
    rb = rp * math.cos(math.radians(pa))
    inv = lambda r: math.sqrt(max(0.0, (r / rb) ** 2 - 1)) - math.acos(min(1.0, rb / r))
    half_p = math.pi / (2 * n) - backlash / (2 * rp)
    half = lambda r: half_p + inv(rp) - (inv(r) if r > rb else 0.0)
    r0 = max(rb, rf)
    pts = []
    for k in range(n):
        c = 2 * math.pi * k / n
        flank = [(r0 + (ra - r0) * i / steps) for i in range(steps + 1)]
        if rf < rb:
            pts.append((rf, c - half(rb)))
        pts += [(r, c - half(r)) for r in flank]
        pts += [(r, c + half(r)) for r in reversed(flank)]
        if rf < rb:
            pts.append((rf, c + half(rb)))
    return [(r * math.cos(a), r * math.sin(a)) for r, a in pts]


def gear(n, x0, x1, at, phase=0.0, bore=None, dflat=None):
    g = cq.Workplane("YZ").polyline(involute_ring(n)).close().extrude(x1 - x0)
    if bore:
        cut = cq.Workplane("YZ").circle(bore / 2).extrude(x1 - x0)
        if dflat:
            cut = cut.intersect(ybox(0, x1 - x0, -bore, bore, -bore, dflat - bore / 2))
        g = g.cut(cut)
    return g.rotate((0, 0, 0), (1, 0, 0), phase).translate((x0, at[0], at[1]))


def cd(a, b):
    return (a + b) * MOD / 2


def circles(p, rp, q, rq):
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    a = (rp * rp - rq * rq + d * d) / (2 * d)
    h = math.sqrt(rp * rp - a * a)
    mx, my = p[0] + a * dx / d, p[1] + a * dy / d
    return [(mx - h * dy / d, my + h * dx / d), (mx + h * dy / d, my - h * dx / d)]


PLATEN = (NIP_Y, Z_PLATEN)
_th = math.radians(80)
GA = (PIVOT[0] + cd(N_PINION, N_A) * math.cos(_th), PIVOT[1] + cd(N_PINION, N_A) * math.sin(_th))
GB = max(circles(GA, cd(N_A, N_B), TAK, cd(N_B, N_TAK)), key=lambda p: p[1])


def mesh_phase(n_drv, ph_drv, p, n_drn, q):
    """Fase waarbij tand van p in de kuil van q valt."""
    a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    t = ((a - ph_drv) / (360 / n_drv)) % 1.0
    return a + 180 - (0.5 - t) * (360 / n_drn) - 0 * 360


PH_PIN = 0.0
PH_PLA = mesh_phase(N_PINION, PH_PIN, PIVOT, N_PLATEN, PLATEN)
PH_A = mesh_phase(N_PINION, PH_PIN, PIVOT, N_A, GA)
PH_B = mesh_phase(N_A, PH_A, GA, N_B, GB)
PH_T = mesh_phase(N_B, PH_B, GB, N_TAK, TAK)

X_CH = (XC - LABEL_H / 2 - LABEL_CLR / 2, XC + LABEL_H / 2 + LABEL_CLR / 2)   # labelkanaal
STANDOFF = [(4.8, 25.6), (32.8, 7.2), (32.8, 13.4)]     # afstandsbussen motorplaat, (y, z)
BULK_SCREW_Y = (6.0, 32.0)
MAGNETS = [(4.6, 4.8), (33.4, 4.8), (22.5, 4.6)]
YC, ZC = CELL_YZ
NOTCH = (13.0, 25.0, 25.9)                              # doorgang flexkabel bovenlangs
DOOR_SCREW = 35.2
GOOT_SCREW = (4.8, 31.6)
SENS_SCREW = [(6.7, 34.3), (16.1, 34.3)]
DOOR = (38.9, 90.3, 20.3, 35.1)


# ------------------------------------------------------------------ geprinte delen
def usb_gat(s):
    z0 = PCB_Z + PCB_T
    s = s.cut(ybox(USB_X - 4.8, USB_X + 4.8, W - 3, W + 1, z0 - 0.25, z0 + 3.55))
    return s.cut(ybox(USB_X - 6.4, USB_X + 6.4, W - 1.0, W + 1, z0 - 1.7, z0 + 5.0).edges("|Y").fillet(1.5))


def onderschaal():
    s = profile(0, 2, L).cut(profile(WALL, 0, L - WALL, 2.0))
    s = s.cut(ybox(-1, L + 1, -1, W + 1, SPLIT, T + 1))
    # zadel onder de draaipen en steunrib onder de invoerrichel
    s = s.union(ybox(2.0, 3.6, PIVOT[0] - 1.8, PIVOT[0] + 1.8, WALL - 0.1, PIVOT[1]).cut(xcyl(*PIVOT, SHAFT_D + 0.1, 0, 9)))
    s = s.union(ybox(6.0, 17.0, WALL - 0.1, 2.7, 9.0, Z_FLOOR - 1.2))
    # sleuven in de zijwanden, open naar de neus, met inloopschuinte
    s = s.cut(ybox(1, X_CH[1], -1, WALL + 0.01, Z_FLOOR, Z_FLOOR + 1.95))
    s = s.cut(ybox(1, X_CH[1], W - WALL - 0.01, W + 1, Z_FLOOR, Z_FLOOR + 1.95))
    funnel = (cq.Workplane("YZ").polyline([(-0.1, Z_FLOOR - 0.9), (1.2, Z_FLOOR), (1.2, Z_FLOOR + 1.95), (-0.1, Z_FLOOR + 2.7)]).close().extrude(X_CH[1] - 5.6).translate((5.6, 0, 0)))
    s = s.cut(funnel)
    s = s.cut(zcyl(*GOOT_SCREW, 2.3, -1, 3)).cut(zcyl(*GOOT_SCREW, 4.2, -1, 0.9))
    # veerkommen, uitsparing onder rolwiel, vlag en klemknop
    for x in (XC - 3.6, XC + 3.6):
        s = s.cut(zcyl(x, 25.7, 3.5, 1.2, 2.5))
    s = s.cut(ybox(23.2, 27.8, 13.2, 24.8, 1.1, 2.5))
    s = s.cut(ybox(XC - 4, XC + 4, 27.6, 32.6, 1.3, 2.5))
    s = s.cut(ybox(XC - 5.6, XC + 5.6, 2.7, 6.3, -1, 3))
    # opsluitribben voor het tussenschot
    for y0, y1 in ((WALL - 0.1, 3.0), (W - 3.0, W - WALL + 0.1)):
        s = s.union(ybox(X_BULK[1] + 0.1, X_BULK[1] + 1.1, y0, y1, 1.9, SPLIT - 0.3))
    for y in BULK_SCREW_Y:
        s = s.cut(zcyl(sum(X_BULK) / 2, y, 2.3, -1, 3)).cut(zcyl(sum(X_BULK) / 2, y, 4.2, -1, 0.9))
    # accuvak: opening met deurtje, scheidingsrib, contactsleuven
    x0, x1, y0, y1 = DOOR
    s = s.cut(ybox(x0, x1, y0, y1, -1, 3))
    s = s.cut(ybox(x1 - 0.1, x1 + 1.7, 27.0, 33.4, 0.9, 3))                 # lip van het deurtje
    s = s.union(ybox(33.6, 36.8, YC - 4.8, YC + 4.8, 1.9, 7.4)).cut(zcyl(DOOR_SCREW, YC, 1.6, -1, 6.9))
    for xa in (CELL_X0 - 2.0, CELL_X0 + CELL_L + 1.3):
        rib = ybox(xa - 0.2, xa + 1.8, 22.0, 34.6, 1.9, 14.5).cut(ybox(xa + 0.4, xa + 1.2, 24.4, 33.2, 4.7, 15)).cut(ybox(xa - 1, xa + 3, 25.6, 32.0, 5.5, 15))
        s = s.union(rib)
    s = s.cut(ybox(33.5, x0 + 0.1, YC - 3.4, YC + 3.4, -1, 2.2))
    # draagrand voor de printplaat en schroefkolom achterin
    for y0, y1 in ((WALL - 0.1, PCB_Y[0] + 1.0), (PCB_Y[1] - 1.0, W - WALL + 0.1)):
        s = s.union(ybox(37, 94, y0, y1, PCB_Z - 1.5, PCB_Z))
    s = s.union(zcyl(*COL, 4.2, 1.9, PCB_Z)).cut(zcyl(*COL, 2.3, -1, 20)).cut(zcyl(*COL, 4.2, -1, 6.0))
    s = s.union(zcyl(*COL, 5.6, 1.0, 7.4).cut(zcyl(*COL, 4.2, -1, 6.0)).cut(zcyl(*COL, 2.3, -1, 20)))
    return usb_gat(s)


def labelgoot():
    """Voorplaat met de twee richels waar het label over schuift; valt van boven in de onderschaal."""
    s = profile(WALL + 0.1, *X_FRONT, 1.9).cut(ybox(0, 10, 0, W, Z_FLOOR, T))
    s = s.cut(ybox(0, 9, PIVOT[0] - 2.0, PIVOT[0] + 2.0, 0, PIVOT[1] + 0.05)).cut(xcyl(*PIVOT, SHAFT_D + 0.1, 0, 9))
    for y0, y1, n0, n1 in ((WALL + 0.1, 13.6, WALL + 0.1, 6.4), (24.4, W - WALL - 0.1, 24.4, W - WALL - 0.1)):
        s = s.union(ybox(5.6, 17.2, y0, y1, Z_FLOOR - 1.2, Z_FLOOR)).union(ybox(3.5, 5.7, n0, n1, Z_FLOOR - 1.2, Z_FLOOR))
        for x0, x1 in ((X_CH[0] - 0.6, X_CH[0]), (X_CH[1], X_CH[1] + 0.6)):
            s = s.union(ybox(x0, x1, y0, y1, Z_FLOOR - 0.1, Z_FLOOR + 1.4))
    s = s.cut(ybox(XC - 2.2, XC + 2.2, 28.3, 32.1, Z_FLOOR - 1.4, Z_FLOOR + 0.1))         # venster labelsensor
    s = s.union(ybox(3.5, 7.4, 29.0, 34.2, WALL + 0.05, 6.4)).cut(zcyl(*GOOT_SCREW, 1.6, 0, 5.8))
    for x, y in SENS_SCREW:
        s = s.union(zcyl(x, y, 2.4, 9.25, Z_FLOOR - 1.1)).cut(zcyl(x, y, 1.25, 9.0, Z_FLOOR - 0.3))
    for y, z in MAGNETS:
        s = s.cut(xcyl(y, z, 4.1, 1.9, 3.1))
    return s


def bovenschaal():
    s = profile(0, 2, L).cut(profile(WALL, 0, L - WALL, 2.0))
    s = s.cut(ybox(-1, L + 1, -1, W + 1, -1, SPLIT))
    # centreerrand die in de onderschaal valt
    lip = ybox(38, 92, WALL + 0.15, WALL + 1.0, SPLIT - 0.8 + 1.4, SPLIT + 2.0)
    # printplaat van bovenaf klemmen
    for x0, x1, y0, y1 in ((44, 49.5, WALL - 0.1, PCB_Y[0] + 0.65), (51.5, 54.5, PCB_Y[1] - 0.65, W - WALL + 0.1), (73.5, 77, PCB_Y[1] - 0.65, W - WALL + 0.1)):
        s = s.union(ybox(x0, x1, y0, y1, PCB_Z + PCB_T + 0.1, T - 1))
    # schroeven in het tussenschot
    for y in BULK_SCREW_Y:
        s = s.cut(zcyl(sum(X_BULK) / 2, y, 2.3, T - 3, T + 1)).cut(zcyl(sum(X_BULK) / 2, y, 4.2, T - 0.9, T + 1))
    # schroefkolom achterin
    s = s.union(zcyl(*COL, 3.8, PCB_Z + PCB_T + 0.05, T - 1)).cut(zcyl(*COL, 1.7, 0, PCB_Z + PCB_T + 8))
    # display: venster en ligplaats van het module
    ox, oy = OLED
    s = s.cut(ybox(ox - 9.6, ox + 14.4, oy - 3.6, oy + 3.6, T - 3, T + 1))
    s = s.cut(ybox(ox - 19.3, ox + 19.3, oy - 6.3, oy + 6.3, T - WALL - 0.1, T - WALL + 0.9))
    for x0, x1 in ((ox - 19.3 - 1.2, ox - 19.3), (ox + 19.3, ox + 20.5)):
        s = s.union(ybox(x0, x1, oy - 4, oy + 4, T - 5.0, T - 1))
    # knop en lampje
    s = s.cut(zcyl(*BTN, 8.4, T - 3, T + 1)).cut(zcyl(*LED, 2.0, T - 3, T + 1))
    s = usb_gat(s)
    # greepgroeven
    for i in range(12):
        x = 40 + i * 3.4
        for y in (-0.01, W - 0.49):
            if y > 1 and abs(x - USB_X) < 9:
                continue
            s = s.cut(ybox(x, x + 1.2, y, y + 0.5, SPLIT + 1.5, T - 5))
    return s


def neuskap():
    s = profile(0, 0, 2)
    s = s.edges("<X").chamfer(0.8)
    for y0, y1 in ((0.0, WALL - 0.05), (W - WALL + 0.05, W)):       # sluit de voorkant van de labelsleuf
        s = s.union(ybox(1.9, X_CH[0], y0, y1, Z_FLOOR + 0.1, Z_FLOOR + 1.85))
    for y, z in MAGNETS:
        s = s.cut(xcyl(y, z, 4.1, 0.9, 2.1))
    arrow = cq.Workplane("YZ").polyline([(13, 9.6), (22, 9.6), (22, 7.8), (26, 10.6), (22, 13.4), (22, 11.6), (13, 11.6)]).close().extrude(0.5)
    return s.cut(arrow)


def tussenschot():
    x0, x1 = X_BULK
    s = profile(WALL + CLR, x0, x1, 1.8)
    # koparm
    s = s.union(ybox(5.0, x0 + 0.1, NIP_Y - 1.5, NIP_Y + 1.5, Z_HEAD + HEAD_T + 0.5, 25.6))
    s = s.union(ybox(5.0, x0 + 0.1, NIP_Y - 4.0, NIP_Y + 4.0, Z_HEAD + HEAD_T, Z_HEAD + HEAD_T + 2.0))
    # flexkabel van de kop
    s = s.cut(ybox(x0 - 1, x1 + 1, NOTCH[0], NOTCH[1], NOTCH[2], T))
    # aanvoerspoel: vaste stift
    s = s.union(xcyl(*SUP, 3.0, 4.6, x0 + 0.1))
    # doorvoer opwikkelas, draaipen, rolas (boogvormige sleuf), assen van de tussenwielen
    s = s.cut(xcyl(*TAK, 4.6, x0 - 1, x1 + 1)).cut(xcyl(*PIVOT, SHAFT_D - 0.02, x0 - 1, x1 + 1))
    for i in range(9):
        s = s.cut(xcyl(*rot(PLATEN, PIVOT, OPEN_DEG * 1.15 + (4.2 - OPEN_DEG * 1.15) * i / 8), SHAFT_D + 0.6, x0 - 1, x1 + 1))
    for p in (GA, GB):
        s = s.cut(xcyl(*p, 2.0, x1 - 2.0, x1 + 1))
    # draden van de sensorprint
    s = s.cut(ybox(x0 - 1, x1 + 1, 29.0, 34.0, 1, 5.0))
    # schroefgaten: onder, boven en voor de motorplaat
    xm = (x0 + x1) / 2
    for y in BULK_SCREW_Y:
        s = s.cut(zcyl(xm, y, 1.6, 0, 7.0)).cut(zcyl(xm, y, 1.6, T - 9, T))
    for p in STANDOFF:
        s = s.cut(xcyl(*p, 1.6, x0 + 0.4, x1 + 1))
    return s


def motorplaat():
    x0, x1 = X_MPL
    s = profile(WALL + CLR, x0, x1, 1.8)
    s = s.cut(ybox(x0 - 1, x1 + 1, NOTCH[0], NOTCH[1], NOTCH[2] - 0.0, T))
    s = s.cut(ybox(x0 - 1, x1 + 1, 29.0, 34.0, 1, 4.6))                          # draden sensorprint
    for p in STANDOFF:
        s = s.union(xcyl(*p, 4.0, X_BULK[1] + 0.02, x0 + 0.1))
        s = s.cut(xcyl(*p, 2.2, X_BULK[1] - 1, x1 + 1)).cut(xcyl(*p, 4.0, x1 - 2.0, x1 + 1))
    # motor: as, kraag en twee M1.6 schroeven
    s = s.cut(xcyl(*PIVOT, 4.4, x0 - 1, x1 + 1))
    for dy in (-4.5, 4.5):
        s = s.cut(xcyl(PIVOT[0] + dy, PIVOT[1], 1.8, x0 - 1, x1 + 1)).cut(xcyl(PIVOT[0] + dy, PIVOT[1], 3.4, x0 - 1, x1 - 1.6))
    for p in (GA, GB):
        s = s.cut(xcyl(*p, 2.0, x0 - 1, x0 + 3.0))
    s = s.cut(xcyl(*TAK, 3.2, x0 - 1, x0 + 3.5))
    s = s.cut(xcyl(*PLATEN, SHAFT_D + 1.6, x0 - 1, x0 + 1.0)).cut(xcyl(*rot(PLATEN, PIVOT, OPEN_DEG), SHAFT_D + 1.6, x0 - 1, x0 + 1.0))
    return s


def juk(open_=False):
    """Verende juk met de drukrol; draait om de draaipen."""
    s = None
    for x0, x1 in (X_ARM_F, X_ARM_R):
        arm = cq.Workplane("YZ").polyline([(3.0, 5.3), (6.2, 5.0), (10.0, 5.2), (19.0, 5.2), (24.0, 5.0), (27.9, 5.0), (27.9, 9.2), (24.0, 9.6), (21.5, 11.0), (7.5, 11.0), (6.0, 9.0), (3.0, 7.8)]).close().extrude(x1 - x0).translate((x0, 0, 0))
        s = arm if s is None else s.union(arm)
    s = s.union(ybox(X_ARM_F[0], X_ARM_R[1], 23.5, 27.9, 5.0, 9.2))               # veerbalk
    s = s.union(ybox(X_ARM_F[0], X_ARM_R[1], 3.0, 5.6, 5.3, 7.8))                  # balk boven de klemknop
    s = s.union(ybox(XC - 2.5, XC + 2.5, 27.8, 31.8, 5.0, 5.8))                    # vlag voor de klemsensor
    for x in (XC - 3.6, XC + 3.6):
        s = s.cut(zcyl(x, 25.7, 3.4, 4.0, 8.4))
    s = s.cut(xcyl(*PIVOT, SHAFT_D + 0.15, 0, 25)).cut(xcyl(*PLATEN, SHAFT_D + 0.1, 0, 25))
    s = s.cut(ybox(X_ARM_F[1], X_ARM_R[0], 14.0, 23.45, 0, 20))
    return turn(s, open_)


def turn(s, open_):
    return s.rotate((0, *PIVOT), (1, *PIVOT), OPEN_DEG) if open_ else s


def klemknop(open_=False):
    s = ybox(XC - 5.3, XC + 5.3, 3.0, 6.0, -1.2, 2.3).edges("|Z").fillet(1.2)
    s = s.edges("<Z").fillet(0.5)
    s = s.union(ybox(XC - 7.0, XC + 7.0, 3.3, 6.0, 2.2, 3.2)).union(ybox(XC - 5.0, XC + 5.0, 3.2, 5.4, 3.1, 5.0))
    return s.translate((0, 0, 0.95)) if open_ else s


def opwikkelas():
    hexa = cq.Workplane("YZ").polygon(6, 3.6 / math.cos(math.pi / 6)).extrude(23.3 - 4.6).translate((4.6, *TAK))
    return hexa.union(xcyl(*TAK, 7.0, 23.2, 24.0)).union(xcyl(*TAK, 3.0, 23.9, 31.2)).union(xcyl(*TAK, 4.3, 20.0, 23.3))


def spoel(core, at, hexbore):
    x0, x1 = XC - RIB_W / 2 - 1.0, XC + RIB_W / 2 + 1.0
    s = xcyl(*at, core, x0, x1).union(xcyl(*at, SPOOL_OD, x0, x0 + 0.8)).union(xcyl(*at, SPOOL_OD, x1 - 0.8, x1))
    if hexbore:
        return s.cut(cq.Workplane("YZ").polygon(6, 3.95 / math.cos(math.pi / 6)).extrude(40).translate((0, *at)))
    return s.cut(xcyl(*at, 3.3, 0, 40))


CAS_Z = (13.4, 27.7)
CAS_Y = (2.35, W - 2.35)
CAS_X = (2.3, 19.7)
CAS_SCREW = [(3.9, 26.6), (3.9, 15.9), (W - 3.9, 26.6), (W - 3.9, 15.9)]
PINS = [(13.6, 14.4), (24.4, 14.4)]


def cassette():
    y0, y1 = CAS_Y
    z0, z1 = CAS_Z
    full = ybox(CAS_X[0], CAS_X[1] - 1.05, y0, y1, z0, z1).edges("|X and >Z").fillet(2.0)
    s = full.cut(ybox(CAS_X[0] + 1.2, 30, y0 + 1.0, y1 - 1.0, z0 - 1, z1 + 1))
    for y, z in CAS_SCREW:
        s = s.union(xcyl(y, z, 2.8, CAS_X[0] + 0.5, CAS_X[1] - 1.05).intersect(full)).cut(xcyl(y, z, 1.25, 8, 40))
    for y, z in PINS:
        s = s.union(xcyl(y, z, 1.8, CAS_X[0] + 0.5, CAS_X[1] - 1.05))
        s = s.union(ybox(CAS_X[0], CAS_X[0] + 1.2, y - 1.2, y + 1.2, z - 0.9, z + 2))
    s = s.cut(ybox(1, CAS_X[0] + 2, NIP_Y - 4.5, NIP_Y + 4.5, z0 - 1, 17.4))      # zicht op de kop
    s = s.cut(xcyl(NIP_Y, 23.0, 6.0, 1, CAS_X[0] + 2))                             # vingergat
    return s


def cassettedeksel(side):
    y0, y1 = (CAS_Y[0], 15.6) if side == 0 else (22.4, CAS_Y[1])
    at = SUP if side == 0 else TAK
    s = ybox(CAS_X[1] - 1.0, CAS_X[1], y0, y1, CAS_Z[0], CAS_Z[1])
    s = s.edges("|X and >Z and " + ("<Y" if side == 0 else ">Y")).fillet(2.0)
    s = s.cut(ybox(0, 40, NIP_Y - 4.6, NIP_Y + 4.6, 0, 18.0))
    s = s.cut(ybox(0, 40, NOTCH[0] - 0.4, NOTCH[1] + 0.4, 25.0, 40))
    s = s.cut(xcyl(*at, 5.0 if side else 3.6, 0, 40))
    for y, z in CAS_SCREW[2 * side:2 * side + 2]:
        s = s.cut(xcyl(y, z, 1.8, 0, 40))
    return s


def accudeurtje():
    x0, x1, y0, y1 = DOOR
    s = ybox(x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, 0, 1.9).intersect(profile(0, 0, L))
    s = s.union(ybox(x1 - 1.0, x1 + 1.5, 27.2, 33.2, 1.0, 1.9))
    s = s.union(ybox(33.6, x0 + 0.4, YC - 3.2, YC + 3.2, 1.2, 2.1)).union(ybox(x0 - 0.9, x0 + 0.4, YC - 3.2, YC + 3.2, 0, 2.1))
    s = s.cut(zcyl(DOOR_SCREW, YC, 2.2, -1, 3))
    return s.cut(xcyl(YC, ZC, CELL_D + 0.4, 0, L))


def knopkap(pressed=False):
    s = zcyl(*BTN, 8.0, T - 2.6, T + 0.6).edges(">Z").fillet(0.6)
    s = s.union(zcyl(*BTN, 10.0, T - 3.4, T - 2.15)).union(zcyl(*BTN, 3.4, PCB_Z + PCB_T + 1.65, T - 3))
    return s


# ------------------------------------------------------------------ gekochte delen (vereenvoudigd)
def koopdelen(open_=False):
    d = {}
    pl = rot(PLATEN, PIVOT, OPEN_DEG) if open_ else PLATEN
    d["drukrol (siliconenslang 3x8)"] = xcyl(*pl, 2 * PLATEN_R, XC - 6, XC + 6).cut(xcyl(*pl, SHAFT_D, 0, 40))
    d["rolas 3 mm"] = xcyl(*pl, SHAFT_D, X_ARM_F[0], X_GEAR[1])
    d["draaipen 3 mm"] = xcyl(*PIVOT, SHAFT_D, 2.1, X_BULK[1] - 0.1)
    d["as tussenwiel A 2 mm"] = xcyl(*GA, 2, X_BULK[1] - 1.9, X_MPL[0] + 2.9)
    d["as tussenwiel B 2 mm"] = xcyl(*GB, 2, X_BULK[1] - 1.9, X_MPL[0] + 2.9)
    y, z = PIVOT
    x = X_MPL[1]
    gl, gw, gh = MOTOR_GB
    m = ybox(x, x + gl, y - gw / 2, y + gw / 2, z - gh / 2, z + gh / 2)
    can = xcyl(y, z, 12, x + gl, x + gl + MOTOR_CAN).intersect(ybox(x, x + 60, y - 6, y + 6, z - 5, z + 5))
    enc = ybox(x + gl + MOTOR_CAN, x + gl + MOTOR_CAN + MOTOR_ENC, y - 6.2, y + 6.2, z - 6.2, z + 6.2)
    shaft = xcyl(y, z, 3, x - 10, x).intersect(ybox(0, x + 1, y - 5, y + 5, z - 5, z + 1.0)).union(xcyl(y, z, 4, x - 0.7, x))
    d["motor N20 met encoder"] = m.union(can).union(enc).union(shaft)
    d["accu 14500"] = xcyl(YC, ZC, CELL_D, CELL_X0, CELL_X0 + CELL_L)
    d["printkop (donor)"] = ybox(XC - HEAD_X / 2, XC + HEAD_X / 2, NIP_Y + HEAD_LINE - HEAD_Y / 2, NIP_Y + HEAD_LINE + HEAD_Y / 2, Z_HEAD + 0.02, Z_HEAD + HEAD_T)
    for n, at, od, core in (("lint aanvoer", SUP, WOUND_OD, CORE_SUPPLY), ("lint opgewikkeld", TAK, 9.0, CORE_TAKEUP)):
        d[n] = xcyl(*at, od, XC - RIB_W / 2, XC + RIB_W / 2).cut(xcyl(*at, core, 0, 40))
    ox, oy = OLED
    d["display 0,91 inch"] = ybox(ox - 19, ox + 19, oy - 6, oy + 6, T - WALL - 2.5, T - WALL - 1.3).union(ybox(ox - 13, ox + 17, oy - 5.7, oy + 5.7, T - WALL - 1.3, T - WALL + 0.1))
    for i, x in enumerate((XC - 3.6, XC + 3.6)):
        top = 8.4 if not open_ else 8.4 - OPEN_DROP * 15.7 / 9 + 0.05
        d[f"drukveer {i + 1}"] = zcyl(x, 25.7 if not open_ else 25.3, 2.9, 1.25, top)
    return d


def printplaat():
    """Print met de onderdelen die ruimte innemen; plaatsen gelijk aan elektronica/ontwerp.py."""
    s = ybox(*PCB_X, *PCB_Y, PCB_Z, PCB_Z + PCB_T).cut(zcyl(*COL, 2.4, 0, 40))
    z = PCB_Z + PCB_T
    for cx, cy, dx, dy, h in ((82.75, 12.4, 25.5, 18.0, 3.1), (USB_X, 32.3, 8.94, 7.3, 3.2), (BTN[0], BTN[1], 5.1, 5.1, 1.5), (65.4, 7.55, 6.6, 6.6, 5.4), (58.2, 7.55, 6.6, 6.6, 5.4),
                              (40.4, 19.4, 5.6, 12.6, 2.0), (38.6, 7.45, 4.4, 8.6, 5.0), (38.6, 30.95, 4.4, 7.6, 5.0), (50.95, 15.3, 5.0, 5.0, 4.0), (46.0, 17.5, 2.5, 10.2, 2.5), (70.3, 31.2, 3.9, 4.9, 1.7), (52.0, 20.95, 4.4, 5.0, 1.2), (61.6, 14.2, 4.6, 2.7, 2.4)):
        s = s.union(ybox(cx - dx / 2, cx + dx / 2, cy - dy / 2, cy + dy / 2, z - 0.01, z + h))
    return s


SENSOR = (XC - 6.0, XC + 6.0, 28.2, 35.6, 8.2, 9.2)


def sensorprint():
    x0, x1, y0, y1, z0, z1 = SENSOR
    b = ybox(*SENSOR)
    for x, y in SENS_SCREW:
        b = b.cut(zcyl(x, y, 1.9, 0, 40))
    return b.union(ybox(XC - 1.8, XC + 1.8, 28.75, 31.65, z1, z1 + 1.7)).union(ybox(XC - 1.8, XC + 1.8, 28.75, 31.65, z0 - 1.7, z0))


def printed(open_=False):
    return {
        "01-onderschaal": onderschaal(), "02-bovenschaal": bovenschaal(), "03-neuskap": neuskap(),
        "04-tussenschot": tussenschot(), "05-motorplaat": motorplaat(), "06-juk": juk(open_), "07-klemknop": klemknop(open_),
        "08-opwikkelas": opwikkelas(), "16-labelgoot": labelgoot(), "09-spoel-aanvoer": spoel(CORE_SUPPLY, SUP, False), "10-spoel-opwikkel": spoel(CORE_TAKEUP, TAK, True),
        "11-cassette": cassette(), "12-cassettedeksel-links": cassettedeksel(0), "13-cassettedeksel-rechts": cassettedeksel(1),
        "14-accudeurtje": accudeurtje(), "15-knopkap": knopkap(),
        "20-rondsel-14t": gear(N_PINION, *X_GEAR, PIVOT, PH_PIN, 3.05, 2.55),
        "21-rolwiel-16t": turn(gear(N_PLATEN, *X_GEAR, PLATEN, PH_PLA + (OPEN_DEG * N_PINION / N_PLATEN if open_ else 0), 2.95), open_),
        "22-tussenwiel-a-16t": gear(N_A, *X_GEAR, GA, PH_A, 2.1),
        "23-tussenwiel-b-15t": gear(N_B, 24.15, X_GEAR[1], GB, PH_B, 2.1),
        "24-opwikkelwiel-12t": gear(N_TAK, 24.45, 27.4, TAK, PH_T, 3.15),
    }


def label(shift=11.0, closed=True):
    z = Z_HEAD - LABEL_T if closed else Z_FLOOR + 0.02
    y1 = NIP_Y + shift
    s = ybox(XC - LABEL_H / 2, XC + LABEL_H / 2, y1 - LABEL_LEN, y1, z, z + LABEL_T)
    for yy in (y1 - 8, y1 - LABEL_LEN + 3):
        s = s.cut(ybox(XC - 1.5, XC + 1.5, yy, yy + 5, 0, 40))
    return s
