# Anleitung: Datteln St. Amandus KB013, Taufen 1784–1802

188 Bilder, lateinischer Fließtext ohne laufende Nummern, je Bild zwei schmale Seiten. Bild 1 ist der Umschlag, die Taufen beginnen auf Bild 2 im Mai 1784 und schließen an KB012 an. Pakete zu fünf Bildern (Jörg 12/2026, bis Bild 42 waren es drei). Schreiber wechseln, spätere Seiten beim ersten Auftreten neu einlesen.

## Ablauf
1. `python3 -X utf8 erfassung/paket.py datteln KB013` lädt das nächste Paket und erzeugt je Bild sechs Ausschnitte (L1–L3, dann R1–R3). Sie sind nur 684 Pixel breit, zum Lesen auf etwa 1400 Pixel vergrößern und den Kontrast erhöhen.
2. Je Bild `tiles/erfassung/DAT_KB013_<Bild>/lesung.kurz` schreiben, mit `--pruefen` prüfen, am Bild nachsehen, mit `--speichern` übernehmen. Erst danach das nächste Bild.
3. Es gelten [erfassung/README.md](../../erfassung/README.md) und `AGENTS.md`.

## Felder
- Aufbau der Einträge meist: „<Tag> baptizatus/a <Kind> leg(itimus/a) <Vater> et <Mutter>, lev(antibus) <Pate> et <Patin>“. Die Fälle nicht umformen, wenn der Nominativ nicht sicher ist. Sonst wie in KB012: Namen in der Schreibweise des Buches, Vornamen nicht normalisieren.
- `dictus`, `condictus`, `cdta`, `gnt` gehören zum Familiennamen des jeweiligen Feldes.
- `Vater_Ort_Hof` nur füllen, wenn beim Vater ein Ort dasteht. Überschriften wie „in Horneburg“ oder „in Ahsen“ nennen den **Taufort**: Feld leer lassen, in die Bemerkung „Taufort nach der Überschrift „in Horneburg““. Diese Taufen stehen in der Regel auch in Horneburg KB003, dort heißt der Wohnort oft Meckinghoven oder Rapen. Beim Melden die Dattelner ID nennen, nichts verknüpfen und die Dattelner Lesung nicht nach dem Horneburger Buch ändern.
- `KB_Seite`: Zählung oben auf der Seite (z. B. 92a, 93), rechte und linke Seite mit eigenem Kopf.
- Bemerkung: ehelich oder unehelich, Monat oder Jahr „nach Folge“, wenn nicht ausgeschrieben, Stellvertreter (loco), Streichungen, Zusätze, spätere Vermerke, andere Hand, Fortsetzung auf der nächsten Seite.
- Abkürzungen von Joannes so schreiben, wie sie dastehen (Joes, Jois), nicht ausschreiben.
- „###“ am Eintrag kennzeichnet Nachträge außerhalb der Datumsfolge. Reihenfolge des Buches beibehalten und in der Bemerkung vermerken. Zwillinge als zwei Zeilen.
- Jahresabschlüsse („47 Knaben, 47 Mädchen“) unter `!` erfassen und mit dem Bestand vergleichen, Abweichungen melden, nicht ausgleichen.
- Eodem = gleicher Tag. 7bris/8bris/9bris/Xbris = September bis Dezember.
- Durchgedrückte Tinte der Rückseite nicht als Text lesen. Unsicheres mit `?` am Wort und Feldname in `Unsicher`.

## Suchauftrag Sindern
Gesucht ist die Taufe von **Johann Adolph Henrich Sindern**, später Schenkwirth und Ackerer in Horneburg.
- Alter beim Tod am 14.2.1872: 73 Jahre 10 Monate, also geboren um April 1798 ([[HOR_KB008_2-016-03]]).
- Alter bei der Heirat am 2.7.1835: 38 Jahre, also geboren um 1796/97. Vater Johann Wilhelm Sindern, Ackersmann in Meckinghoven ([[HOR_KB006_2-003-06]]). Die Mutter ist nicht genannt.
- Zu erwartende Formen: Joannes/Joes Adolphus Henricus oder nur ein Teil der Vornamen, Sindern, Sinderen, Sinder, Synderen. Besonders gründlich 1796–1799 lesen.
- Jeden Kandidaten melden, auch bei abweichendem Vornamen oder Datum. Nichts verknüpfen, die Entscheidung trifft Jörg.
- Außerdem **alle** Nennungen von Sindern (Kind, Eltern, Paten, Stellvertreter) mit ID, Datum und Rolle melden, besonders weitere Kinder des Johann Wilhelm Sindern.

## Erfassungsabschluss

- Alle 188 Bilder sind erfasst. Der Bestand umfasst 1.555 Taufbelege und 141 sonstige Einträge. Die letzte Taufe ist [[DAT_KB013-188-09]], Maria Wilhelmina Conradina, am 11. Mai 1802. [Matricula, Bild 188](https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB013/?pg=188)
- Die 87 erfassten Taufen von 1800 stimmen mit der Buchsumme überein. Für 1801 nennt der Abschluss 85 Taufen, erfasst sind 84. Ein möglicher Grund ist der gestrichene Eintrag zu Maria Sibilla Gertrudis vom 11. November 1801. [Gestrichener Eintrag](https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB013/?pg=184), [Jahresabschluss 1801](https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB013/?pg=185)
