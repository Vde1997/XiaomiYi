"""Elektrisch ontwerp van de pocketprinter rev A. Bron voor schema, print, stuklijst en firmware-pinlijst.

Onderdeel: (ref, waarde, footprint, lcsc, {pin: (naam, net)}, plaatsing)
Plaatsing in kastmaten (x, y, hoek); hoek None = automatisch dicht bij (x, y).
"""
R06, C06, C08 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric"
SOT23, SOT235, SOT236 = ("Package_TO_SOT_SMD:SOT-23" + s for s in ("", "-5", "-6"))
LEDF = "LED_SMD:LED_0603_1608Metric"
TP = "TestPoint:TestPoint_Pad_D1.5mm"
RV = {"47": "", "100": "C22775", "150": "C22808", "1k": "C21190", "2k4": "C22940", "4k7": "C23162", "5k1": "C23186", "5k6": "C23189", "9k1": "C23260", "10k": "C25804", "82k": "C23254", "100k": "C25803", "150k": "C22807"}
CV = {"100n": (C06, "C14663", "16V X7R"), "10n": (C06, "C57112", "50V X7R"), "1u": (C06, "C15849", "25V X5R"), "2u2": (C06, "C23630", "16V X5R"), "10u": (C08, "C15850", "25V X5R"), "22u": (C08, "C45783", "25V X5R")}


def R(ref, v, a, b, x, y):
    return (ref, v, R06, RV[v], {"1": ("1", a), "2": ("2", b)}, (x, y, None))


def C(ref, v, a, b, x, y):
    f, l, _ = CV[v]
    return (ref, v, f, l, {"1": ("1", a), "2": ("2", b)}, (x, y, None))


def pins(txt):
    d = {}
    for part in txt.split():
        n, name, net = part.split(":")
        d[n] = (name, None if net == "-" else net)
    return d


ESP = pins("""1:GND:GND 2:3V3:3V3 3:EN:EN 4:IO4:VBAT_SNS 5:IO5:HEAD_TH 6:IO6:LABEL_SNS 7:IO7:NIP_SNS 8:IO15:VBUS_SNS 9:IO16:VH_ON
 10:IO17:PWR_EN 11:IO18:VH_TRIM 12:IO8:BTN 13:IO19:USB_DM 14:IO20:USB_DP 15:IO3:SENS_LED 16:IO46:- 17:IO9:M_CLK 18:IO10:M_DI 19:IO11:M_LAT
 20:IO12:M_STB1 21:IO13:M_STB2 22:IO14:M_STB3 23:IO21:ENC_A 24:IO47:ENC_B 25:IO48:LED 26:IO45:- 27:IO0:BOOT 28:IO35:SDA 29:IO36:SCL
 30:IO37:MOT_IN1 31:IO38:MOT_IN2 32:IO39:AUX 33:IO40:- 34:IO41:- 35:IO42:- 36:RXD0:- 37:TXD0:- 38:IO2:- 39:IO1:- 40:GND:GND 41:GND:GND""")
USB = {**{p: ("GND", "GND") for p in ("A1", "A12", "B1", "B12")}, **{p: ("VBUS", "VBUS") for p in ("A4", "A9", "B4", "B9")},
       "A5": ("CC1", "CC1"), "B5": ("CC2", "CC2"), "A6": ("D+", "USB_DP"), "B6": ("D+", "USB_DP"), "A7": ("D-", "USB_DM"), "B7": ("D-", "USB_DM"),
       "A8": ("SBU1", None), "B8": ("SBU2", None), "S1": ("SHIELD", "GND")}
FFC = pins("""1:VH:VH 2:VH:VH 3:VH:VH 4:VH:VH 5:VDD:3V3 6:CLK:H_CLK 7:DI:H_DI 8:LAT:H_LAT 9:STB1:H_STB1 10:STB2:H_STB2 11:STB3:H_STB3 12:TH:HEAD_TH
 13:GND:GND 14:GND:GND 15:GND:GND 16:GND:GND MP:MP:GND""")

