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
- `horneburg/einwohnerbuch_1939.csv`: Straßenverzeichnis (Bilder 110–111) quellengetreu, 183 Einträge (Wohnungsinhaber je Haus). Durch Strich wiederholte Nachnamen sind aufgelöst und in der Bemerkung vermerkt. Läuft eine Straße in der nächsten Spalte weiter, gilt der Straßenname weiter (bis 19.12.2026 fehlte er dort, behoben).
- `horneburg/einwohnerbuch_1939_einwohner.csv`: alphabetisches Einwohnerverzeichnis (Bilder 71–74) quellengetreu, 317 Einträge. Nennt mehr Personen als das Straßenverzeichnis (Haustöchter, Hausangestellte, Söhne). Spalte `Adresse_Quelle` wörtlich, `Strasse`/`Hausnr` daraus vereinheitlicht (Hauptstr. → Hauptstraße, Hagemerstr. → Hagemer Straße).
- Ausschnitt = Zeile(n) des Eintrags auf dem Bild, aus der Zeilenerkennung berechnet und stichprobenweise geprüft.
- Gegenlesung: `python3 horneburg/einwohnerbuch_1939_abgleich.py` → `horneburg/einwohnerbuch_1939_abgleich.csv` (jeder Eintrag des Straßenverzeichnisses mit Gegenstück und Abweichungen). Die Zuordnung ist ein Abgleich zweier Drucke, keine Lesungskorrektur. Stand 19.12.2026: 68 ohne Abweichung, die übrigen meist nur Beruf oder Abkürzung, 7 ohne Gegenstück (Spital, Schmeier, Czekai, Bergfort, Budde Heinrich, Bienkowski Eduard, Kuhlmann Anna).
- Abweichende Namensformen beider Verzeichnisse (beide Drucke deutlich, nicht verbessert): Tübing/Fübing, Balau/Balan, Bongart/Bongartz, Kujawo/Kujawa, Kenziora/Kedziora, Sendked/Sendker, Symomski/Symanski, Laskovski/Laskowski, Ohsege/Oßege, Schvalvenberg/Schwalvenberg, Fittko/Tittko, Stimberg/Stimmberg, Sträterhof/Sträterhoff, Kapischka/Kapischke, Nottenkämper/Nottenkemper, Hesse/Heße, Greve/Grewe, Lukas/Lucas, Sindern/Sinder (das Einwohnerverzeichnis führt August, Elisabeth, Friederike, Josef unter „Sinder“, Josef Bäcker unter „Sindern“). „Fimpeer?“ im Straßenverzeichnis ist beschädigt, das Einwohnerverzeichnis hat Fimpler.
- Der Bildserver hat einen Bot-Schutz für Originalauflösung, Abruf mit `/full/1370,/0/default.jpg` funktioniert.

## Adressübersicht (`horneburg/adressen.py`)
`python3 horneburg/adressen.py` (nach jedem `ofb_link.py`-Lauf und nach Änderungen an den Quellen neu ausführen) schreibt:
- `horneburg/adressen.csv`: eine Zeile je Nennung einer Wohnadresse mit Ebene, Ort, Straße, Hausnummer, Jahr, Quelle, Rolle, Name laut Quelle, PID/FID aus dem OFB, Adresse wörtlich, Link und Ausschnitt. Stand 19.12.2026: 5.149 Nennungen.
- `horneburg/adressen_haeuser.csv`: eine Zeile je Adresse mit Zeitraum, Zahl der Nennungen und Familiennamen mit Jahren (242 Adressen).
- `horneburg/adressen_ort_offen.csv`: Ortsangaben aus den Kirchenbüchern ohne Zuordnung (Prüfliste, z. B. Hagen, Steinrapen, Hofnamen des 17. Jh.).

