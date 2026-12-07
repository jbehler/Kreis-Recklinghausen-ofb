# Vergleich ChatGPT / Claude: Waltrop KB022_1 Bilder 6–10 (7.12.2026)

Beide Modelle haben dieselben Bilder unabhängig gelesen:
- ChatGPT nach `AUFTRAG_CHATGPT.md`, Ergebnis `KB022_1_006-010.txt`;
- Claude blind in einer eigenen Session, Ergebnis `zweitlesung_claude/`.

Gleich gelesene Felder gelten als gut abgesichert. Abweichungen entscheidet Jörg am Original. Die Spalte
„Jörg“ ist für seine Lesung gedacht; nach der Entscheidung wird `KB022_1_006-010.txt` korrigiert und
`RUECKMELDUNGEN.md` ergänzt.

Matricula: Bild 6 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=6, Bild 7 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=7, Bild 9 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=9, Bild 10 https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=10

## Aufwand

| | ChatGPT | Claude |
|---|---|---|
| Zeit bis zum Push | 9:04 Min. (7:37 bis zur Prüfung) | ca. 7:20 Min. (einschließlich Containerstart) |
| Tokens gesamt | 12.176.444 | 7.723.346 |
| Eingabe aus dem Cache | 11.717.504 | 7.429.274 |
| neue Eingabe | 443.817 (ohne Cache) | 242.552 (Cache-Schreiben) + 78 |
| Ausgabe | 15.123 (davon 2.461 Reasoning) | 51.442 (Denken eingerechnet) |
| Kosten | nicht angegeben | 4,46 $ (API-Listenpreis laut Session) |

Quellen:
- ChatGPT: Feld `turn_token_usage` des Sitzungsprotokolls, Angabe von ChatGPT. Commit und Push sind nicht mitgezählt.
- Claude: Nutzungsangabe der Session, einschließlich Commit und Push.

Die Tokenzählung der beiden Anbieter ist nicht gleich, vor allem bei Bildern. Vergleichbar sind nur die Größenordnung und
die Zeit.

## Ergebnis
- 55 Taufen und 6 sonstige Einträge, bei beiden mit denselben IDs. Letzte Nummer 1855 ist bei beiden Nr. 89.
- Geprüft wurden 550 Namens- und Datumsfelder (10 je Eintrag). Davon sind 71 verschieden gelesen, bei 28 weiteren
  hat nur einer ein `?` gesetzt.
- Sonstiges: Geschlecht der Totgeburten Nr. 62, 63, 66/1855 verschieden (ChatGPT „Mädchen“, Claude „Knäbchen“).
  **Jörg: Knäbchen (Claude richtig).** Außerdem Schichtling?/Schültking? und Oberlack?/Oberhack bei Nr. 66 sowie Ripkens?/Ripphaus? bei Nr. 18/1856.
- Querverweise: Dieselben drei Verweise bei beiden. ChatGPT hat zusätzlich die Gegenrichtung STA_H_1882-022
  (Trauzeuge Franz Dirks) eingetragen.