HOOFD = [
    # --- besturing
    ("U1", "ESP32-S3-WROOM-1-N8", "RF_Module:ESP32-S3-WROOM-1", "C2913198", ESP, (82.75, 12.4, -90)),
    R("R1", "10k", "3V3", "EN", 72, 24), C("C1", "1u", "EN", "GND", 70, 24), C("C2", "10u", "3V3", "GND", 68, 18.6), C("C3", "100n", "3V3", "GND", 68, 17),
    ("SW1", "TS-1187A", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", "C318884", pins("1:1:BTN 2:2:GND"), (81.0, 29.8, 0)),
    R("R2", "10k", "3V3", "BTN", 85, 26), C("C4", "100n", "BTN", "GND", 85, 28),
    ("D1", "LED groen", LEDF, "C72043", pins("1:K:GND 2:A:LED_A"), (75.2, 29.5, 0)), R("R3", "1k", "LED", "LED_A", 76, 27),
    # --- usb en laden
    ("J1", "TYPE-C-31-M-12", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "C165948", USB, (61.0, 32.3, 180)),
    R("R4", "5k1", "CC1", "GND", 62, 26), R("R5", "5k1", "CC2", "GND", 58, 26),
    ("U2", "USBLC6-2SC6", SOT236, "C7519", pins("1:IO1:USB_DP 2:GND:GND 3:IO2:USB_DM 4:IO2:USB_DM 5:VBUS:VBUS 6:IO1:USB_DP"), (69.4, 25.4, 0)),
    ("U3", "TP4056", "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias", "C16581",
     pins("1:TEMP:CHG_TEMP 2:PROG:CHG_PROG 3:GND:GND 4:VCC:VBUS 5:BAT:VBAT 6:STDBY:- 7:CHRG:CHG_LED 8:CE:VBUS 9:EP:GND"), (70.3, 31.2, 90)),
    R("R6", "2k4", "CHG_PROG", "GND", 75, 32), R("R7", "5k6", "VBUS", "CHG_TEMP", 75, 33.5), R("R8", "150k", "CHG_TEMP", "GND", 77, 33.5),
    ("TH1", "NTC 10k B3380", R06, "C13564", pins("1:1:CHG_TEMP 2:2:GND"), (79, 34, None)),
    C("C5", "10u", "VBUS", "GND", 75, 26.5), C("C6", "10u", "VBAT", "GND", 73, 26),
    ("D2", "LED rood", LEDF, "C2286", pins("1:K:CHG_LED 2:A:CHG_A"), (76.5, 26, None)), R("R9", "1k", "VBUS", "CHG_A", 78, 25),
    R("R10", "100k", "VBUS", "VBUS_SNS", 76, 25), R("R11", "100k", "VBUS_SNS", "GND", 77, 24),
    # --- accu en beveiliging
    ("J2", "accudraden", "Connector_Wire:SolderWire-0.25sqmm_1x02_P4.2mm_D0.65mm_OD1.7mm", "", pins("1:BAT+:VBAT 2:BAT-:CELL_N"), (49.4, 33.6, 180)),
    ("U4", "DW01A", SOT236, "C351410", pins("1:OD:GATE_D 2:CS:PROT_CS 3:OC:GATE_C 4:TD:- 5:VCC:PROT_V 6:GND:CELL_N"), (45.9, 28.6, 90)),
    ("U5", "FS8205A", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm", "C14212", pins("1:D:FET_D 2:S1:CELL_N 3:S1:CELL_N 4:G1:GATE_D 5:G2:GATE_C 6:S2:GND 7:S2:GND 8:D:FET_D"), (49.7, 27.75, 90)),
    R("R12", "100", "VBAT", "PROT_V", 42, 34), C("C7", "100n", "PROT_V", "CELL_N", 43.5, 33.6), R("R13", "1k", "PROT_CS", "GND", 43.5, 26.6),
    R("R14", "100k", "VBAT", "VBAT_SNS", 78, 25), R("R15", "100k", "VBAT_SNS", "GND", 79, 24), C("C8", "100n", "VBAT_SNS", "GND", 80, 24),
    # --- 3,3 V
    ("U6", "AP2112K-3.3", SOT235, "C51118", pins("1:VIN:VBAT 2:GND:GND 3:EN:VBAT 4:NC:- 5:VOUT:3V3"), (66.6, 21.9, 0)),
    C("C9", "1u", "VBAT", "GND", 63.4, 22), C("C10", "10u", "3V3", "GND", 62, 20),
    # --- kopspanning: step-up, buffer, schakelaar
    ("U7", "MT3608", SOT236, "C84817", pins("1:SW:SW 2:GND:GND 3:FB:VH_FB 4:EN:PWR_EN 5:IN:VBAT 6:NC:-"), (55.9, 15.3, 0)),
    ("L1", "10uH 3A", "Inductor_SMD:L_Changjiang_FNR5040S", "C167967", pins("1:1:VBAT 2:2:SW"), (50.95, 15.3, 0)),
    ("D3", "SS34", "Diode_SMD:D_SMA", "C8678", pins("1:K:VH_RAW 2:A:SW"), (61.6, 14.2, 180)),
    C("C11", "22u", "VBAT", "GND", 57, 17.8), C("C12", "22u", "VH_RAW", "GND", 67, 13),
    R("R16", "100k", "VH_RAW", "VH_FB", 60, 16.5), R("R17", "9k1", "VH_FB", "GND", 60, 18), R("R18", "82k", "VH_FB", "TRIM_F", 63, 17), R("R19", "10k", "TRIM_F", "VH_TRIM", 65.5, 17), C("C13", "100n", "TRIM_F", "GND", 65.5, 18.5),
    R("R20", "100k", "PWR_EN", "GND", 56, 18.5),
    ("C14", "220u 10V", "Capacitor_SMD:CP_Elec_6.3x5.4", "C970694", pins("1:+:VH_RAW 2:-:GND"), (65.4, 7.55, 90)),
    ("C15", "220u 10V", "Capacitor_SMD:CP_Elec_6.3x5.4", "C970694", pins("1:+:VH_RAW 2:-:GND"), (58.2, 7.55, 90)),
    ("Q1", "AO3401A", SOT23, "C15127", pins("1:G:VH_G 2:S:VH_RAW 3:D:VH"), (50.4, 5.0, 180)),
    ("Q2", "2N7002", SOT23, "C8545", pins("1:G:VH_ON 2:S:GND 3:D:VH_G"), (50.4, 9.4, 0)),
    R("R21", "100k", "VH_RAW", "VH_G", 48, 3.6), R("R22", "100k", "VH_ON", "GND", 44.4, 11), C("C16", "100n", "VH", "GND", 44, 13.4),
    # --- printkop
    ("J3", "FFC 16p 0,5 mm", "Connector_FFC-FPC:Hirose_FH12-16S-0.5SH_1x16-1MP_P0.50mm_Horizontal", "C596731", FFC, (40.6, 19.4, -90)),
    *[R(f"R{23 + i}", "100", a, b, 49.6 + 3 * (i // 3), 17.8) for i, (a, b) in enumerate((("M_CLK", "H_CLK"), ("M_DI", "H_DI"), ("M_LAT", "H_LAT"), ("M_STB1", "H_STB1"), ("M_STB2", "H_STB2"), ("M_STB3", "H_STB3")))],
    R("R29", "10k", "AUX", "HEAD_TH", 85, 24), C("C17", "100n", "HEAD_TH", "GND", 85, 26), C("C18", "100n", "3V3", "GND", 45, 14.6),
    # --- motor
    ("U8", "DRV8833PWPR", "Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm_ThermalVias", "C50506",
     pins("1:~{SLEEP}:PWR_EN 2:AOUT1:MOT_A 3:AISEN:GND 4:AOUT2:MOT_B 5:BOUT2:MOT_B 6:BISEN:GND 7:BOUT1:MOT_A 8:~{FAULT}:- 9:BIN1:MOT_IN1 10:BIN2:MOT_IN2 11:VCP:MOT_VCP 12:VM:VBAT 13:GND:GND 14:VINT:MOT_VI 15:AIN2:MOT_IN2 16:AIN1:MOT_IN1 17:GND:GND"), (52.0, 20.95, 0)),
    C("C19", "10u", "VBAT", "GND", 57.8, 21.5), C("C20", "10n", "MOT_VCP", "VBAT", 57.8, 19.5), C("C21", "2u2", "MOT_VI", "GND", 57.4, 23.6),
    ("J4", "motor + encoder", "Connector_JST:JST_SH_BM06B-SRSS-TB_1x06-1MP_P1.00mm_Vertical", "C160392", pins("1:M1:MOT_A 2:VCC:AUX 3:A:ENC_A 4:B:ENC_B 5:GND:GND 6:M2:MOT_B MP:MP:GND"), (38.6, 7.45, -90)),
    R("R30", "10k", "AUX", "ENC_A", 43, 8), R("R31", "10k", "AUX", "ENC_B", 43, 10),
    # --- sensorprint
    ("J5", "sensorprint", "Connector_JST:JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical", "C160391", pins("1:3V3:3V3 2:LED-:SENS_K 3:LABEL:LABEL_SNS 4:KLEM:NIP_SNS 5:GND:GND MP:MP:GND"), (38.6, 30.95, -90)),
    ("Q3", "2N7002", SOT23, "C8545", pins("1:G:SENS_LED 2:S:GND 3:D:SENS_K"), (68, 21, None)), R("R32", "100k", "SENS_LED", "GND", 73, 24),
    # --- display
    ("J6", "OLED 0,91 inch I2C", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", "", pins("1:GND:GND 2:VCC:3V3 3:SCL:SCL 4:SDA:SDA"), (46.0, 21.3, 0)),
    R("R33", "4k7", "3V3", "SDA", 53, 31), R("R34", "4k7", "3V3", "SCL", 53, 29),
    # --- meetpunten
    *[(f"TP{i + 1}", n, TP, "", {"1": ("1", n)}, (52.0 + 4 * i, 9.0, "B0")) for i, n in enumerate(("BOOT", "EN", "VH", "3V3", "GND"))],
]

SENSOR = [
    ("U1", "QRE1113GR", "OptoDevice:OnSemi_CASE100CY", "C232862", pins("1:A:LA1 2:K:SENS_K 3:C:LABEL_SNS 4:E:GND"), (11.4, 30.2, 90)),
    ("U2", "QRE1113GR", "OptoDevice:OnSemi_CASE100CY", "C232862", pins("1:A:LA2 2:K:SENS_K 3:C:NIP_SNS 4:E:GND"), (11.4, 30.2, "B90")),
    ("R1", "150", R06, "C22808", pins("1:1:3V3 2:2:LA1"), (9.93, 32.75, 0)), ("R2", "150", R06, "C22808", pins("1:1:3V3 2:2:LA2"), (9.93, 34.25, 0)),
    ("R3", "10k", R06, "C25804", pins("1:1:3V3 2:2:LABEL_SNS"), (12.92, 32.75, 180)), ("R4", "10k", R06, "C25804", pins("1:1:3V3 2:2:NIP_SNS"), (12.92, 34.25, 180)),
    *[(f"P{i + 1}", n, "TestPoint:TestPoint_THTPad_D1.0mm_Drill0.5mm", "", {"1": ("1", n)}, (6.6 if i < 3 else 16.2, 29.1 + 1.6 * (i % 3), 0)) for i, n in enumerate(("3V3", "SENS_K", "LABEL_SNS", "NIP_SNS", "GND"))],
]

DON = 24
ADAPTER = [
    ("J1", "FFC 16p naar hoofdprint", "Connector_FFC-FPC:Hirose_FH12-16S-0.5SH_1x16-1MP_P0.50mm_Horizontal", "C596731", {**{p: (n, None if n == "MP" else f"{n}" if n not in ("VH", "GND") else n) for p, (n, _) in FFC.items()}, "MP": ("MP", "GND")}, (14.5, 6.2, 180)),
    ("J2", "FFC 24p 0,5 mm (donorkop)", "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal", "C202112", {**{str(i): (str(i), f"K{i}") for i in range(1, DON + 1)}, "MP": ("MP", None)}, (44.0, 6.2, 180)),
    ("J3", "signalen", "Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical", "", {str(i + 1): (n, n) for i, n in enumerate(("VH", "VDD", "CLK", "DI", "LAT", "STB1", "STB2", "STB3", "TH", "GND"))}, (20.0, 20.0, 90)),
    ("J4", "kopaansluitingen", "Connector_PinHeader_2.54mm:PinHeader_1x24_P2.54mm_Vertical", "C160392", {str(i): (str(i), f"K{i}") for i in range(1, DON + 1)}, (2.9, 27.0, 90)),
]
