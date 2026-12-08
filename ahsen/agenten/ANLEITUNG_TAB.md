# Anleitung: Tabellarische Taufbücher Ahsen St. Marien

Quelle: kath. Pfarrei St. Marien, Ahsen (Vest Recklinghausen), Matricula (Bistumsarchiv Münster, Bilder CC BY-NC-ND – nicht ins Repository).
Matricula-Pfarrei: `ahsen-st-marien`. Bücherliste: ahsen/buecher.csv (25 Bände). Bildlisten: ahsen/scans/<SIG>/index.csv (alle Bücher, ohne Bilder).
Scans paketweise laden mit `python3 ahsen/bilder_laden.py KB015 1 5` (erstes Paket).
Dateiname: ahsen/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN im Matricula-Link).

Grundlage sind die Datteln-Anleitung (datteln/agenten/ANLEITUNG_TAB.md) und die Waltrop-Anleitung
(waltrop/agenten/ANLEITUNG_TAB.md, gleicher Vordruck). Ausschnitte, „nie raten“, Fragezeichen, sonstiges-Datei,
Schreiben nach jedem Bild und fortschritt.txt gelten genauso. Hier nur, was für Ahsen anders ist.

## Reihenfolge (mit Jörg abgestimmt 12/2026)
KB015 (Taufen 1860–1901, 102 Bilder), dann rückwärts: KB012 (1846–1859, 54), KB009 (1833–1845, 52),
KB005_1 (1796–1842, 294, Mischbuch), KB004 (1784–1833, 121), KB003 (1779–1828, 113), KB001 (1715–1781, 112).
KB003, KB004 und KB005_1 überschneiden sich zeitlich. Wie sie zusammenhängen (Original, Duplikat oder
Abschrift), ist noch nicht geprüft; das klären wir, bevor diese Bücher an der Reihe sind.

## KB015 Taufen 1860–1901
Stichprobe von Claude: Bilder 1, 3, 50 und 102. Alles Weitere ist ungeprüft und beim Lesen zu ergänzen.
- Bild 1: Archivdeckblatt („Ahsen, Kirchenbuch nr. 15, 99 Blätter, Taufen 1860–1901“, datiert 13.7.39, Dr. Börsting). Bild 2 (`T_000a`, Lesung Gemini, ungeprüft): linke Seite leer, rechte Seite Titelblatt „Verzeichniß der Gebornen und Getauften in der Pfarre Ahsen anfangend vom Jahre 1860 u. endigend mit 1901 … der Pfarrer zu Ahsen Niewöhner.“ Ab Bild 3 (Label T_001 = Blatt 1) beginnen die Taufen 1860. Bild 51 trägt das Label T_048a, ist also ein eingeschobenes Blatt.
  [Deckblatt](https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/KB015/?pg=1) ·
  [Bild 3](https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/KB015/?pg=3)
- Gedruckter Vordruck „Geborne und Getaufte im Jahre …“ über beide Seiten. Das Jahr ist in Worten und
  Ziffern eingetragen. Blattzahl oben links und rechts (Bild 3 = 1, Bild 50 = 48).
- Etwa 14–17 Einträge je Doppelseite, jeder Eintrag über zwei Zeilen.
- Spaltenköpfe wie Waltrop KB022_1. Links: „No“, „Tauf-Name des Kindes“, „Tag und Stunde der Geburt in
  Buchstaben und Ziffern“, „Ob es ehelich oder unehelich“, „Vor- und Zunamen des Vaters, auch Stand
  desselben“. Rechts: „Vor- und Zunamen der Mutter“, „Wohnort der Eltern“, „Tag der Taufe und Name des
  Pfarrers, der es getauft“, „Namen der Taufpathen“.
- Laufende Nummer je Jahr (1860: Nr. 1–29 mit Jahresabschluss auf Bild 4; 1861: Nr. 1–14 auf Bild 5). „wie oben“ oder „dito“ bei Vater, Mutter und Wohnort
  (Zwillinge, z. B. Bild 5 Nr. 13, Bild 50 Nr. 21) bedeutet: die Angaben des vorigen Eintrags übernehmen und in die
  Bemerkung „Eltern wie oben (Zwilling?)“ schreiben. Zwilling nur, wenn das Geburtsdatum gleich ist.
