# Anleitung: Tabellarische Taufbücher Waltrop St. Peter

Quelle: kath. Pfarrei St. Peter, Waltrop (Vest Recklinghausen), Matricula (Bistumsarchiv Münster, Bilder CC BY-NC-ND – nicht ins Repository).
Bücherliste: waltrop/buecher.csv. Bildlisten: waltrop/scans/<SIG>/index.csv (alle Bücher, ohne Bilder).
Scans paketweise laden mit `python3 waltrop/bilder_laden.py KB022_1 1 5` (erstes Paket).
Dateiname: waltrop/scans/<SIG>/<SIG>_<NNN>_<Label>.jpg (NNN = Bildnummer = ?pg=NNN im Matricula-Link).

Grundlage ist die Datteln-Anleitung (datteln/agenten/ANLEITUNG_TAB.md): Ausschnitte, „nie raten“, Fragezeichen, sonstiges-Datei, Schreiben nach jedem Bild und fortschritt.txt gelten genauso. Hier nur die Abweichungen.

## KB022_1 Taufen 1855–1874 (Matricula: „Mischbuch“)
- Bild 1 ist das Archivdeckblatt. Es nennt Taufen 1855–1874 und Trauungen 1881–1883 in Rhade. Die Bildfolge KB022_1 enthält ab Bild 2 den Taufteil, bis zum Abschluss 1874 auf Bild 148. Grundlage ist die Stichprobe der Bilder 2, 5, 10, 20, …, 140 und 148 sowie die Bildliste. Die Trauungen sind bei Matricula separat als KB022_2 (Bilder 1–5), das Taufregister als KB022_1_RT (Bilder 1–8) abgelegt. Das Deckblatt nennt keine Firmungen oder Toten. [Deckblatt](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=1) · [Ende des Taufteils](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=148) · [Trauungen](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_2/) · [Taufregister](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1_RT/)
- Vordruck „Geborne und Getaufte im Jahre …“ über beide Seiten, ca. 15 Zeilen je Doppelseite, Seitenzahl oben links (Bild 62 = S. 109, Bild 64 = S. 113).
- Spaltenköpfe links: „Nro.“, „Tauf-Name des Kindes“, „Tag und Stunde der Geburt in Buchstaben und Ziffern“, „Ob es ehelich oder unehelich“, „Vor- und Zunamen des Vaters, auch Stand desselben“.
- Spaltenköpfe rechts: „Vor- und Zunamen der Mutter“, „Wohnort der Eltern“, „Tag der Taufe und Name des Pfarrers, der es getauft“, „Namen der Taufpathen“.
- Laufende Nummer je Jahr (1862: Nr. 85–99 auf Bild 62). Nottaufen/Totgeburten ohne Namen (sinngemäß „ein nach der Nottaufe gestorbenes Mädchen“, ohne Taufdatum, Schrägstrich) → sonstiges mit „Nr. x/Jahr“, für die Lückenprüfung mitzählen.
- Sterbevermerke unter dem Taufnamen („+ 9.10.32“) → Bemerkung.
- Auf Bild 2 stehen `Lorenz Pfarrer`, `Genderich? Capellan` und `Drecker vic. B.M.V.`. Bei der Lesung des Kaplans die Buchstabenfolge am jeweiligen Original prüfen.
- Im ersten Paket stehen unter anderem `Waltrop`, `Holthausen`, `Oberwiese`, `Leveringhausen`, `Lippe`, `Brockenscheid` und `Elmenhorst` (teils mit `Bezirk Lünen`). Die jeweiligen Schreibweisen und Herkunftszusätze aus der Quelle übernehmen. [Matricula, Bild 2](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=2) · [Bild 5](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=5)

## KB026 Taufen 1874–1905
- Bild 1 ist das Archivdeckblatt. Das Titelblatt auf Bild 2 nennt den Zeitraum vom 1. Oktober 1874 bis zum 30. August 1905. Die Taufen beginnen auf Bild 3 (Seiten 1–2) mit Nr. 83/1874. KB022_1 endet mit Nr. 82/1874. Für den Jahrgang 1874 beide Bücher gemeinsam auf Lücken prüfen. [Titelblatt](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB026/?pg=2) · [Erste Taufen](https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB026/?pg=3)
- Gleicher Vordruck wie KB022_1. Die handschriftliche linke Seitenzahl ist für `KB_Seite` maßgeblich. Auf den ersten Doppelseiten stehen bis zu 13 Zeilen.
- Taufende auf Bildern 3–5: Vicar Drecker, Pfarrcaplan Koch und Pfarrer Lorenz. `Ders.` verweist auf den zuletzt ausdrücklich genannten Geistlichen. Wohnorte stehen teils abgekürzt (z. B. `Holth.`, `Lever.`, `Elmenh.`).

## Ausgabeformat
Wie Datteln (Pipe-getrennt, 18 Felder), kein `|` im Feldtext; in `querverweise.csv` kein Semikolon im Text, Prüfung `python3 pruefe_querverweise.py`):
ID|Bild|KB_Seite|Datum_Quelle|Datum_ISO|Kind|Geschl|Vater_VN|Vater_NN|Vater_Ort_Hof|Mutter_VN|Mutter_NN|Pate1|Pate2|Pate3|Unsicher|Bemerkung|Ausschnitt
- ID = WAL_<SIG>-<Bild dreistellig>-<laufende Nr. zweistellig im Bild>, z. B. WAL_KB022_1-062-11 (Ortskürzel WAL_, festgelegt von Jörg 12/2026; Datteln DAT_, Horneburg HOR_).
- Datei: waltrop/agenten/<SIG>_<von>-<bis>.txt und …_sonstiges.txt; nach jedem Bild „<SIG> <Bild> fertig“ an waltrop/agenten/fortschritt.txt anhängen.

## Schon bekannte Einträge
waltrop/bekannte_eintraege.csv: Einträge, die aus Horneburg schon zitiert werden. Bei der Erfassung gegenprüfen und Treffer nach `AUFTRAG_CHATGPT.md` in `querverweise.csv` festhalten.
