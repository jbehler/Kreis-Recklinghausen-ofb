# Adressen und Einwohner (Horneburg)

Ziel (mit Jörg abgestimmt, Dez. 2026): Übersicht, wer an welcher Adresse gewohnt hat, danach eine Karte. Zuerst nur Horneburg.

## Entscheidungen (Jörg, 19.12.2026)
- Umfang: Horneburg, Hausnummern und Straßen, dazu Höfe, Bauerschaften und Ortsteile aus den Kirchenbüchern als eigene, gröbere Ebene.
- Alte Hausnummern (vor 1910, „Horneburg Nr. 40“, KB005 „No. domus“) und Straßenadressen (ab 1910) bleiben vorerst getrennt, keine Konkordanz.
- Ausgabe: CSV im Repository und eine Seite auf der Website.
- Karte: historische Karte, Quelle noch offen (Lizenz vor Verwendung prüfen).

## Quellen mit Adressen
| Quelle | Zeitraum | Art der Angabe |
|---|---|---|
| KB005 Sterbefälle und Taufen | 1808–1815 | „No. domus …“ (zwei Zahlenbereiche 3–49 und 427–518, Bedeutung ungeklärt) |
| Standesamt Waltrop, Sterbefälle und Heiraten | 1874–1909 | „Horneburg Nr. …“ (auch 13 1/4, 50/1, 4a) |
| Standesamt Waltrop, Sterbefälle | 1910–1937 | Straße und Hausnummer |
| Einwohnerbuch Amtsbezirk Waltrop 1939 | 1939 | Straßenverzeichnis: Straße, Hausnummer, Bewohner mit Beruf |
| Kirchenbücher | ab 1642 | Ortsteil, Bauerschaft, Hofname (Spalten Vater_Ort_Hof, Stand_Beruf_Ort, Herkunft) |

## Einwohnerbuch 1939
- DigiBib CompGen, PID 88080226X_1939, Lizenz laut METS Public Domain Mark. Bilder nicht einchecken, nur Links (`https://www.digibib.genealogy.net/viewer/image/88080226X_1939/<Bild>/`).
- Horneburg: Einwohnerverzeichnis (alphabetisch) Bilder 71–74 (S. 57–60), Straßenverzeichnis Bilder 110–111 (S. 94–95).
- `horneburg/einwohnerbuch_1939.csv`: Straßenverzeichnis quellengetreu, 183 Einträge. Durch Strich wiederholte Nachnamen sind aufgelöst und in der Bemerkung vermerkt. Abweichungen zum alphabetischen Verzeichnis (S. 57, Buchstaben A–G) stehen in der Bemerkung. Ausschnitt = Zeile(n) des Eintrags auf dem Bild.
- Der Bildserver hat einen Bot-Schutz für Originalauflösung, Abruf mit `/full/1370,/0/default.jpg` funktioniert.

## Offen
- Alphabetisches Einwohnerverzeichnis (Bilder 71–74) als Gegenlesung, besonders Ohsege, Symomski, Sendked, Fimpeer?, Schvalvenberg, Kalfhaus.
- `horneburg/adressen.csv` aus Kirchenbuch und Standesamt, mit Personen-ID aus dem OFB.
- Website-Seite, danach Kartenbasis klären.
