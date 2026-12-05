# Anleitung: Tabellarische Taufbücher Horneburg KB006_1 (1833–1862) und KB007 (1863–1911)

Quelle: kath. Pfarrei St. Maria Magdalena, Horneburg, Matricula. Vorgedruckte Tabellen „Geborene und Getaufte“, deutsch, Kurrent/Latein gemischt.
Scans: horneburg/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN). Sehr groß (ca. 3450 x 2650 px).

## Aufbau und Ausschnitte
Jede Doppelseite ist EINE Tabelle über beide Seiten: links typischerweise laufende Nr., Name des Kindes, Geschlecht, Geburtstag/-stunde, Vater (Name, Stand), Mutter (Vor- und Geburtsname), Wohnort; rechts Taufdatum, Taufender, Paten, Bemerkungen (Spaltenköpfe beim ersten Bild genau lesen!). Die Jahreszahl steht im Kopf („im Jahre 18..“).
Schneide immer GLEICHE y-Bereiche aus linker (x 0.0–0.52) und rechter Seite (x 0.48–1.0), damit die Zeilen zusammenpassen; pro Seite 4 Bänder (y 0–0.30, 0.27–0.55, 0.52–0.80, 0.77–1.0), Zielbreite 1100:
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 1100
Ordne linke und rechte Zeile über die laufende Nummer bzw. die Zeilenposition zu. Ausschnitte nach tiles/<deinname>/.
Randvermerke (Sterbedaten, Heiratsvermerke, Legitimation) in Bemerkung übernehmen.

## Was erfassen
Jeden Taufeintrag. Das Buch ist ein Mischbuch: Heiraten, Sterbefälle, Firmungen, Notizen NICHT als Taufe erfassen, sondern je eine Zeile in die Datei „sonstiges“ (Bild, Seite, Art, Datum, Kurzinhalt).
Schreibweise quellengetreu (Joannes, Diethericus, Dochter …), Vornamen nicht normalisieren. Latein ebenso (Genitiv/Dativ in den Nominativ setzen: „Joannis Schulte“ → Vater Joannes Schulte; „Patrini Joanne Westkamp“ → Joannes Westkamp).
Typische Formeln: „ist N.N. sein Sohn / seine Dochter getaufft worden und genandt X; die taufpatten / gevattern / Zeugen sind gewesen A und B“; lateinisch „baptizatus/a est … filius/filia legitimus/a … patrini / susceptores / levantes …“.
Titel/Ämter (D., Dn., Dna., Fraw, Pastor, Kellner, Cellarius, Rentmeister, „zu/zur/auf der/im <Hof/Ort>“) in Bemerkung bzw. Ort aufnehmen.
NIE raten. Unsicheres mit „?“ direkt am Wort markieren (Schmidt?), ganz Unleserliches als „?“; die betroffenen Felder in Spalte Unsicher nennen.

## Datum
Datum_Quelle wörtlich. Datum_ISO: 7bris=September, 8bris=Oktober, 9bris=November, Xbris=Dezember. Wenn 7/8/9bris nicht sicher unterscheidbar: aus der Reihenfolge der Nachbareinträge erschließen und im Feld Unsicher „Monat“ angeben. Festtage (Michaelis 29.9., Simonis et Judae 28.10., Heilige Drei Könige 6.1., Ostern/Pfingsten berechnen – gregorianischer Kalender) in Datum_ISO umrechnen und in Bemerkung „Datum aus Festtag“.

