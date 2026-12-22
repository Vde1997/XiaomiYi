"""Bouwt de complete onderdelenlijst (xlsx) en het uploadpakket voor een box-build-fabrikant."""
import sys, csv, os, zipfile, glob
sys.path.insert(0, "elektronica")
from ontwerp import HOOFD, SENSOR
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
MPN = {r["Designator"]: r["MPN"] for f in glob.glob("elektronica/productie/*/*BOM*.csv") for r in csv.DictReader(open(f))}
VAL = {"accudraden": "wire pads", "LED groen": "LED green 0603", "LED rood": "LED red 0603", "motor + encoder": "JST SH 6-pin vertical", "sensorprint": "JST SH 5-pin vertical", "FFC 16p 0,5 mm": "FFC 16-pin 0.5 mm bottom contact", "10uH 3A": "10 uH, >2 A, 5x5x4 mm", "220u 10V": "220 uF 10 V, 6.3x5.4 mm", "OLED 0,91 inch I2C": "Pin header 1x4, 2.54 mm"}
wb = Workbook(); ws = wb.active; ws.title = "Complete BOM"
head = ["No.", "Section", "Item", "Qty per unit", "Specification", "Manufacturer part number", "LCSC no.", "Reference / where used", "Supplied by"]
rows = []
def board(parts, sec):
    g = {}
    for ref, val, lib, lcsc, _, _ in parts:
        if ref.startswith("TP") or val in ("accudraden",) or (parts is SENSOR and ref[0] == "P"):
            continue
        g.setdefault((val, lib.split(":")[1], lcsc), []).append(ref)
    for (v, fp, l), refs in g.items():
        m = next((MPN[k] for k in MPN if refs[0] in k.split(",") and MPN[k]), v)
        kind = {"R": "Resistor 1 %", "C": "Capacitor", "D": "Diode / LED", "U": "IC / module", "Q": "MOSFET", "J": "Connector", "L": "Inductor", "S": "Switch", "T": "NTC thermistor"}[refs[0][0]]
        rows.append([sec, kind, len(refs), f"{VAL.get(v, v)} ({fp})", "" if refs[0][0] in "RC" and m == v else m, l, ", ".join(refs), "Factory"])
rows += [["A. PCBs", "Main board", 1, "4 layers, 59.5 x 33.2 x 1.6 mm, ENIG, green, top side assembly", "hoofdprint-gerbers.zip", "", "File 1", "Factory"],
         ["A. PCBs", "Sensor board", 1, "2 layers, 12 x 7.4 x 1.0 mm, assembly on both sides", "sensorprint-gerbers.zip", "", "File 2", "Factory"]]
board(HOOFD, "B. Main board parts"); board(SENSOR, "C. Sensor board parts")
for r in csv.DictReader(open("mechaniek/onderdelen.csv")):
    rows.append(["D. 3D printed parts", r["onderdeel"], 1, f'{"MJF PA12, black or grey" if "MJF" in r["materiaal"] else "SLA, tough ABS-like resin, 0.05 mm layers"}; {r["x mm"]} x {r["y mm"]} x {r["z mm"]} mm', r["onderdeel"] + ".step / .stl", "", "3D zip", "Factory"])
