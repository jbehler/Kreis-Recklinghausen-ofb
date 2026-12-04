# Anleitung: Standesamt Waltrop – Sterberegister (Nebenregister/Zweitschrift) 1874–1938

Quelle: Landesarchiv NRW, Abt. Ostwestfalen-Lippe, Bestand P 9/13, Standesamt Waltrop (C = Sterberegister). Lizenz CC BY-SA 4.0.
Das Standesamt Waltrop umfasste das ganze Amt Waltrop: Waltrop (Dorf), **Horneburg**, Henrichenburg, Leveringhausen, Oberwiese, Elmenhorst, Lippe, Brockenscheidt, Holthausen, Becklem, Rapen usw. Für unser Ortsfamilienbuch zählen nur Einträge mit **Bezug zu Horneburg**.

Scans: horneburg/scans/LAV_P9-13_<Nr>/LAV_P9-13_<Nr>_<NNN>.jpg (NNN = Bild). Bild 001/002 = Kartonschild/Umschlag, danach oft eine Aufnahme mit Farbkarte (doppelt). In der Regel steht **ein Eintrag pro Bild** (eine Seite). Nachtragszettel können zu Mehrfachaufnahmen derselben Seite führen – dann nur einmal erfassen. Am Ende Abschlussvermerk („enthält N Eintragungen“), evtl. Namensverzeichnis – nicht erfassen, N in der Antwort nennen.

## Ausschnitte
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 1000
Erst das ganze Bild klein (Breite 800) ansehen – das reicht meist, um „wohnhaft zu“ und den Namen grob zu lesen. Nur bei Horneburg-Bezug die Formularseite in 2–3 Streifen (Breite 1100–1300) genau lesen. Ausschnitte nach tiles/<deinname>/.

## Horneburg-Bezug
Bezug, wenn beim Verstorbenen „wohnhaft zu“ oder „geboren zu“ Horneburg steht, ODER der Sterbeort („in … verstorben“, „zu Horneburg in seiner/ihrer Wohnung“) Horneburg ist, ODER bei Kindern die Eltern in Horneburg wohnen. Der Anzeigende allein (z. B. Nachbar aus Horneburg) reicht NICHT – dann aber Kurzzeile mit Hinweis. Im Zweifel (Ortsname unleserlich) als Bezug behandeln, „Bezug?“ in Bemerkung.
- **Mit Bezug:** vollständige Zeile in die Hauptdatei.
- **Ohne Bezug:** nur Kurzzeile in die Datei `_andere`: Nr|Bild|Datum_Tod_ISO|VN NN|Alter|Wohnort

## Ausgabeformat Hauptdatei (Pipe-getrennt, eine Zeile pro Sterbefall, UTF-8, 22 Felder = 21 Pipes)
ID|Bild|Nr|Datum_Anzeige|Datum_Tod_Quelle|Datum_Tod_ISO|Uhrzeit|Sterbeort|VN|NN|Geschl|Stand_Beruf|Religion|Alter|Geburtsdatum_Geburtsort|Wohnort|Ehepartner|Eltern|Anzeigender|Randvermerke|Unsicher|Bemerkung_Ausschnitt
– Das letzte Feld enthält Bemerkung, dann „ @@ “, dann den Ausschnitt; Beispiel: „Kind; Anzeige durch Vater @@ 0.30 0.08 0.97 0.90“. Ohne Bemerkung: „ @@ 0.30 0.08 0.97 0.90“.

- ID = STA_S_<Jahr>-<Nr dreistellig>, z. B. STA_S_1874-001 (Jahr = Registerjahr)
- Datum_Anzeige ISO (Kopf „Waltrop, am …“), Datum_Tod_Quelle wörtlich gekürzt („am zweiten October 1874 Nachmittags um drei ein halb Uhr“), Datum_Tod_ISO = 1874-10-02, Uhrzeit „15:30“ wenn angegeben
- Sterbeort: „Horneburg, in seiner Wohnung“, „Horneburg Nr. 12“, „Zeche …“, „Krankenhaus Datteln“
- Geschl m/w (Sohn/Tochter/Ehefrau/Witwer usw.); NN = Familienname, bei Ehefrauen/Witwen der **Geburtsname** in Klammern dahinter nicht hierhin – NN ist der Ehename, Geburtsname in Ehepartner/Bemerkung: Schreibe NN „Schulte geb. Elfert“ wie in der Quelle.
- Stand_Beruf („Tagelöhner“, „Ackerer“, „Ehefrau“, „Kind“, „ohne Gewerbe“), Religion „kath.“/„ev.“
- Alter wie angegeben („64 Jahre“, „3 Monate 5 Tage“); Geburtsdatum_Geburtsort wenn genannt („geb. 2.4.1873 zu Laer, Kspl. Steinfurt“)
- Ehepartner: „verheiratet mit Tagelöhner Wilhelm Schulte“ / „Witwe des … “ / „ledig“
- Eltern: „Sohn des † Ackerers Johann Elfert und der Maria geb. Spörkel, zu Horneburg“
- Anzeigender: „VN NN (Stand, Wohnort, Beziehung – z. B. Vater, Sohn, Nachbar)“
- Randvermerke: Kurzinhalt mit Datum (Berichtigungen usw.)
- Ausschnitt: „x0 y0 x1 y1“ als Anteile des ganzen Bildes (zwei Nachkommastellen, eher großzügig)
- Nachnamen quellengetreu. NIE raten: Unsicheres mit „?“ am Wort, betroffene Felder in Unsicher aufzählen.
- Alle Pipes setzen, auch bei leeren Feldern (genau 21 Pipes je Zeile).

Beispiel (ausgedacht, nur Form):
STA_S_1880-045|049|45|1880-05-03|am zweiten Mai 1880 Vormittags um zehn Uhr|1880-05-02|10:00|Horneburg Nr. 17, in seiner Wohnung|Johann Heinrich|Schulte|m|Tagelöhner|kath.|64 Jahre|geb. zu Horneburg|Horneburg Nr. 17|verheiratet mit Maria Anna geb. Elfert|Eltern: † Ackerer Bernard Schulte und † Elisabeth geb. Spörkel|Heinrich Schulte (Sohn, Bergmann, Horneburg)||| @@ 0.30 0.08 0.97 0.92

## Ergebnis
Schreibe nach horneburg/agenten/STA_S_<Bandnr>.txt (erste Zeile Kommentar „# P9-13 Nr. <Bandnr>, Bilder von–bis, Jahr“) und Kurzzeilen nach horneburg/agenten/STA_S_<Bandnr>_andere.txt. **Nach jedem Eintrag bzw. alle paar Bilder anhängen**, damit bei Abbruch nichts verloren geht. Wenn die Dateien schon existieren: zuerst lesen und nach dem letzten erfassten Eintrag weitermachen.
Antwort am Ende (kurz, Deutsch): Jahr, Anzahl Einträge (Abschlussvermerk / gezählt), davon mit Horneburg-Bezug, Besonderheiten der Bildfolge, 5 wichtigste unsichere Stellen.
