# Anleitung: Tabellarische Taufbücher Datteln St. Amandus (KB028 1878–1898, KB024 1854–1877, KB022 1840–1853, KB019 1826–1839)

Quelle: kath. Pfarrei St. Amandus, Datteln (Vest Recklinghausen), Matricula (Bistumsarchiv Münster).
Scans: datteln/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN im Matricula-Link). Sehr groß (ca. 3400 x 2620 px).

## Aufbau (KB028, bei anderen Büchern Spaltenköpfe beim ersten Bild genau lesen!)
Jede Doppelseite ist EINE Tabelle „Geborne und Getaufte im Jahre …“ über beide Seiten:
- links: Nr. | Tauf-Name des Kindes | Tag und Stunde der Geburt (in Buchstaben und Ziffern) | ehelich/unehelich | Vor- und Zuname des Vaters, auch Stand (meist „Nachname, Vorname“ und darunter der Stand, z. B. „Weishaupt, Joseph / Schneidermeister“)
- rechts: Vor- und Zuname der Mutter (Geburtsname) | Wohnort der Eltern | Tag der Taufe und Name des Pfarrers | Namen der Taufpathen
- Jahreszahl im Kopf („im Jahre … = 1878“). Taufmonat steht nur beim ersten Eintrag eines Monats, darunter „—“ = derselbe Monat.
- Links unter der Nr./dem Namen stehen oft spätere Randvermerke (z. B. „getraut 2.10.12 in Datteln mit Josephine Weik aus Datteln“, Sterbevermerke). Diese vollständig in Bemerkung übernehmen.

## Ausschnitte
Schneide immer GLEICHE y-Bereiche aus linker (x 0.0–0.52) und rechter Seite (x 0.48–1.0), damit die Zeilen zusammenpassen; pro Seite 4 Bänder (y 0–0.30, 0.27–0.55, 0.52–0.80, 0.77–1.0), Zielbreite 1100:
    python3 horneburg/tile.py <bild.jpg> <ausgabe.jpg> x0 y0 x1 y1 1100
Ordne linke und rechte Zeile über die laufende Nummer bzw. die Zeilenposition zu. Ausschnitte nach tiles/<deinname>/ schreiben und mit dem Read-Tool ansehen. Für schwierige Wörter einen engeren Ausschnitt mit Breite 1200–1500 erzeugen.

## Was erfassen
Jeden Taufeintrag. Totgeburten / Nottaufen ohne Namen, Heiraten, Sterbefälle, Notizen, Register NICHT als Taufe, sondern je eine Zeile in die Datei „sonstiges“ (Bild, Seite, Art, Datum, Kurzinhalt).
Schreibweise quellengetreu, Vornamen nicht normalisieren.
NIE raten. Unsicheres mit „?“ direkt am Wort markieren (Schmidt?), ganz Unleserliches als „?“; die betroffenen Felder in Spalte Unsicher nennen.

## Ausgabeformat (Pipe-getrennt, eine Zeile pro Taufe, UTF-8)
**Kein senkrechter Strich `|` im Feldtext** der Transkriptionsdateien (Trennzeichen): stattdessen `/` oder Komma.
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- ID = DAT_<SIG>-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. DAT_KB028-005-01
- KB_Seite: gedruckte/geschriebene Seitenzahl oben links (linke Seite), z. B. 5
- Datum_Quelle = Taufdatum wie geschrieben (z. B. „16. März“, „24. —“); Datum_ISO = Taufdatum (Jahr aus dem Kopf, Monat ggf. von oben übernehmen)
- Geschl m/w aus dem Vornamen (bei Zweifel ? und Unsicher „Geschl“)
- Vater_Ort_Hof = Wohnort der Eltern (z. B. Datteln, Meckinghoven, Natrop, Klostern, Hagem, Ahsen, Pelkum, Bockum …)
- Paten: „Vorname Nachname“ (Witwe/Ehefrau/Jungfrau → Bemerkung oder vor dem Namen behalten, z. B. „Ehefrau Catharina Weishaupt“); mehr als 3 Paten → weitere in Bemerkung
- Bemerkung: „Nr. 25/1878; geb. 12.3.1878 4 Uhr Morgens; ehelich; Vater Schneidermeister; Taufender Dues? Pf.; Randvermerk: …“. Uneheliche Kinder: „unehelich“, Vater nur wenn genannt.
- Ausschnitt (18. Feld, PFLICHT): „x0 y0 x1 y1“ als Anteile des GANZEN Bildes (0–1, zwei Nachkommastellen); bei diesen Tabellen x 0.00–1.00 und nur den y-Bereich der Zeile, lieber großzügig (±0.02).
- Unsicher: kommagetrennt, z. B. „Vater_NN, Pate2, Monat“
Beispielzeilen (KB028, geprüft):
DAT_KB028-005-03|5|5|26. —|1878-03-26|Wilhelm|m|Wilhelm|Groß Heitfeld|Datteln|Gertrud|Spickerbaum|Stephan Spickerbaum|Dina Remmelmann?||Pate2|Nr. 27/1878; geb. 23.3.1878 6 Uhr Abends; ehelich; Vater Postillion; Taufender Jansen Pfr. (—)|0.00 0.31 1.00 0.36
DAT_KB028-005-04|5|5|31. —|1878-03-31|Hermann|m|Wilhelm|Lettmann|Meckinghoven|Louise|Schulte Meckinghoven|Hermann Lettmann|Anna Maria Cordt||Vater_Stand|Nr. 28/1878; geb. 27.3.1878 11 Uhr Abends; ehelich; Vater Bergmann?; Taufender Jansen Pfr. (—)|0.00 0.37 1.00 0.42
Taufender in KB028 meist „Jansen Pfr.“ (Pfarrer Anton Jansen). Ende jedes Jahrgangs: Abschlussvermerk („Außerdem noch … todtgeboren …“, Unterschrift) → sonstiges. Aufgelegte Zettel (Bild doppelt fotografiert mit Zettel): Zettelinhalt nur in sonstiges, Taufen nicht doppelt erfassen.

