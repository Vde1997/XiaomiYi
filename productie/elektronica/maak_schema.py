"""Schrijft een KiCad 7-schema uit ontwerp.py. Elke pin krijgt een netlabel; blokken staan per functie bij elkaar."""
import sys, uuid, re
import ontwerp as O

name = sys.argv[1]
parts = {"hoofdprint": O.HOOFD, "sensorprint": O.SENSOR, "kopadapter": O.ADAPTER}[name]
NS = uuid.UUID("6f1c7a2e-0000-4000-8000-000000000000")
uid = lambda *a: str(uuid.uuid5(NS, name + "|".join(map(str, a))))
G = 2.54
BLOK = [("Besturing", ["U1", "R1", "C1", "C2", "C3", "SW1", "R2", "C4", "D1", "R3"]),
        ("USB-C en laden", ["J1", "R4", "R5", "U2", "U3", "R6", "R7", "R8", "TH1", "C5", "C6", "D2", "R9", "R10", "R11"]),
        ("Accu en beveiliging", ["J2", "U4", "U5", "R12", "C7", "R13", "R14", "R15", "C8"]),
        ("3,3 V", ["U6", "C9", "C10"]),
        ("Kopspanning", ["U7", "L1", "D3", "C11", "C12", "R16", "R17", "R18", "R19", "C13", "R20", "C14", "C15", "Q1", "Q2", "R21", "R22", "C16"]),
        ("Printkop", ["J3", "R23", "R24", "R25", "R26", "R27", "R28", "R29", "C17", "C18"]),
        ("Motor en encoder", ["U8", "C19", "C20", "C21", "J4", "R30", "R31"]),
        ("Sensoren, display, meetpunten", ["J5", "Q3", "R32", "J6", "R33", "R34", "TP1", "TP2", "TP3", "TP4", "TP5"])]
if name != "hoofdprint":
    BLOK = [(name, [p[0] for p in parts])]
ref = {p[0]: p for p in parts}


def order(k):
    m = re.match(r"([A-Z]*)(\d*)", k)
    return (m.group(1), int(m.group(2) or 0))


def shape(p):
    pins = list(p[4].items())
    two = len(pins) == 2 and p[0][0] in "RCLDT"
    if two:
        return {"l": pins[:1], "r": pins[1:], "w": 3 * G, "two": True}
    if len(pins) <= 5 and p[0][0] in "JPTQS":
        return {"l": pins, "r": [], "w": 4 * G, "two": False}
    if p[0][0] == "J":
        h = (len(pins) + 1) // 2
        return {"l": pins[:h], "r": pins[h:], "w": 8 * G, "two": False}
    h = (len(pins) + 1) // 2
    return {"l": pins[:h], "r": pins[h:], "w": 8 * G, "two": False}


def libsym(p):
    s = shape(p); w = s["w"] / 2; n = max(len(s["l"]), len(s["r"])); hh = (n - 1) / 2 * G
    top, bot = hh + G, -hh - G
    if s["two"]:
        top, bot = 1.016, -1.016
    out = [f'    (symbol "pp:{p[0]}" (pin_names (offset 0.5){" hide" if s["two"] else ""}) (in_bom yes) (on_board yes)',
           f'      (property "Reference" "{re.sub(chr(92)+"d+","",p[0])}" (at 0 {top + 1.3:.3f} 0) (effects (font (size 1.27 1.27))))',
           f'      (property "Value" "{p[1]}" (at 0 {bot - 1.3:.3f} 0) (effects (font (size 1.27 1.27))))',
           f'      (property "Footprint" "{p[2]}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))', '      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
           f'      (symbol "{p[0]}_0_1" (rectangle (start {-w + G:.3f} {top:.3f}) (end {w - G:.3f} {bot:.3f}) (stroke (width 0.2) (type default)) (fill (type background))))', f'      (symbol "{p[0]}_1_1"']
    pos = {}
    for side, lst in (("l", s["l"]), ("r", s["r"])):
        h0 = (len(lst) - 1) / 2 * G if not s["two"] else 0
        h0 = hh if not s["two"] else 0
        for i, (num, (nm, net)) in enumerate(lst):
            y = h0 - i * G
            x, a = (-w, 0) if side == "l" else (w, 180)
            out.append(f'        (pin passive line (at {x:.3f} {y:.3f} {a}) (length {G}) (name "{nm}" (effects (font (size 1.0 1.0)))) (number "{num}" (effects (font (size 1.0 1.0)))))')
            pos[num] = (x, y, side)
    out += ["      )", "    )"]
    return "\n".join(out), pos, top - bot