Regeln:
- Ebenen getrennt: `No. domus` (KB005 1808–1815), `Hausnummer` (Standesamt „Horneburg Nr. …“), `Straße` (Standesamt ab 1910, Einwohnerbuch 1939), `Ortsteil`.
- Straßen zählen nur mit „Horneburg“ im selben Textabschnitt (nicht „Waltrop, Hochstraße“, „Datteln, Hafenstraße“). Bemerkungsspalten werden nicht ausgewertet. KB014 ist ausgeschlossen.
- Ortsteile nur über `horneburg/ortsteile.csv` (Muster → Ortsteil, Vorschlag zur Prüfung durch Jörg). „Horneburg“ in Abschnitten mit Pfarre/Pfarrkind/parochia/Kirchspiel zählt nicht (Pfarrei statt Dorf). Kirchenbuch-Heiraten nennen die Herkunft, nicht sicher den Wohnort (Rolle „Herkunft“).
- PID nur, wo das OFB den Eintrag schon einer Person zuordnet (Verstorbene, Brautleute, Vater über die Familie des Täuflings, Ehepartner nur bei genau einer Ehe). Anzeigende, Zeugen und Eltern nur mit Namen laut Quelle. Einwohnerbuch 1939 noch ohne PID.
- Rollen „Sterbeort“ und „Geburtsort“ sind Aufenthaltsorte, nicht unbedingt der Wohnsitz. Bei Geburtsort ist das Jahr das Geburtsjahr, sofern angegeben.

## Verknüpfung Einwohnerbuch 1939 → OFB (`horneburg/einwohnerbuch_1939_verknuepfung.py`)
Ergebnis `horneburg/einwohnerbuch_1939_vorschlaege.csv`, eine Zeile je Person von 1939 und OFB-Kandidat (Personen aus beiden Verzeichnissen über den Abgleich zusammengeführt). `Entscheidung` bleibt leer bis Jörg J/N wählt, das OFB wird nicht verändert.
- Kandidat: Familien-, Geburts-, Ehe- oder genannt-Name (`Suchnamen`) gleich bzw. sehr ähnlich, Vorname gleich, Kurzform (`vornamen_kurzformen.csv` und Liste im Skript) oder Abkürzung mit Punkt, Geschlecht des Vornamens passt, kein Sterbeeintrag, geboren 1845–1925 (ohne Geburt: erstes Ereignis ab 1868).
- Adressbeleg 1900–1938 aus `adressen.csv`: die Person selbst, ihre Familie (Eltern, Geschwister, Ehepartner, Kinder) oder eine Todesanzeige unter ihrem Namen, wenn sie dabei mindestens 18 war. Der Name des Anzeigenden unterscheidet Vater und Sohn gleichen Namens nicht.
- Einschätzung `eindeutig`: genau ein Kandidat, voller Vorname, gleiche Adresse, Kandidat passt zu keiner anderen Person von 1939. `vorschlag`: ein Kandidat ohne diese Belege. `mehrdeutig`: mehrere Kandidaten (meist Vater und Sohn gleichen Namens oder nicht zusammengeführte Väter-Einträge im OFB).
- Hinweise in `Grund`: Haustochter oder Student über 40 bzw. verheiratet, Witwe ohne Ehe im OFB, Invalide/Witwe unter 50.
- Stand 19.12.2026: 324 Personen 1939, 121 mit Kandidaten, davon 8 eindeutig, 47 Vorschlag, 66 mehrdeutig (247 Zeilen).

## Offen
- Abweichungen aus `einwohnerbuch_1939_abgleich.csv` mit dem OFB (Kirchenbuch, Standesamt) prüfen, welche Namensform stimmt, für die Verknüpfung, nicht für die Abschrift.
- Prüfliste `adressen_ort_offen.csv` und `ortsteile.csv` mit Jörg durchgehen (Hagen = Hagem? Beckem? Steinrapen).
- Vorschläge `einwohnerbuch_1939_vorschlaege.csv` mit Jörg entscheiden (Entscheidungsseite in Paketen). Noch nicht genutzt: Haushalte (Ehepartner und Kinder an derselben Adresse 1939) zur Trennung von Vater und Sohn.
- Website-Seite, danach Kartenbasis klären.