Häufiger Stand, der wie „Maler“ aussieht (Kurrent-W mit hohem Anfangsbogen): einheitlich „Weber?“ schreiben und in Unsicher „Vater_Stand“ – wird später gesammelt geprüft. Ebenso das häufige Wort, das wie „Höfner“ oder „Kötter“ aussieht: einheitlich „Höfner?“.

## KB024 (1854–1877)
Gleiche Tabelle, aber ca. 15 Zeilen je Doppelseite, Vater meist „Vorname Nachname“ (Stand darunter). Taufende wechseln (Meyer, Frintrup, v. Rosche, Thenhaven, Niemerg (ab Okt. 1859), Kaplan „Cpl. Natrop“ = Geistlicher, nicht der Ort, u. a.) – Name in Bemerkung („Taufender Frintrup“; „derselbe“ = wie darüber). Sterbevermerke („obiit 3. April 1854“) und Legitimationsvermerke stehen unter dem Taufnamen → Bemerkung. Laufende Nr. je Jahr in Bemerkung „Nr. 31/1854“.
Pakete sind klein (2 Bilder); die Nummerierung schließt an die letzte Zeile der vorigen Paketdatei an.

## Namenshilfe
Häufige Familien im Raum Datteln/Horneburg: Weishaupt, Bomert, Spickerbaum/Spieckerbaum, Schulte, Schlüter, Heitfeld, Westhoff, Kortmann, Möller, Otte, Koppelkamp, Hölken, Meer, Sindern, Beckmann, Aufderheide, Elfert, Behler, Bergforth, Stratmann, Ketteler, Lipperheide, Strathaus, Hasenkamp, Pennekamp, Rombeck, Wieland, Schwalvenberg, Fleitmann, Quinkenstein, Möcklinghoff, Wember, Breuckmann/Brauckmann, Geismann, Schemann, Lobeck, Hülsmann, Lettmann, Rüping, Oberhag gt. Kiwitt, Fimpler (F, nicht L), Nethöfel (N, nicht V), Thenhaven (Taufender), Holtröer/Holdröhr, Pflips/Philips.
Orte/Bauerschaften: Datteln, Meckinghoven, Hagem, Hachhausen, Klostern, Natrop, Pelkum, Bockum, Becklem, Ahsen, Rapen, Horneburg, Henrichenburg, Waltrop, Erkenschwick, Oer, Olfen, Vinnum, Löringhof, Loosheide, Dümmer.

## Ergebnis
Schreibe deine Taufen nach datteln/agenten/<SIG>_<von>-<bis>.txt (erste Zeile Kommentar „# Bilder von–bis“), sonstige Einträge nach datteln/agenten/<SIG>_<von>-<bis>_sonstiges.txt. Schreibe nach JEDEM Bild (anhängen), damit bei Abbruch nichts verloren geht, und hänge danach eine Zeile „<SIG> <Bild> fertig“ (z. B. „KB028 061 fertig“) an datteln/agenten/fortschritt.txt an – auch bei leeren Bildern. Ein Bild gilt erst damit als erledigt. Ist ein Bild schon in fortschritt.txt, überspringen. Steht in deiner Ausgabedatei schon ein Teil eines nicht fertig gemeldeten Bildes, diese Zeilen zuerst löschen und das Bild neu erfassen.
Antwort am Ende (kurz): Anzahl Taufen je Bild, Zeitraum, Besonderheiten (Schreiberwechsel, Lücken, leere Seiten, Nicht-Tauf-Einträge, Register), und die 10 wichtigsten unsicheren Stellen.
