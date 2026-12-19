# Adressen und Einwohner (Horneburg)

Ziel (mit Jörg abgestimmt, Dez. 2026): Übersicht, wer an welcher Adresse gewohnt hat, danach eine Karte. Zuerst nur Horneburg.

## Entscheidungen (Jörg, 19.12.2026)
- Umfang: Horneburg, Hausnummern und Straßen, dazu Höfe, Bauerschaften und Ortsteile aus den Kirchenbüchern als eigene, gröbere Ebene.
- Alte Hausnummern (vor 1910, „Horneburg Nr. 40“, KB005 „No. domus“) und Straßenadressen (ab 1910) bleiben vorerst getrennt, keine Konkordanz.
- Ausgabe: CSV im Repository und eine Seite auf der Website.
- Karte: historische Karte, Quelle noch offen (Lizenz vor Verwendung prüfen), Vorschlag siehe Kartenbasis.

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
- Verheiratete Frauen, die nur über den Geburtsnamen passen und deren Ehemann im OFB anders heißt, bekommen einen Abzug und den Hinweis „1939 wäre der Ehename zu erwarten“.
- Haushalt: Ist ein OFB-Angehöriger des Kandidaten (Ehepartner, Kind, Elternteil, Geschwister) Kandidat für eine andere Person derselben Adresse 1939, gibt das +25 Punkte und den Hinweis „Haushalt 1939 passt“, bei mehreren Kandidaten zusätzlich „nur dieser Kandidat lebt 1939 mit OFB-Angehörigen zusammen“. Angehörige nur an anderer Adresse werden vermerkt, ohne Abzug.
- PIDs sind nicht dauerhaft (neu vergeben bei jedem Lauf von `ofb_link.py`), und die eingecheckte `personen_zeitungssuche.csv` war am 19.12.2026 veraltet (andere PIDs als `ofb_personen.csv`). Deshalb holt `horneburg/ofb_stand.py` einen frischen Stand aus einer temporären Kopie des Repositorys (Repository bleibt unverändert), und `Ziel` ist der dauerhafte Erwähnungsschlüssel (z. B. `T:HOR_KB007-020-02:K`, wie in `verknuepfungen_manuell.csv`), `PID_Stand` nur zur Orientierung. Auch die PIDs in `adressen.csv` gelten nur für den Stand ihres Laufs (`adressen.py` nach `ofb_link.py` neu ausführen).
- Stand 19.12.2026 (frischer OFB-Stand): 324 Personen 1939, 115 mit Kandidaten, davon 19 eindeutig, 48 Vorschlag, 48 mehrdeutig (209 Zeilen). 38 Personen mit Haushaltsbeleg, bei 8 mehrdeutigen lebt genau ein Kandidat mit Angehörigen zusammen.
- Entscheidungsseite (STANDARD.md): `horneburg/einwohnerbuch_1939_paket.py <paket> <zielordner>` baut die Seite (Kennung `einwohnerbuch1939`, je Person ein Fall, je Kandidat ein Feld = Erwähnungsschlüssel aus `Ziel`, Knöpfe Ja/Nein/Anders/Später). Paket 1 = Einwohnerverzeichnis Bild 71 Nr. 1–31 (Auverkamp bis Bergforth). Ausschnitte des Einwohnerbuchs sind Public Domain. Ist der Nachname nur ähnlich, zeigt die Seite zusätzlich bis zu drei Ausschnitte der OFB-Quellen des Kandidaten (Anker-Eintrag und jüngste Kirchenbuch- bzw. Standesamtsstellen aus Spalte `OFB_Quellen`, Scans über die `index.csv` der Bücher in den Scratch-Ordner `ofb_scans` geladen), damit Jörg die Schreibweise im Original prüfen kann. Diese Ausschnitte nur auf der privaten Seite, nie ins Repository.

