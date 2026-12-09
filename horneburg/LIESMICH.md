
## Standesamt Waltrop (Landesarchiv NRW, P 9/13, Zweitschriften, Lizenz CC BY-SA 4.0)

| Datei | Inhalt |
|---|---|
| standesamt_heiraten.csv | 70 Heiraten 1874–1899 mit Horneburg-Bezug (Bände 2089–2114), Eltern, Zeugen, Randvermerke, DFG-Viewer-Link |
| standesamt_sterbefaelle.csv | 726 Sterbefälle 1874–1938 mit Horneburg-Bezug (Bände 2153–2217), Alter, Geburtsort, Eltern, Ehepartner, Anzeigender, Link |
| agenten/STA_H_*_andere.txt, STA_S_*_andere.txt | Kurzzeilen aller übrigen Einträge des Amts Waltrop (Nr, Bild, Datum, Name, Wohnort) |

Neu erzeugen: `python3 sta2csv.py`, `python3 sta_tod2csv.py`. Download weiterer Bände: `python3 lav_dl.py <DFG-Viewer- oder METS-URL>`.
Verknüpfung in `ofb_link.py` (Modul `sta.py`):
- **STA-Heirat=Heirat**: standesamtliche und kirchliche Trauung desselben Paares (Kirche −40…+120 Tage) → eine Familie, zwei MARR-Ereignisse (TYPE Standesamt / Kirche)
- **STA-Tod=Tod**: Standesamts- und Kirchenbuch-Sterbefall derselben Person (Tod ±3 Tage bzw. Begräbnis 0–8 Tage später, Name inkl. Geburtsname); Fälle mit abweichender Schreibweise (Beste/Bette, Inkmann/Jackmann: Vorname ähnlich oder Familienname zu ≥ 60 % gleich) nur als Vorschlag
- danach normale Schritte Tod→Person / Heirat→Taufe, jetzt mit Geburtsdatum, Alter und Eltern aus dem Standesamt
Entscheidungen wie bisher in verknuepfungen_auto.csv (N) bzw. verknuepfung_vorschlaege.csv (J).

## Begründungen für WikiTree / Nachprüfbarkeit

| Datei | Inhalt |
|---|---|
| verknuepfungen_manuell.csv | feste Entscheidungen (J = verknüpfen, N mit Ziel `*` = keiner der Kandidaten) mit Spalten Person und **Begruendung**; `[[ID]]` = Quellenverweis |
| wikitree_begruendungen.txt | daraus erzeugte Abschnitte „=== Identifizierung ===“ mit `<ref>`-Quellen (Matricula/DFG-Viewer-Links) zum Einfügen in WikiTree-Biografien |
| entscheidungen_2026-11.py | Erfassung der im Chat besprochenen Entscheidungen samt Begründung |

`python3 begruendung.py` erzeugt die Texte neu. Die Begründungen stehen außerdem als NOTE „Identifizierung“ im GEDCOM.
