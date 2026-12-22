# Pocketprinter rev A

- `pocketprinter-revA.zip`: alles om te bestellen, in één bestand
- `alles-in-een/`: compleet pakket voor PCBWay (box build), met onderdelenlijst, offertetekst en montagehandleiding
- `afbeeldingen/`: beelden van de hoofdprint
- `BESTELLEN.md`: prijs, volgorde en instellingen per leverancier
- `MONTAGE.md`: in elkaar zetten en testen
- `mechaniek/`: parametrisch CAD-model (CadQuery); maten in `params.py`, controle met `check.py`
- `elektronica/`: `ontwerp.py` is de bron; KiCad-bestanden in `uit/`, productiebestanden in `productie/`
- `firmware/pinnen.h`: aansluitlijst van de ESP32-S3
- `maak_pakket.sh`: bouwt het pakket opnieuw na een wijziging
