# Anleitung: Standesamt Waltrop – Heiratsregister (Nebenregister/Zweitschrift) 1874–1899

Quelle: Landesarchiv NRW, Abt. Ostwestfalen-Lippe, Bestand P 9/13 (Standesämter Kreis Recklinghausen), Standesamt Waltrop. Lizenz CC BY-SA 4.0.
Das Standesamt Waltrop umfasste das ganze Amt Waltrop: Waltrop, **Horneburg**, Henrichenburg, Leveringhausen, Oberwiese, Elmenhorst, Lippe, Brockenscheidt, Holthausen usw. Für unser Ortsfamilienbuch zählen nur Einträge mit **Bezug zu Horneburg**.

Scans: horneburg/scans/LAV_P9-13_<Nr>/LAV_P9-13_<Nr>_<NNN>.jpg (NNN = Bild = tx_dlf[page] im DFG-Viewer). Die ersten Bilder sind Kartonschild, Umschlag und Farbkarte.
Meist ist ein Bild EINE Seite. Ein Eintrag = Vorderseite (Nr., Datum, Bräutigam, Braut, Zeuge 3) + Rückseite (Zeuge 4 Rest, Unterschriften, Randvermerke, Beglaubigung). Gelegentlich ist dieselbe Seite doppelt aufgenommen (einmal mit Farbkarte) – dann nur einmal erfassen. Am Ende steht oft ein Abschlussvermerk („Ende des Jahres … enthält N Eintragungen“) und ggf. ein Namensverzeichnis – nicht erfassen, aber die Zahl N in der Antwort nennen.

## Ausschnitte
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 1000
Erst das ganze Bild klein (Breite 900) ansehen, dann die beschriebene Seite in 2–3 Streifen (z. B. y 0–0.40, 0.35–0.72, 0.68–1.0) mit Breite 1000–1200. Schwierige Wörter enger und breiter (1400). Ausschnitte nach tiles/<deinname>/.

## Horneburg-Bezug prüfen (erst grob lesen!)
Ein Eintrag hat Bezug, wenn bei Bräutigam ODER Braut „geboren zu“ oder „wohnhaft zu“ Horneburg steht, oder die Eltern als „zu Horneburg“/„in Horneburg“ wohnhaft genannt sind, oder ein Ortsteil/Hof von Horneburg (z. B. „Horneburg Nr. 12“, „Bauerschaft Horneburg“). Im Zweifel (z. B. Ortsname unleserlich) → als Bezug behandeln und „Bezug?“ in Bemerkung.
- **Mit Bezug:** vollständige Zeile in die Hauptdatei.
- **Ohne Bezug:** nur eine Kurzzeile in die Datei `_andere` (Nr|Bild|Datum_ISO|Bräutigam VN NN|Wohnort Br|Braut VN NN|Wohnort Braut). Nicht genauer lesen.

## Ausgabeformat Hauptdatei (Pipe-getrennt, eine Zeile pro Heirat, UTF-8, 24 Felder)
ID|Bild|Bild_Rueckseite|Nr|Datum_Quelle|Datum_ISO|Br_VN|Br_NN|Br_Stand|Br_Religion|Br_Alter_Geb|Br_Geburtsort|Br_Wohnort|Br_Eltern|Braut_VN|Braut_NN|Braut_Stand|Braut_Religion|Braut_Alter_Geb|Braut_Geburtsort|Braut_Wohnort|Braut_Eltern|Zeugen|Rest
wobei Rest = Randvermerke|Unsicher|Bemerkung|Ausschnitt  → insgesamt also 27 Felder:
ID|Bild|Bild_Rueckseite|Nr|Datum_Quelle|Datum_ISO|Br_VN|Br_NN|Br_Stand|Br_Religion|Br_Alter_Geb|Br_Geburtsort|Br_Wohnort|Br_Eltern|Braut_VN|Braut_NN|Braut_Stand|Braut_Religion|Braut_Alter_Geb|Braut_Geburtsort|Braut_Wohnort|Braut_Eltern|Zeugen|Randvermerke|Unsicher|Bemerkung|Ausschnitt

- ID = STA_H_<Jahr>-<Nr dreistellig>, z. B. STA_H_1874-001 (Jahr = Registerjahr)
- Datum_Quelle: Ort und Datum wie geschrieben, gekürzt („Waltrop am siebenzehnten October 1874“); Datum_ISO = 1874-10-17
- Br_Stand: Beruf/Stand („Schuhmachermeister“, „Ackerer“, „Tagelöhner“); Religion „kath.“/„ev.“
- Alter_Geb: wie angegeben: „29 J.“ oder (spätere Formulare) „geb. 12.3.1850“ bzw. beides
- Wohnort mit Zusatz („Dorf Waltrop“, „Horneburg Nr. 45“, „Bauerschaft Oberwiese“)
- Eltern: „Vater VN NN (Stand, Wohnort, verstorben?) & Mutter VN geb. NN (…)“ – wörtlich gekürzt, „verstorben“ als „†“
- Zeugen: „VN NN (Stand, Alter, Wohnort); VN NN (…)“
- Randvermerke: z. B. spätere Scheidung, Namensänderung, Berichtigung – Kurzinhalt mit Datum
- Ausschnitt: Lage des Eintrags auf der VORDERSEITE „x0 y0 x1 y1“ (Anteile 0–1 des ganzen Bildes, zwei Nachkommastellen, eher großzügig)
- Nachnamen quellengetreu (Schreibweise des Standesbeamten), keine Normalisierung. Frauen: Geburtsname in Braut_NN; frühere Ehenamen von Witwen in Bemerkung („verw. Schulte“).
- NIE raten. Unsicheres mit „?“ am Wort markieren, Feldnamen in Unsicher aufzählen.
- Felder ohne Inhalt leer lassen, aber alle Pipes setzen (genau 26 Pipes je Zeile).

Beispiel (ausgedacht, nur Form):
STA_H_1875-012|034|035|12|Waltrop am fünften Mai 1875|1875-05-05|Heinrich|Schulte|Ackerknecht|kath.|27 J.|Horneburg|Horneburg Nr. 17|† Tagelöhner Wilhelm Schulte & Maria geb. Kemper, wohnh. Horneburg|Anna Maria|Elfert|ohne Gewerbe|kath.|24 J.|Datteln|Horneburg|Ackerer Bernard Elfert & † Elisabeth geb. Spörkel|Joseph Behler (Schneider, 40 J., Horneburg); August Becker (Schornsteinfeger, 33 J., Waltrop)||Br_Eltern||0.50 0.03 0.98 0.97

## Ergebnis
Schreibe nach horneburg/agenten/STA_H_<Bandnr>.txt (erste Zeile Kommentar „# P9-13 Nr. <Bandnr>, Bilder von–bis, Jahr“) und die Kurzzeilen nach horneburg/agenten/STA_H_<Bandnr>_andere.txt. **Nach jedem Eintrag anhängen**, damit bei Abbruch nichts verloren geht. Wenn die Datei schon existiert, zuerst lesen und nach dem letzten erfassten Eintrag weitermachen.
Antwort am Ende (kurz): Jahr, Anzahl Einträge gesamt (lt. Abschlussvermerk und gezählt), davon mit Horneburg-Bezug, Lücken/doppelte Aufnahmen, 5 wichtigste unsichere Stellen.
