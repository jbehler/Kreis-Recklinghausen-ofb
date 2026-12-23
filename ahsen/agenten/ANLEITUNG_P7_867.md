# Ahsen P 7 Nr. 867, Sterbefälle 1828–1832

Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 7 Nr. 867, Kirchenbuchduplikat (CC BY-SA 4.0), Signatur hier `P7_867`. Ergänzt `AGENTS.md` und `erfassung/README.md`. Mit Jörg vereinbart 12/2026: nur die Lücke zwischen KB008 (letzter Eintrag 30.6.1828) und KB011 (ab 2.1.1833), Bereiche in `sterbefaelle/teilerfassung.csv`. Bildübersicht nur an verkleinerten Bildern gesichtet, beim Lesen berichtigen.

## Aufbau

| Jahr | Bilder | Bemerkung |
|---|---|---|
| 1828 | 104 rechts, 105 | Nr. 1–15, Nr. 13–15 auf Bild 105 rechts, Abschluss von Pastor Schumacher |
| 1829 | 110 rechts, 111 links | Nr. 1–12 |
| 1830 | 117 rechts, 118 | Nr. 1–15 ohne Nr. 7, ab Nr. 14 auf Bild 118 rechts („Fortsetzung“) |
| 1830 | 113 rechts | eigene Liste September bis Dezember für das Gericht, kein Register |
| 1831 | 127 (Titel), 128–130 | Nr. 1–19, Tabelle über beide Seiten, Abschrift von 1853 |
| 1832 | 137 (Titel), 138, 140 | Nr. 1–12, Tabelle über beide Seiten, 139 leer |
| 1832 | 141 rechts | Totenschein des Soldaten Ernst Echterhof aus Bensberg |

- 1828–1830: Rechts stehen Nr., Name, Stand und Alter, die übrigen Spalten (Hinterbliebene, Todestag, Stunde, Krankheit, Pastor, Begräbnis, Kirchhof) auf dem **nächsten Bild links**. Beide Hälften über die laufende Nummer verbinden, nicht über die Zeilenhöhe.
- Jeder Eintrag bekommt die ID des Bildes, auf dem der Name steht. Der Ausschnitt gilt für dieses Bild, die Lage der Fortsetzung kommt in die Bemerkung („Fortsetzung Bild 105 links, y 0.18–0.24“). Auf dem Folgebild eine `!`-Zeile „Fortsetzung“ mit den IDs.
- Taufen und Heiraten auf den anderen Seitenhälften nicht erfassen, nur eine `!`-Zeile „Nicht erfasst“ mit Art und Jahr.
- Titelblätter, Abschlüsse und Leerseiten als `!`-Zeilen. Abschlusszahlen mit den Einträgen vergleichen.
- Bild 113: je Verstorbenem eine `!`-Zeile „Todtenliste“ mit allen Angaben und der ID des Registereintrags 1830, falls vorhanden. Ist Bild 117 noch nicht erfasst, die Registernummer nennen, aber als „Register 1830 Nr. 12“ und nie als „Nr. 12/1830“ (sonst schlägt die Nummernprüfung bei Bild 117 an).
- Bild 141: eine `!`-Zeile „Totenschein“ mit vollem Wortlaut und Datum. Zusätzlich eigener Sterbefall `AHS_P7_867-141-01` (Jörg 12/2026).

## Felder
- Bemerkung beginnt mit „Nr. 1/1828“ (laufende Nummer des Registers), danach Uhrzeit, Hinterbliebene, Kirchhof, Weiteres.
- Datum_Quelle „Tod …; Begr. …“ in Buchform. Krankheit wörtlich in Todesursache, ob ein Arzt gebraucht wurde in die Bemerkung.
- Totgeburten, namenlose Kinder, unsichere Tage: Regeln wie `ANLEITUNG_KB008.md`.

