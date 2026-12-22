# Bestelgids pocketprinter rev A

**Zo min mogelijk zelf doen?** Gebruik `alles-in-een/`: één zip voor PCBWay (printplaten, onderdelen, 3D-delen en montage in één offerte). De rest van dit bestand is voor wie de onderdelen zelf los bestelt.

Rev A is een eerste productiemodel: maakbaar en digitaal gecontroleerd, maar nog nooit gebouwd. Alle prijzen zijn ramingen (december 2026, inclusief btw waar vermeld), geen offertes.

## Wat kost het eerste prototype

| Post | Laag | Verwacht | Hoog |
|---|---|---|---|
| Hoofdprint, 5 stuks, waarvan 2 met onderdelen gemonteerd | € 65 | € 80 | € 130 |
| Sensorprint en testadapter, elk 5 stuks, plus losse onderdelen | € 10 | € 13 | € 23 |
| 13 kunststof delen, MJF-nylon (37,5 cm³) | € 25 | € 35 | € 60 |
| 8 kleine delen en tandwielen, taaie SLA-hars (2,1 cm³) | € 8 | € 12 | € 25 |
| Verzending uit China | € 15 | € 25 | € 45 |
| Invoer-btw 21 % over bovenstaande | € 25 | € 32 | € 55 |
| Donorprinter voor printkop en lint | € 60 | € 70 | € 80 |
| Motor, display, twee accucellen | € 20 | € 27 | € 40 |
| Assen, slang, veren, magneten, schroeven, contacten, kabels | € 18 | € 25 | € 40 |
| Verzending Nederlandse webwinkels | € 8 | € 15 | € 25 |
| **Totaal eerste prototype** | **€ 254** | **€ 334** | **€ 523** |

Een tweede exemplaar kost daarna ongeveer € 155, omdat de tweede hoofdprint al gemonteerd is. Reken voor een verbeterde rev B (nieuwe print en een deel van de behuizing) op nog eens € 150 tot € 220.

## Volgorde

Bestel niet alles tegelijk. Drie maten zijn nog onbekend en bepalen deel 04 (tussenschot met kop-arm) en connector J3 op de hoofdprint.

1. **Nu:** donorprinter bestellen. Label opmeten: lengte, hoogte, dikte, sleuven.
2. **Zodra de donor er is:** een Altec-label bedrukken en de hechting testen (zie `ontwerp/bouwplan.md`, fase 1). Hecht geen enkel lint, stop dan hier.
3. **Kop opmeten:** lengte, breedte (maximaal 8 mm), dikte, afstand van de printlijn tot het midden, aantal aders en steek van de flexkabel. Vul dit in in `mechaniek/params.py` bij de regels met `METEN`.
4. **Printplaten bestellen.** De testadapter past op een flexkabel met 24 aders en 0,5 mm steek. Heeft de donorkop een andere kabel, geef dat dan door, dan pas ik de adapter aan.
5. **3D-delen bestellen** nadat de maten zijn ingevuld en `check.py` nul botsingen meldt.

## 1. Printplaten (bijvoorbeeld JLCPCB)

| | Hoofdprint | Sensorprint | Kopadapter |
|---|---|---|---|
| Bestand | `hoofdprint-gerbers.zip` | `sensorprint-gerbers.zip` | `kopadapter-gerbers.zip` |
| Maat | 59,5 × 33,2 mm | 12 × 7,4 mm | 65 × 31 mm |
| Lagen | 4 | 2 | 2 |
| Dikte | 1,6 mm | **1,0 mm** | 1,6 mm |
| Afwerking | ENIG | HASL loodvrij | HASL loodvrij |
| Kleinste spoor / afstand | 0,2 / 0,15 mm | 0,2 / 0,15 mm | 0,2 / 0,15 mm |
| Kleinste via | 0,5 / 0,3 mm | 0,5 / 0,3 mm | 0,5 / 0,3 mm |
| Montage | bovenkant, 2 stuks | zelf solderen | zelf solderen |

Lagenvolgorde hoofdprint: F.Cu (`.gtl`), In1.Cu massa (`.g2`), In2.Cu 3,3 V en signalen (`.g3`), B.Cu (`.gbl`).