W = 420 if name == "hoofdprint" else 210
libs, body = [], []
x0, y0 = 20.0, 26.0
root = uid("root")
cx, cy, colw, blokh = x0, y0, 0, 0
snap = lambda v: round(v / 1.27) * 1.27
bx, by, rowh = 20.0, 28.0, 0.0
for title, refs in BLOK:
    refs = [r for r in refs if r in ref]
    # grote delen in een kolom, kleine delen in rijen ernaast
    big = [r for r in refs if not shape(ref[r])["two"] and len(ref[r][4]) > 5]
    small = [r for r in refs if r not in big]
    cols, place = [], {}
    x, ymax = 0.0, 0.0
    for r in big:
        h = libsym(ref[r])[2]
        place[r] = (x + 32, h / 2 + 8); ymax = max(ymax, h + 14); x += 66
    n = 0; per = 6
    for i, r in enumerate(small):
        h = max(12.7, libsym(ref[r])[2] + 6)
        if n == 0 or yy + h > max(ymax, 78):
            if n: x += 48
            yy = 4.0; n = 1
        place[r] = (x + 24, yy + h / 2 + 3); yy += h; ymax = max(ymax, yy)
    width = x + (48 if small else 0)
    if bx + width > W - 10:
        bx, by, rowh = 20.0, by + rowh + 14, 0.0
    body.append(f'  (rectangle (start {bx - 3:.2f} {by - 6:.2f}) (end {bx + width + 1:.2f} {by + ymax + 6:.2f}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid {uid("rect", title)}))')
    body.append(f'  (text "{title}" (at {bx:.2f} {by - 1.5:.2f} 0) (effects (font (size 2.2 2.2) bold) (justify left bottom)) (uuid {uid("t", title)}))')
    for r, (px, py) in place.items():
        p = ref[r]; ls, pos, _ = libsym(p); libs.append(ls)
        X, Yy = snap(bx + px), snap(by + py)
        body.append(f'  (symbol (lib_id "pp:{r}") (at {X:.3f} {Yy:.3f} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {uid("s", r)})')
        s = shape(p); n_ = max(len(s["l"]), len(s["r"])); top = 1.016 if s["two"] else (n_ + 1) / 2 * G
        body.append(f'    (property "Reference" "{r}" (at {X:.3f} {Yy - top - 1.0:.3f} 0) (effects (font (size 1.27 1.27))))\n    (property "Value" "{p[1]}" (at {X:.3f} {Yy + top + 1.0:.3f} 0) (effects (font (size 1.1 1.1))))\n    (property "Footprint" "{p[2]}" (at {X:.3f} {Yy:.3f} 0) (effects (font (size 1.27 1.27)) hide))\n    (property "LCSC" "{p[3]}" (at {X:.3f} {Yy:.3f} 0) (effects (font (size 1.27 1.27)) hide))')
        for num in pos:
            body.append(f'    (pin "{num}" (uuid {uid("p", r, num)}))')
        body.append(f'    (instances (project "{name}" (path "/{root}" (reference "{r}") (unit 1))))\n  )')
        for num, (dx, dy, side) in pos.items():
            net = p[4][num][1]; ax, ay = X + dx, Yy - dy
            if net is None:
                body.append(f'  (no_connect (at {ax:.3f} {ay:.3f}) (uuid {uid("nc", r, num)}))'); continue
            a, j = (180, "right") if side == "l" else (0, "left")
            body.append(f'  (global_label "{net}" (shape passive) (at {ax:.3f} {ay:.3f} {a}) (fields_autoplaced) (effects (font (size 1.0 1.0)) (justify {j})) (uuid {uid("g", r, num)}))')
    bx += width + 10; rowh = max(rowh, ymax)
H = by + rowh + 30
paper = f'(paper "User" {W + 10:.1f} {H:.1f})'
sch = f'(kicad_sch (version 20230121) (generator pocketprinter)\n  (uuid {root})\n  {paper}\n  (title_block (title "Pocketprinter {name}") (date "2026-12-22") (rev "A") (comment 1 "Gegenereerd uit ontwerp.py"))\n  (lib_symbols\n' + "\n".join(libs) + "\n  )\n" + "\n".join(body) + f'\n  (sheet_instances (path "/" (page "1")))\n)\n'
open(f"uit/{name}.kicad_sch", "w").write(sch)