- Taufender 1860/61 (Lesung Gemini, ungeprüft): durchgehend `Niewöhner` (mit `w`, Unterschrift auf Bild 2 und 4: `Niewöhner, Pfarrer`).
- Wohnorte in Paket 1 (Lesung Gemini, ungeprüft): ausschließlich `Ahsen` und `Leven` (Bauerschaft).
- Häufige Stände in Paket 1 (Lesung Gemini, ungeprüft): `Tagelöhner`/`Taglöhner`, `Zimmermann`, `Schiffer`, `Schreiner`, `Wirth`, `Schmied`/`Schmiedemeister`, `Leinweber`, `Holzschuhmacher`, `Holzhändler`, `Colon`, `Schuster`.
- Besonderheit der Hand Niewöhner (Lesung Gemini, ungeprüft): Paten-Einträge laufen am rechten Seitenrand öfter knapp bis an oder über die Randlinie; im Zweifel am Rand abgeschnittene Wortenden mit `…?` kennzeichnen. Uneheliche Kinder tragen in der Vaterspalte `Pater ignotus`.
- Bild 102 (1901): kein Vordruck mehr, sondern handliniert mit den gleichen Spalten. Am Rand stehen
  spätere Heiratsvermerke („getraut mit … am … in …“). Sie kommen vollständig in die Bemerkung, und für
  jeden Ort außerhalb Ahsens kommt eine Zeile in `querverweise.csv`.
- Randvermerke links neben dem Taufnamen (z. B. Bild 50 Nr. 23 „…Protokoll“, Nr. 30 „u. Josef Weber … getraut
  …“) vollständig in die Bemerkung.
- Schutzfrist: Matricula zeigt Teile des Buches nicht. Fehlt ein Bild oder ist es geschwärzt, kommt eine Zeile
  in die sonstiges-Datei und dann geht es weiter.

## Ausgabeformat
Wie Datteln und Waltrop (Pipe-getrennt, 18 Felder), kein `|` im Feldtext; in `querverweise.csv` kein Semikolon im Text, Prüfung `python3 pruefe_querverweise.py`):
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- ID = AHS_<SIG>-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. AHS_KB015-003-01 (Ortskürzel AHS_).
- Felder und Bemerkung wie in Datteln und Waltrop: Datum_Quelle = Taufdatum wie geschrieben, Datum_ISO = Taufdatum.
  Bemerkung in dieser Reihenfolge: „Nr. 1/1860; geb. 8.1.1860 Morgens 4 Uhr; ehelich; Vater Zimmermann; Taufender Nievöhner Pfr.; Randvermerk: …“.
  Vater_Ort_Hof = Wohnort der Eltern. Uneheliche Kinder: „unehelich“, Vater nur, wenn er genannt ist.
- Ausschnitt (18. Feld, Pflicht): „x0 y0 x1 y1“ als Anteile des ganzen Bildes, x 0.00–1.00, y-Bereich beider Zeilen des Eintrags (±0.02).
- Beispiel (Aufbau, die Namen sind Platzhalter, keine Lesung):
  `AHS_KB015-003-01|3|1|Januar 11ten|1860-01-11|<Kind>|w|<Vater_VN>|<Vater_NN>|Ahsen|<Mutter_VN>|<Mutter_NN>|<Pate1>|<Pate2>|||Nr. 1/1860; geb. …; ehelich; Vater …; Taufender Nievöhner Pfr.|0.00 0.17 1.00 0.25`
- Datei: ahsen/agenten/<SIG>_<von>-<bis>.txt und …_sonstiges.txt; nach jedem Bild „<SIG> <Bild> fertig“ an
  ahsen/agenten/fortschritt.txt anhängen. Danach `python3 ahsen/ahsen2csv.py`.