## Verschieden gelesen

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-006-01 | Nr. 61/1855 | Vater_NN | Boelhaave? | Boelhauve zugenannt Gärdener | |
| WAL_KB022_1-006-01 | Nr. 61/1855 | Pate1 | Alexander Wilhorst? | Alexander Wellhorst? | |
| WAL_KB022_1-006-09 | Nr. 69/1855 | Mutter_NN | Linemann | Lunemann | |
| WAL_KB022_1-006-10 | Nr. 70/1855 | Vater_NN | Kößler? | Köster || **Köster** (Claude) |
| WAL_KB022_1-006-10 | Nr. 70/1855 | Mutter_NN | Iselböhmer? | Twelböhmer? | |
| WAL_KB022_1-006-10 | Nr. 70/1855 | Pate1 | Georg Kößler? | Georg Köster || **Köster** (Claude) |
| WAL_KB022_1-006-10 | Nr. 70/1855 | Pate2 | Elisabeth Wemphof? | Elisabeth Wemhof | |
| WAL_KB022_1-006-15 | Nr. 75/1855 | Vater_NN | Besselmann | Beßelmann | |
| WAL_KB022_1-006-15 | Nr. 75/1855 | Mutter_NN | Schänger? | Schänzer? | |
| WAL_KB022_1-006-15 | Nr. 75/1855 | Pate2 | Theodora Ligges | Theodora Tigges? || **Tigges** (Claude) |
| WAL_KB022_1-007-01 | Nr. 76/1855 | Mutter_NN | Vatermann? | Natermann || **Natermann** (Claude) |
| WAL_KB022_1-007-01 | Nr. 76/1855 | Pate2 | Friederica Vatermann? geb. Klöcker | Friederica Natermann geboren Klöcker || **Natermann** (Claude) |
| WAL_KB022_1-007-02 | Nr. 77/1855 | Mutter_NN | Nüshof? | Mußhof? | |
| WAL_KB022_1-007-02 | Nr. 77/1855 | Pate2 | Bernardina Nüshof? | Bernardina Mußhof? | |
| WAL_KB022_1-007-03 | Nr. 78/1855 | Vater_NN | Selleringhof? | Sellinghof | |
| WAL_KB022_1-007-03 | Nr. 78/1855 | Pate1 | Johannes Haave? gen. Melchers? | Johannes Hauve gen. Melchers | |
| WAL_KB022_1-007-03 | Nr. 78/1855 | Pate2 | Maria Francisca Selleringhof? | Maria Francisca Sellinghof | |
| WAL_KB022_1-007-04 | Nr. 79/1855 | Vater_NN | Holtz | Holz | |
| WAL_KB022_1-007-04 | Nr. 79/1855 | Mutter_NN | Goetmann? | Kratmann? | |
| WAL_KB022_1-007-04 | Nr. 79/1855 | Pate1 | Johann Henrich Holtz | Johann Henrich Holz | |
| WAL_KB022_1-007-04 | Nr. 79/1855 | Pate2 | Anna Maria Coord. | Anna Maria Coord | |
| WAL_KB022_1-007-05 | Nr. 80/1855 | Pate2 | Sibilla Dencks? | Sibilla Drucks | |
| WAL_KB022_1-007-06 | Nr. 81/1855 | Mutter_NN | Kößler? | Köster || **Köster** (Claude) |
| WAL_KB022_1-007-06 | Nr. 81/1855 | Pate2 | Elisabeth Redeck | Elisabeth Predeck? || **Predeck** (Claude) |
| WAL_KB022_1-007-11 | Nr. 86/1855 | Mutter_NN | Kraneför? | Kranefür | |
| WAL_KB022_1-007-11 | Nr. 86/1855 | Pate1 | Henrich Kraneför? | Henrich Kranefür | |
| WAL_KB022_1-007-11 | Nr. 86/1855 | Pate2 | Theresia Poßmann? nupta Suder? | Theresia Paßmann nupta Ridder | |
| WAL_KB022_1-007-12 | Nr. 87/1855 | Mutter_NN | Koye? | Roje? | |
| WAL_KB022_1-007-12 | Nr. 87/1855 | Pate2 | Gertrud Koye? | Gertrud Roje? | |
| WAL_KB022_1-007-13 | Nr. 88/1855 | Pate1 | August Heuning? | August Henning? || **Henning** (Claude) |
| WAL_KB022_1-007-14 | Nr. 89/1855 | Pate2 | Louise Lepp(el)mann? | Louise Loppelmann? | |
| WAL_KB022_1-009-01 | Nr. 1/1856 | Vater_NN | Boelhaave? | Boelhauve | |
| WAL_KB022_1-009-01 | Nr. 1/1856 | Pate1 | Henrich Ligges | Henrich Tigges || **Tigges** (Claude) |
| WAL_KB022_1-009-02 | Nr. 2/1856 | Pate1 | Ludwig Jellkamp? | Ludwig Fellkamp? | |
| WAL_KB022_1-009-02 | Nr. 2/1856 | Pate2 | Elisabeth Kößler? | Elisabeth Köster || **Köster** (Claude) |
| WAL_KB022_1-009-03 | Nr. 3/1856 | Datum | 12ten Januar | 11ten Januar | **12ten** (ChatGPT richtig) |
| WAL_KB022_1-009-03 | Nr. 3/1856 | Mutter_NN | Tenbusch? | Senbusch? | |
| WAL_KB022_1-009-03 | Nr. 3/1856 | Pate2 | Agnes Tenbusch? | Agnes Senbusch? | |
| WAL_KB022_1-009-04 | Nr. 4/1856 | Ort | Leveringh. | Leveringhausen | |
| WAL_KB022_1-009-04 | Nr. 4/1856 | Mutter_NN | Pöpping | Pepping || **Pepping** (Claude) |
| WAL_KB022_1-009-04 | Nr. 4/1856 | Pate1 | Hermann Pöpping | Hermann Pepping || **Pepping** (Claude) |
| WAL_KB022_1-009-05 | Nr. 5/1856 | Vater_NN | Klems gen. Huldermann? | Klems gen. Naldermann? | |
| WAL_KB022_1-009-05 | Nr. 5/1856 | Mutter_NN | Bleck gen. Huldermann? | Bleck gen. Naldermann? | |
| WAL_KB022_1-009-06 | Nr. 6/1856 | Vater_NN | Kütther? | Küther | |
| WAL_KB022_1-009-06 | Nr. 6/1856 | Pate1 | Joseph Haave? | Joseph Hauve | |
| WAL_KB022_1-009-08 | Nr. 8/1856 | Pate1 | Hermann Gorck? | Hermann Forck? | |
| WAL_KB022_1-009-09 | Nr. 9/1856 | Mutter_NN | Redeck | Predeck? || **Predeck** (Claude) |
| WAL_KB022_1-009-10 | Nr. 10/1856 | Pate1 | Henrich Notmann? | Henrich Kotmann | |
| WAL_KB022_1-009-11 | Nr. 11/1856 | Vater_NN | Heuning? | Henning? || **Henning** (Claude) |
| WAL_KB022_1-009-11 | Nr. 11/1856 | Pate1 | Gerwin Lechtenfeld | Goswin Lechtenfeld | |
| WAL_KB022_1-009-14 | Nr. 14/1856 | Vater_NN | Weselbaum | Wesselbaum | |
| WAL_KB022_1-009-14 | Nr. 14/1856 | Mutter_NN | Linemann | Lienemann? | |
| WAL_KB022_1-009-14 | Nr. 14/1856 | Pate1 | Joseph Weselbaum | Joseph Wesselbaum | |
| WAL_KB022_1-009-14 | Nr. 14/1856 | Pate2 | Francisca Uphaus? nupta Lovemann? | Francisca Opphaus? nupta Levemann? | |
| WAL_KB022_1-010-01 | Nr. 16/1856 | Vater_NN | Nierhof | Nierhof (zugenannt Vogelsang gestrichen) | Vogelsang (gestrichener Zusatz steht bei ChatGPT in der Bemerkung, beide richtig) |
| WAL_KB022_1-010-01 | Nr. 16/1856 | Mutter_NN | Epel? | Eppel? | |
| WAL_KB022_1-010-01 | Nr. 16/1856 | Pate2 | Elisabeth Süllmann? | Elisabeth Tüllmann? | |
| WAL_KB022_1-010-02 | Nr. 17/1856 | Pate2 | Elisabeth Schlüngemann? | Elisabeth Schlingemann? zu ?kamp | |
| WAL_KB022_1-010-04 | Nr. 19/1856 | Vater_NN | Nierhof zugenannt Vogelfang | Nierhof zugenannt Vogelsang || **Vogelsang** (Claude) |
| WAL_KB022_1-010-04 | Nr. 19/1856 | Pate1 | Henrich Nierhof zugen. Vogelfang | Henrich Nierhof zugenannt Vogelsang || **Vogelsang** (Claude) |
| WAL_KB022_1-010-06 | Nr. 21/1856 | Vater_NN | Menne? gen. Pöter | Wenner? gen. Pöter | |
| WAL_KB022_1-010-06 | Nr. 21/1856 | Pate1 | Carl Brampel? | Carl Bramsel? | |
| WAL_KB022_1-010-08 | Nr. 23/1856 | Mutter_VN | Christina | Christine | |
| WAL_KB022_1-010-10 | Nr. 25/1856 | Vater_NN | Lißmann? | Süßmann? | |
| WAL_KB022_1-010-11 | Nr. 26/1856 | Pate2 | Bernardina Grobschädel? | Bernardina Großscheidfeld? | |
| WAL_KB022_1-010-12 | Nr. 27/1856 | Mutter_NN | Holtz | Holz | |
| WAL_KB022_1-010-12 | Nr. 27/1856 | Pate2 | Maria Francisca Holtz | Maria Francisca Holz | |
| WAL_KB022_1-010-13 | Nr. 28/1856 | Vater_NN | Schlüfener? | Schlüsener? | |
| WAL_KB022_1-010-14 | Nr. 29/1856 | Vater_NN | Burfstedde? | Burstedde? | |
| WAL_KB022_1-010-14 | Nr. 29/1856 | Mutter_NN | Roßmeier | Plaßmeier? | |
| WAL_KB022_1-010-14 | Nr. 29/1856 | Pate2 | Bernardina Burfstedde? | Bernardina Burstedde? | |