E = "E. Purchased parts"
rows += [[E, *x] for x in [
    ["Gear motor with encoder", 1, "N20 size, 6 V DC, 100 rpm, ratio about 1:150, 3 mm D-shaft 10 mm long, hall encoder 7 PPR, 3.3-5 V", "JGA12-N20B 6V 100RPM or equal", "", "Drive", "Factory"],
    ["OLED display 0.91 inch", 1, "128x32, I2C, SSD1306, board 38 x 12 mm, pin order GND-VCC-SCL-SDA", "0.91 inch SSD1306 module", "", "J6", "Factory"],
    ["Thermal print head", 1, "12 mm wide, 96 dots, 203 dpi, max. 13 x 8 x 1.8 mm. Please quote and send data sheet BEFORE production", "see 04_PRINT_HEAD_REQUEST.txt", "", "Glued to part 04", "Factory, to be confirmed"],
    ["Steel shaft 3 mm", 1, "Hardened dowel or silver steel, 3.0 x 20.8 mm", "", "", "Pivot pin", "Factory"],
    ["Steel shaft 3 mm", 1, "Hardened dowel or silver steel, 3.0 x 23.6 mm", "", "", "Roller shaft", "Factory"],
    ["Steel shaft 2 mm", 2, "Hardened dowel or silver steel, 2.0 x 9.8 mm", "", "", "Idler gears", "Factory"],
    ["Silicone tube", 1, "ID 3 x OD 8 mm, 12 mm long, 60 shore A", "", "", "Platen roller", "Factory"],
    ["Compression spring", 2, "OD 3.0 mm, wire 0.3 mm, free length 10 mm, about 0.5 N/mm", "", "", "Clamp", "Factory"],
    ["Wave washer M3", 1, "3 mm bore, spring steel", "", "", "Slip clutch", "Factory"],
    ["Felt ring", 2, "0.5 mm thick, self-adhesive, ID 3.5 x OD 7 mm", "", "", "Slip clutch, spool brake", "Factory"],
    ["Disc magnet", 6, "4 x 1 mm, nickel plated, N45 or stronger", "supermagnete S-04-01-N or equal", "", "Nose cap 3x, part 16 3x", "Factory"],
    ["Screw M2 x 5", 2, "Thread forming for plastic, pan head", "", "", "Part 16, battery door", "Factory"],
    ["Screw M2 x 6", 4, "Thread forming for plastic, pan head", "", "", "Part 04 to shells", "Factory"],
    ["Screw M2 x 10", 3, "Thread forming for plastic, pan head", "", "", "Part 05 to part 04", "Factory"],
    ["Screw M2 x 20", 1, "Thread forming for plastic, pan head", "", "", "Tail, bottom to top shell", "Factory"],
    ["Screw M1.6 x 3", 2, "Thread forming for plastic", "", "", "Sensor board (not longer)", "Factory"],
    ["Screw M1.6 x 4", 2, "Machine screw, pan head", "", "", "Motor", "Factory"],
    ["Screw M1.6 x 5", 4, "Thread forming for plastic", "", "", "Cassette lids", "Factory"],
    ["Battery contact set AA", 1, "Flat plate and spring plate, 9 x 10 mm, nickel plated steel", "", "", "Battery bay", "Factory"],
    ["Cable JST SH 6-pin", 1, "One plug, open wires, 100 mm, AWG 28", "", "", "Motor", "Factory"],
    ["Cable JST SH 5-pin", 1, "One plug, open wires, 100 mm, AWG 28", "", "", "Sensor board", "Factory"],
    ["Wire AWG 22, red and black", 2, "80 mm, silicone", "", "", "Battery contacts to J2", "Factory"],
    ["Thermal transfer ribbon", 1, "Resin, black, 12 mm wide, 8 m", "", "", "Spool 09", "Factory, or by customer"],
    ["Thermally conductive adhesive", 1, "About 0.2 g", "", "", "Print head", "Factory"],
    ["Li-ion cell 14500", 1, "Unprotected, max. 14.3 x 50.5 mm, 3 A continuous", "Vapcell INR14500 L10 or equal", "", "Battery bay", "Customer (not shipped by factory)"]]]
ws.append(head)
for i, r in enumerate(rows, 1):
    ws.append([i, *r])
thin = Side(style="thin", color="D0D3CD")
for c in ws[1]:
    c.font = Font(bold=True, color="1B1600"); c.fill = PatternFill("solid", fgColor="F2C200"); c.alignment = Alignment(vertical="center", wrap_text=True)
prev = None
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(vertical="top", wrap_text=True); c.border = Border(bottom=thin)
        if row[8].value != "Factory": c.fill = PatternFill("solid", fgColor="FFF3C4")
    if row[1].value != prev:
        for c in row: c.border = Border(top=Side(style="medium"), bottom=thin)
        prev = row[1].value
for col, w in zip("ABCDEFGHI", (6, 22, 26, 9, 58, 36, 12, 34, 22)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:I{len(rows)+1}"; ws.row_dimensions[1].height = 30
ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = "1:1"
wb.save("alles-in-een/02_COMPLETE_BOM.xlsx")
print(len(rows), "regels;", sum(r[2] for r in rows), "stuks per apparaat; niet door fabriek:", [r[1] for r in rows if r[7] != "Factory"])
if "--zip" in sys.argv:
    with zipfile.ZipFile("alles-in-een/pocketprinter-revA-PCBWay.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in ("01_QUOTE_REQUEST.txt", "02_COMPLETE_BOM.xlsx", "03_ASSEMBLY_INSTRUCTIONS.pdf", "04_PRINT_HEAD_REQUEST.txt"):
            z.write("alles-in-een/" + f, f)
        for b in ("hoofdprint", "sensorprint"):
            for f in glob.glob(f"bestelpakket/{b}/*"):
                z.write(f, "05_PCB/" + os.path.basename(f))
        for f in ("3d-delen-MJF-PA12.zip", "3d-delen-SLA-hars.zip"):
            z.write("bestelpakket/" + f, "06_3D_PARTS/" + f)
        z.write("mechaniek/pocketprinter-revA-samenstelling.step", "06_3D_PARTS/complete_assembly.step")
    print(os.path.getsize("alles-in-een/pocketprinter-revA-PCBWay.zip") // 1024, "kB")
