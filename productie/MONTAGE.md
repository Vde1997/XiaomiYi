# Montage pocketprinter rev A

Nummers verwijzen naar de bestanden in `mechaniek/stl`. Assen: neus = kant met de gele kap, invoerzijde = kant waar het label erin gaat.

## A. Eerst testen op tafel

1. Zet via USB-C firmware op de hoofdprint. **Er is nog geen firmware;** `firmware/pinnen.h` bevat de aansluitingen.
2. Meet zonder kop: 3,3 V op TP4, en 4,2 tot 7,9 V op TP3 met de kopspanning ingeschakeld.
3. Zoek de aansluitingen van de donorkop uit en verbind ze op de kopadapter met draadbruggen tussen J3 en J4. Sluit de kop pas aan als VH, massa en de strobe-lijnen zeker zijn. Een strobe die blijft hangen, brandt de kop in seconden door.
4. Druk een testlabel met de kop met de hand aangedrukt.

## B. Aandrijfmodule

Ruim de asgaten na met een boor van 2,0 en 3,0 mm. Geprint nylon valt vaak 0,1 tot 0,2 mm krap uit.

1. Pers de draaipen (3 × 20,8 mm) van voren in tussenschot **04**, tot 0,1 mm onder de achterkant.
2. Lijm de siliconenslang op de rolas, 12 mm vanaf 1,5 mm van het voorste uiteinde. Steek de as door juk **06**.
3. Schuif het juk op de draaipen; de rolas gaat door de sleuf in **04**. Pers aan de achterkant tandwiel **21** op de as.
4. Steek opwikkelas **08** van achteren door **04**. Leg er een viltring, tandwiel **24** en de golfveerring op. Dit is de slipkoppeling.
5. Pers de twee assen van 2 mm in **04** en zet **22** en **23** erop.
6. Schroef de motor met 2× M1,6 op motorplaat **05** en druk rondsel **20** op de motoras.
7. Zet **05** met 3× M2 × 10 tegen **04**. Draai het rolwiel met de hand: alles moet soepel meelopen.
8. Lijm de printkop met warmtegeleidende lijm op de kop-arm, printlijn precies boven het hart van de drukrol. Vouw de flexkabel omhoog en voer hem door de uitsparing bovenin **04** en **05**.

## C. Onderschaal

1. Leg klemknop **07** van binnenuit in onderschaal **01** en zet de twee veren in hun kommen.
2. Soldeer draden aan de accucontacten, schuif ze in de sleuven en leid de draden naar voren. Plus en min duidelijk merken.
3. Laat de aandrijfmodule van boven zakken. Zet hem vast met 2× M2 × 6 van onderen.
4. Schroef de sensorprint onder de uitvoerrichel van labelgoot **16** en soldeer de 5 draden.
5. Schuif **16** van voren naar binnen, ruim 1 mm opgetild, en laat hem dan zakken. Zet vast met 1× M2 × 5 van onderen.
6. Druk op de klemknop: de rol moet zakken en vanzelf terugveren. Schuif een label door de sleuf.

## D. Print en bovenschaal

1. Soldeer het display op J6, met de glaskant ongeveer 9 mm boven de print.
2. Soldeer de accudraden op J2. **Let op plus en min: er zit geen beveiliging tegen omdraaien op de print.**
3. Sluit motor, sensorprint en printkop aan en leg de print op de randen van **01**.
4. Leg knopkap **15** in bovenschaal **02**, controleer of het display achter het venster zit, sluit de schaal en zet vast: 2× M2 × 6 boven, 1× M2 × 20 achterin van onderen.
5. Lijm 3 magneten in **16** en 3 in neuskap **03**. Controleer eerst de polariteit.

## E. Lintcassette

1. Wikkel circa 8 m lint op spoel **09**, inktkant naar het label toe.
2. Leg **09** en de lege spoel **10** in cassette **11**. Voer het lint van **09** onder beide geleidepennen door naar **10** en plak het vast.
3. Plak een viltring op de binnenkant van deksel **12** als rem. Schroef **12** en **13** vast met 4× M1,6.
4. Neuskap eraf, klemknop ingedrukt houden, cassette erin schuiven, neuskap erop.

## Gebruik

Klemknop indrukken, label insteken tot het lampje brandt, loslaten. De printer drukt 38 mm tekst tussen de sleuven. Klemknop indrukken en het label eruit nemen.