## Verhältnis zu KB008
Die Einträge vom Januar bis Juni 1828 stehen auch in KB008 (`AHS_KB008-061-04` bis `-062-06`, 9 Einträge). Sie werden voll erfasst und als Zweitbeleg geführt, Haupteintrag bleibt KB008 (Jörg 12/2026). Nur eintragen, was in P 7 steht. KB008 nicht ändern, Abweichungen mit beiden IDs melden. `ahsen/sterbefaelle_ahsen_dubletten.csv` pflegt die auftraggebende Session.

## Lesen
Als Gegenprobe für Namen `ahsen/taufen_ahsen.csv` und `ahsen/heiraten_ahsen.csv` derselben Jahre nutzen, abweichende Schreibweisen nicht übernehmen.

## Ergänzungen aus den Bildern 104–111
- 1828/1829 schreibt durchgehend Pastor Franz Schumacher, deutsche und lateinische Schrift gemischt. W sieht wie „Sv“ aus (Witwe, Wenning), M am Wortanfang wie „ch“ (May, Merz), k und ck haben eine Unterlänge mit Schleife (Böcker, Bilke), r und d am Wortende enden in großen Bögen.
- Abkürzungen: f. S. / S. = Franz Schumacher, A. = Kirchhof Ahsen, major:/minorennen = voll-/minderjährige Kinder, Xtoph = Christoph, losledig = ledig, j. m. t. = Jahre, Monate, Tage.
- Alter in drei Spalten, ein Strich heißt keine Angabe. Stunden und Minuten stehen in der Spalte Tage.
- Der Name läuft oft in die Spalte Stand über („Tochter des | Zimmermann …“), beide zusammen lesen. Bei Kindern steht der Familienname oft nur beim Vater.
- In der Spalte der Hinterbliebenen stehen auch „Ein Kind“, „Losledig“, „Losledige Tochter“: in die Bemerkung.
- Keine Spalten für Arzt und Sakramente. Die Abschlüsse 1828 und 1829 nennen keine Zahlen.
- KB_Seite bleibt leer.

## Ergänzungen aus den Bildern 113–118
- 1830 hat 14 Einträge bei höchster Nr. 15: Nr. 7 ist gestrichen. Gestrichene Nummern als `!`-Zeile „Gestrichen“, speichern mit `--luecke`.
- Vornamen auf beiden Hälften vergleichen (Joseph / Adolph Joseph), Abweichung in die Bemerkung.
- In `!`-Zeilen kein Fragezeichen in der Bemerkung, auch nicht als Zitat, sonst verlangt die Prüfung einen Eintrag unter Unsicher.
- Großes F mit Querstrich und weitem Bogen (Fadum, Franciscus), ck am Wortende als c und K mit langer Unterlänge.

## Ergänzungen aus den Bildern 127–130
- 1831 ist eine Abschrift, beglaubigt am 6.4.1853 von Pfarrer Niewöhner. Namen und Daten sind weniger verlässlich als in den gleichzeitigen Listen 1828–1830.
- Diese Hand: o und ö sehen aus wie u und ü (Pohlschröder, Honacker, König), c vor k mit Häkchen (Breuckman), „ am Zeilenende ist ein Trennstrich.
- Arzt in der Bemerkung als „Arzt: Ja“ oder „Arzt: Nein“ wie bei KB011.
- Kind ohne Elternangabe: NN leer, Feld unter Unsicher, mögliche Taufe nur melden.
- Begräbnis laut Buch vor dem Tod (129-01): Datum wie im Buch, Feld unter Unsicher, Grund in die Bemerkung.

## Ergänzungen aus den Bildern 137–141
- 1832 hat eine andere Hand als 1831, abgeschlossen vom Küster F. Bilke zum 31.12.1832 und bestätigt vom Pfarrverwalter van de Pavert, ohne späteres Datum.
- r am Wortende sieht wie n aus (Peter, Schlüter, Thier), F mit Querstrich, T ohne.
- Die Spalte der Hinterbliebenen nennt bei Ledigen und Kindern die Eltern, auch verstorbene: ins Feld Eltern.
- „Ehefrau“ steht auch bei Witwen: Wortlaut lassen, „demnach Witwe“ in die Bemerkung.