## Kartenbasis (Vorschlag 19.12.2026, noch nicht von Jörg entschieden)
GeoBasis NRW stellt historische Karten und die heutigen Adressen frei bereit (Datenlizenz Deutschland – Zero 2.0, laut GetCapabilities der Dienste und opengeodata.nrw.de, verträglich mit CC0):
| Karte | Dienst (WMS, `https://www.wms.nrw.de/geobasis/…`) | Stand | Nutzen |
|---|---|---|---|
| Preußische Uraufnahme 1:25 000 | `wms_nw_uraufnahme`, Ebene `nw_uraufnahme_rw` | 1836–1850 | Zeit der Kirchenbuch-Hausnummern |
| Neuaufnahme 1:25 000 | `wms_nw_neuaufnahme`, Ebene `nw_neuaufnahme` | 1891–1912 | Zeit der Standesamts-Hausnummern |
| TK25 1936–1945 | `wms_nw_tk25_1936-1945`, Ebene `nw_tk25_1936-1945` | 1936–1945 | Zeit des Einwohnerbuchs 1939 |
| DGK5 1:5 000 | `wms_nw_dgk5`, Ebene `nw_dgk5_grundriss` | bis 2016 | Hausgrundrisse, Bezug zu heute |
- Heutige Adressen mit Koordinaten: `horneburg/gebref_horneburg.py` liest die Gebäudereferenzen NRW (`opengeodata.nrw.de/produkte/geobasis/lk/akt/gebref_txt/`, gesamt NRW 90 MB, nicht eingecheckt) und schreibt `horneburg/adressen_heute.csv` (Datteln im Umkreis 1,2 km um Im Ort, 605 Adressen, Stand 2026-10-01, UTM32 und WGS84). Probe: die Punkte liegen auf der TK25 1936–1945 passgenau auf den Häusern.
- Maßstab 1:25 000 zeigt Häuser nur grob. Hausgenau wäre das Urkataster (Flurkarten und Mutterrollen, Landesarchiv NRW bzw. Katasteramt Kreis Recklinghausen), Bestand für Horneburg noch nicht geprüft.

## Alte Nummern → Straßen → heutige Straßen (Vorschlag, offen)
- Die Quellen wechseln um 1910 von „Horneburg Nr. …“ zu Straße und Hausnummer (`adressen.csv`: Hausnummern bis 1909, Straßen ab 1910). Die alten Nummern laufen durch den ganzen Ort (z. B. Nr. 4/6/8 → Hauptstraße, Nr. 9–15 → Kreuzstraße).
- Weg 1 (Daten): dieselbe Person bzw. Familie vor 1910 mit Nummer und danach mit Straße. Probe 19.12.2026: Familiennamen an Nr. 1895–1909 gegen Straßenadressen 1910–1924 ergeben für etwa 35 alte Nummern einen Kandidaten, mehrere eindeutig wirkend (Nr. 10/11 Bergforth gt. Küper → Kreuzstraße 3, Nr. 53 Fischer → Am breiten Teich 58, Nr. 65 Brüning → Am breiten Teich 55, Nr. 57 Brinkmöller → Hagemer Straße 14, Nr. 33 Gellenbeck → Schulstraße 5). Umzüge und Familien mit mehreren Häusern machen daraus nur Vorschläge J/N.
- Weg 2 (Quellen): amtliche Umnummerierungsliste um 1910 (Amt Waltrop), Urkataster/Mutterrolle mit Hausnummern, Adressbücher vor und nach 1910. Ob es sie gibt, ist offen.
- Heutige Namen: nach der Eingemeindung nach Datteln (1975) wurden Straßen umbenannt (z. B. heute Horneburger Straße, Schloßstraße, Magdalenenstraße, Im Ort, Alte Freiheit). Welche alte Straße welcher heutigen entspricht und ob die Hausnummern mitgenommen wurden, braucht eine Quelle (Ratsbeschluss bzw. Umbenennungsliste der Stadt Datteln, Adressbuch nach 1975). Lage-Vergleich TK25 1936–1945 mit `adressen_heute.csv` hilft nur bei der Straße, nicht bei der Nummer.

## Offen
- Abweichungen aus `einwohnerbuch_1939_abgleich.csv` mit dem OFB (Kirchenbuch, Standesamt) prüfen, welche Namensform stimmt, für die Verknüpfung, nicht für die Abschrift.
- Prüfliste `adressen_ort_offen.csv` und `ortsteile.csv` mit Jörg durchgehen (Hagen = Hagem? Beckem? Steinrapen).
- Vorschläge `einwohnerbuch_1939_vorschlaege.csv` mit Jörg entscheiden (Entscheidungsseite in Paketen). Noch nicht genutzt: Haushalte (Ehepartner und Kinder an derselben Adresse 1939) zur Trennung von Vater und Sohn.
- Website-Seite, danach Kartenbasis klären.
