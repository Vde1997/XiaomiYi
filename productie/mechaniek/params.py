"""Alle maten van de pocketprinter rev A (mm).

Assen: x = lengte (0 = neus), y = breedte (0 = invoerzijde), z = hoogte (0 = onderkant).
Het label gaat plat door de neus, van y=0 naar y=38.
Regels met  # METEN  hangen af van de donorprinter of van het echte label.
"""
# buitenmaten
L, W, T = 98.0, 38.0, 30.0
WALL = 2.0
R_OUT = 4.0              # afronding van de lengteribben
SPLIT = 18.4             # deelvlak onderschaal / bovenschaal
CLR = 0.2                # algemene speling

# label
LABEL_LEN = 60.0         # METEN
LABEL_H = 10.0           # METEN  hoogte van het label (langs x in het apparaat)
LABEL_T = 0.6            # METEN  dikte
LABEL_CLR = 0.2

# printkop uit de donor
HEAD_X = 13.0            # METEN  lengte van de kop langs x
HEAD_Y = 7.0             # METEN  breedte van de kop (max. 8)
HEAD_T = 1.8             # METEN  dikte van de kop inclusief koelplaatje
HEAD_LINE = 0.0          # METEN  afstand printlijn tot het hart van de kop

# lint en spoelen
RIB_W = 12.0
XC = 11.4                # hart van lint en label langs x
SPOOL_OD = 12.6
WOUND_OD = 12.0
CORE_SUPPLY, CORE_TAKEUP = 5.0, 7.0
SUP = (9.9, 21.4)        # (y, z)
TAK = (28.1, 21.4)

# drukrol
NIP_Y = 19.0
Z_HEAD = 13.1            # vlak van de printlijn
PLATEN_R = 4.0
SHAFT_D = 3.0
Z_PLATEN = Z_HEAD - LABEL_T - PLATEN_R
PIVOT = (10.0, Z_PLATEN)
OPEN_DROP = 1.3          # hoeveel de rol zakt bij een ingedrukte klemknop
Z_FLOOR = 11.4           # bodem van het labelkanaal

# lengte-indeling
X_FRONT = (2.0, 3.6)     # voorplaat onder het labelkanaal
X_ARM_F = (3.9, 5.1)
X_ARM_R = (17.7, 19.2)
X_BULK = (20.0, 23.0)
X_GEAR = (23.5, 27.5)
X_MPL = (28.0, 33.0)

# tandwielen
MOD = 0.6
N_PINION, N_PLATEN, N_A, N_B, N_TAK = 14, 16, 16, 15, 12
BACKLASH = 0.08

# motor N20 met encoder
MOTOR_GB = (9.0, 12.0, 10.0)   # tandwielkast l, b (y), h (z)
MOTOR_CAN = 15.0
MOTOR_ENC = 9.0                # METEN bij levering

# accu 14500
CELL_D, CELL_L = 14.3, 50.5     # onbeschermde cel; de beveiliging zit op de print
CELL_YZ = (27.7, 9.6)
CELL_X0 = 39.2

# printplaat
PCB_X = (36.0, 95.5)
PCB_Y = (2.4, 35.6)
PCB_Z = 17.4
PCB_T = 1.6
COL = (93.4, 23.6)             # schroefkolom achterin

# bediening op de bovenkant (hartpunten x, y)
BTN = (81.0, 29.8)
OLED = (63.4, 17.5)            # hart van het 38 x 12 mm module
LED = (75.2, 29.5)
USB_X = 61.0                   # USB-C aan de uitvoerzijde (y = W)