## Nur Fragezeichen verschieden

| ID | Nr. | Feld | ChatGPT | Claude | Jörg |
|---|---|---|---|---|---|
| WAL_KB022_1-006-08 | Nr. 68/1855 | Mutter_NN | Breickmann? | Breickmann | |
| WAL_KB022_1-006-08 | Nr. 68/1855 | Pate2 | Gertrud Breickmann? | Gertrud Breickmann | |
| WAL_KB022_1-006-14 | Nr. 74/1855 | Mutter_NN | Schäferhof? | Schäferhof | |
| WAL_KB022_1-007-03 | Nr. 78/1855 | Mutter_NN | Melchers? | Melchers | |
| WAL_KB022_1-007-05 | Nr. 80/1855 | Mutter_NN | Breickmann? | Breickmann | |
| WAL_KB022_1-007-05 | Nr. 80/1855 | Pate1 | Hermann Breickmann? | Hermann Breickmann | |
| WAL_KB022_1-007-07 | Nr. 82/1855 | Vater_NN | Flume | Flume? | |
| WAL_KB022_1-007-10 | Nr. 85/1855 | Mutter_NN | Flume | Flume? | |
| WAL_KB022_1-007-14 | Nr. 89/1855 | Vater_NN | Hannes | Hannes? | |
| WAL_KB022_1-007-14 | Nr. 89/1855 | Pate1 | Joseph Heilermann? | Joseph Heilermann | |
| WAL_KB022_1-009-01 | Nr. 1/1856 | Pate2 | Bernardina Billmann | Bernardina Billmann? | |
| WAL_KB022_1-009-03 | Nr. 3/1856 | Vater_NN | Wengemann? | Wengemann | |
| WAL_KB022_1-009-07 | Nr. 7/1856 | Vater_NN | Speckbrock? | Speckbrock | |
| WAL_KB022_1-009-07 | Nr. 7/1856 | Pate1 | Henrich Gertz | Henrich Gertz? | |
| WAL_KB022_1-009-07 | Nr. 7/1856 | Pate2 | Agnes Speckbrock? | Agnes Speckbrock | |
| WAL_KB022_1-009-09 | Nr. 9/1856 | Pate1 | Johann Friehof? | Johann Friehof | |
| WAL_KB022_1-009-12 | Nr. 12/1856 | Mutter_NN | Dreckmann? | Dreckmann | |
| WAL_KB022_1-009-12 | Nr. 12/1856 | Pate2 | Bernardina Billmann | Bernardina Billmann? | |
| WAL_KB022_1-010-02 | Nr. 17/1856 | Mutter_NN | Westrup? | Westrup | |
| WAL_KB022_1-010-02 | Nr. 17/1856 | Pate1 | Johann Westrup? | Johann Westrup | |
| WAL_KB022_1-010-04 | Nr. 19/1856 | Mutter_NN | Rump | Rump? | |
| WAL_KB022_1-010-04 | Nr. 19/1856 | Pate2 | Catharina Rump | Catharina Rump? | |
| WAL_KB022_1-010-07 | Nr. 22/1856 | Mutter_NN | Hundstein? | Hundstein | |
| WAL_KB022_1-010-09 | Nr. 24/1856 | Pate1 | Theodor Overthun? | Theodor Overthun | |
| WAL_KB022_1-010-10 | Nr. 25/1856 | Pate1 | Bernard Knopper? | Bernard Knopper | |
| WAL_KB022_1-010-10 | Nr. 25/1856 | Pate2 | Sibilla Rusche | Sibilla Rusche? | |
| WAL_KB022_1-010-12 | Nr. 27/1856 | Pate1 | Franz Schmöle? | Franz Schmöle | |
| WAL_KB022_1-010-14 | Nr. 29/1856 | Pate1 | Wilhelm Schapmann? | Wilhelm Schapmann | |