Voor de montage: upload `hoofdprint-BOM-jlcpcb.csv` en `hoofdprint-CPL-jlcpcb.csv`.

- **Onderdeelnummers:** alle LCSC-nummers zijn ingevuld en nagezocht in openbare catalogi en projecten. Voorraad en prijs kon ik niet live bekijken; AP2112K-3.3 (C51118) stond ergens op 0. Alternatief voor C14/C15 is C275499.
- **Controleer U5** (C14212, accubeveiliging): pin 1 en 8 = drain, 2 en 3 = source 1, 4 = gate 1, 5 = gate 2, 6 en 7 = source 2.
- **Controleer de draaiing** van U1 tot en met U8, Q1 tot en met Q3, D3, C14, C15 en J1 in het voorbeeld van de fabrikant. Pin 1 moet bij de stip op de print liggen.
- Zelf solderen: J2 (accudraden) en J6 (display), plus de hele sensorprint. U2 van de sensorprint zit op de onderkant.

## 2. 3D-delen (bijvoorbeeld JLC3DP, Materialise of een lokale printservice)

- `3d-delen-MJF-PA12.zip`: 13 delen, MJF of SLS, PA12, zwart of grijs, geen nabewerking.
- `3d-delen-SLA-hars.zip`: 8 delen, taaie (ABS-achtige) hars, 0,05 mm laaghoogte. De tandwielen hebben module 0,6; op een gewone filamentprinter worden die te grof.
- Van elk deel één stuk. Neem van de tandwielen twee sets, die zijn klein en goedkoop.
- Dunste wanden zijn 0,8 tot 1,0 mm. Krijg je een waarschuwing over dunne wanden, accepteer die dan; het gaat om plaatselijke plekken.

## 3. Losse onderdelen

| Aantal | Wat | Maat of type |
|---|---|---|
| 1 | Motor N20 met vertraging en encoder | 6 V, circa 100 tpm, as 3 mm D-vorm, 10 mm lang, 6 draden |
| 1 | Display OLED 0,91 inch, I2C, SSD1306 | print 38 × 12 mm, pinvolgorde GND-VCC-SCL-SDA |
| 2 | Li-ion cel 14500, **onbeschermd** | maximaal 14,3 × 50,5 mm, minimaal 3 A continu, van een bekend merk |
| 1 | Zilverstaal 3 mm | 1× 20,8 mm (draaipen), 1× 23,6 mm (rolas) |
| 1 | Zilverstaal 2 mm | 2× 9,8 mm (tussenwielen) |
| 1 | Siliconenslang 3 × 8 mm | 12 mm lang, circa 60 shore A |
| 2 | Drukveer | buiten 3,0 mm, draad 0,3 mm, lengte 10 mm |
| 6 | Magneet | Ø 4 × 1 mm, N52 |
| 4 | Zelftappende schroef M2 × 6 | tussenschot |
| 2 | Zelftappende schroef M2 × 5 | labelgoot, accudeurtje |
| 3 | Zelftappende schroef M2 × 10 | motorplaat |
| 1 | Schroef M2 × 20 zelftappend | achterin, onderschaal naar bovenschaal |
| 2 | Schroef M1,6 × 4 | motor |
| 4 | Zelftappende schroef M1,6 × 5 | cassettedeksels |
| 2 | Zelftappende schroef M1,6 × 3 | sensorprint; niet langer, anders komt hij door de goot |
| 1 set | Accucontact AA | plaatje circa 9 × 10 mm, één met veer |
| 1 | FFC-kabel 16-aderig, 0,5 mm steek | 60 mm, voor de testopstelling |
| 1 elk | JST-SH kabeltje, 5- en 6-polig | 100 mm, één zijde stekker |
| 1 | Zelfklevend vilt, 0,5 mm | slipkoppeling en spoelrem |
| 1 | Golfveerring M3 | slipkoppeling opwikkelas |
| 1 | Lint 12 mm | uit de donorcassette, of Altec AR-01 op maat gesneden; circa 8 m per spoel |