## Ausgabeformat (Pipe-getrennt, eine Zeile pro Taufe, UTF-8)
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- Ausschnitt (18. Feld, PFLICHT): Lage des Eintrags im Bild, damit man ihn später zur Kontrolle ausschneiden kann: „x0 y0 x1 y1“ als Anteile des GANZEN Bildes (0–1, zwei Nachkommastellen), z. B. „0.03 0.41 0.50 0.58“. Aus den Koordinaten deines Ausschnitts umrechnen (Zeilenposition im Ausschnitt anteilig). Bei Tabellen über beide Seiten x 0.00–1.00 und nur den y-Bereich der Zeile. Lieber etwas großzügig (±0.02).
- ID = HOR_<SIG>-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. HOR_KB006_1-011-01 oder HOR_KB007-011-01
- Geschl m/w (Sohn/filius = m, Dochter/filia = w)
- Paten: „Vorname Nachname [zu Ort]“; mehr als 3 Paten → weitere in Bemerkung
- Unsicher: kommagetrennt, z. B. „Vater_NN, Pate2, Monat“
Beispielzeilen (aus den Bildern 3–10, schon erfasst):
T1653-02|5|7|Anno 1653 den 14 Aprilis|1653-04-14|Laurentius|m|Albert|Heidtfeldt||||Theodorus Middeldorp|Elisabeth Schluters|||Pate Pastor Horneburgensis
T1656-05|8|12|Anno 1656 den 26 Martij|1656-03-26|Margaretha|w|Caspar|Schulte||||Margaretha Schulte|Johan Plumbe zu Klep?||Pate2|
T1652-01|4|5|Anno 1652 auf der heiligen drey Koenigen tag|1652-01-06|Catharina|w|||||Elisabeth|Richters?|Amandt Deyte? zu Meckinghoven|Anna Brandts||Mutter_NN, Pate1|nur Mutter genannt; Datum aus Festtag

## Namenshilfe
Kein Register vorhanden. Häufige Familien in Horneburg um 1800–1835: Benke, Fleitmann, Woestkamp, Plankermann, Spörckel/Sporkel, Lugge, Behler, Berse, Schulte (gen. Dirks/Wilms/Schenk, Hubbert, zu Meckinghoven), Wulff, Hemerde, Averbeck, Steinkuhle, Rombeck, Wilmann, Kremer, Sternemann, Beisinghoff, Kipe, Stöve, Halstrick, Bornemann, Westhoff, Schwarzhoff, Elfert, Keus, Horn, Peveling, Bröß, Kessenbaum (gen. Backhaus), Schürmann, Holtfort, Gladdi, Luthe, Predeck, Koppelkamp, Winkelmann, Bergforth.
Orte: Horneburg, Meckinghoven, Becklem, Erkenschwick, Rapen/Steinrapen, Datteln, Henrichenburg, Suderwich, Oer, Recklinghausen, Waltrop.
Pfarrer: Uphoff (ab 1819), danach Nachfolger – Namen bei Bedarf aus der Spalte „Taufender“ übernehmen.

## Ergebnis
Schreibe deine Taufen nach horneburg/agenten/<SIG>_<von>-<bis>.txt (erste Zeile ein Kommentar „# Bilder von–bis“), sonstige Einträge nach horneburg/agenten/<SIG>_<von>-<bis>_sonstiges.txt. Schreibe nach jedem Bild (anhängen), damit bei Abbruch nichts verloren geht.
Antwort am Ende (kurz): Anzahl Taufen je Bild, Zeitraum, Besonderheiten (Sprachwechsel, Schreiberwechsel, Lücken, leere Seiten, Nicht-Tauf-Einträge), und die 10 wichtigsten unsicheren Stellen.

## Weitere Hinweise
- Datum_Quelle = Taufdatum wie geschrieben; Datum_ISO = Taufdatum. Geburtsdatum/-stunde in Bemerkung („geb. 12.3.1840, 5 Uhr früh“). Stand/Beruf des Vaters und Hausnummer in Bemerkung, Wohnort in Vater_Ort_Hof.
- Uneheliche Kinder: Mutter erfassen, Vater nur wenn genannt; „unehelich“ in Bemerkung.
- Totgeburten / Nottaufen ohne Namen: in „sonstiges“.
- Taufen anderer Pfarreien (z. B. Datteln) erfassen und in Bemerkung kennzeichnen.
- Spätere Randvermerke (Sterbedaten, Heirat) in Bemerkung übernehmen.
