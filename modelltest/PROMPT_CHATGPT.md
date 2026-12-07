# Modelltest: Taufeinträge mit ChatGPT (oder anderen Modellen) lesen

Ziel: abschätzen, wie gut und mit welchem Aufwand ein allgemeines Modell Taufeinträge aus
Horneburger und Dattelner Kirchenbüchern liest, von 1651 bis 1885. Verglichen wird mit
unseren vorhandenen, zum Teil von Jörg geprüften Lesungen (`horneburg/taufen.csv`,
`datteln/taufen_datteln.csv`).

## Automatischer Ablauf (Modell arbeitet selbst im Repository)
ChatGPT mit GitHub-Verbindung (bzw. ein Agent mit Zugriff auf dieses Repository) lädt die Bilder
selbst und schreibt die Antworten ins Repository. Startauftrag zum Einfügen:

```text
Lies im Repository jbehler/Kreis-Recklinghausen-ofb (Branch main) zuerst AGENTS.md und dann modelltest/ANLEITUNG_AGENT.md und führe den Modelltest genau nach dieser Anleitung durch. Öffne keine der dort ausgeschlossenen Dateien mit vorhandenen Lesungen. Beginne mit den ersten zwei Testbildern und berichte danach, bevor du weitermachst.
```

## Ablauf von Hand
1. Bild aus `testbilder.csv` öffnen. Über `Bild_URL` lädst du die ganze Doppelseite als JPG,
   über `Matricula_Link` siehst du sie im Matricula-Viewer.
   Lizenz: Die Bilder stehen unter CC BY-NC-ND (Bistumsarchiv Münster). Der Test ist privat
   und nicht kommerziell. Beim Hochladen gehen die Bilder an OpenAI. Wenn sie nicht für das
   Training verwendet werden sollen, schalte das in den Datenkontrollen von ChatGPT ab.
2. **Für jedes Bild einen neuen Chat** öffnen, damit Ergebnisse früherer Bilder nicht mitlesen.
3. Den Prompt unten einfügen und das Bild anhängen. Gib keine Namen oder anderen Hinweise
   aus unseren Lesungen vor, sonst ist der Test wertlos.
4. Die komplette Antwort in `antworten/<modell>/<Test>.txt` speichern, z. B.
   `antworten/chatgpt/HOR_KB001_1_004.txt`. Du kannst sie mir auch in den Chat kopieren,
   dann speichere ich sie.
5. In `protokoll.csv` eintragen: das Modell (genaue Bezeichnung aus ChatGPT), Minuten bis
   zum fertigen Ergebnis und die Zahl der Nachfragen oder Korrekturbitten. Bewertet wird
   immer die **erste** Antwort. Was Nachfragen bringen, gehört in die Spalte Bemerkung.
6. Auswertung: `python3 modelltest/vergleich.py chatgpt`

Optional als zweiter Durchgang: dasselbe Bild in zwei Hälften hochladen (linke und rechte
Seite). Daran sieht man, ob die Bildgröße die Lesung begrenzt. Antworten dann unter
`antworten/chatgpt_halb/`.

## Prompt (ab hier kopieren)

```text
Du bist Paläograf für deutsche Kirchenbücher des 17. bis 19. Jahrhunderts (Latein und Deutsch, Kurrent und lateinische Schrift). Das Bild zeigt eine Doppelseite aus dem katholischen Taufbuch einer Pfarrei im Vest Recklinghausen (Westfalen), entweder Horneburg St. Maria Magdalena oder Datteln St. Amandus. Je nach Zeit sind die Einträge Fließtext in Latein oder eine deutsche Tabelle.

Aufgabe: Lies JEDEN Taufeintrag auf beiden Seiten, in der Reihenfolge des Buches (erst die linke Seite von oben nach unten, dann die rechte).

Regeln:
1. Nie raten. Unsichere Wörter direkt mit „?“ markieren (z. B. „Schmidt?“), ganz Unleserliches als „?“. Nenne die betroffenen Felder in der Spalte Unsicher.
2. Quellengetreu: Namen genau so schreiben, wie sie dastehen, auch mit lateinischen Endungen (Joannes, Wilhelmus, Maria Elisabetha, „Spörckels“, „condicta“). Nichts übersetzen, nichts normalisieren, nichts „verbessern“. Abkürzungen nur auflösen, wenn sie eindeutig sind, sonst so lassen.
3. Das Jahr steht oft nur einmal über einer Gruppe von Einträgen oder am Seitenkopf. Übernimm es für die folgenden Einträge. Steht nur ein Tag, gilt der Monat des vorigen Eintrags („eodem“, „ut supra“, „—“).
4. Lateinische Datumsangaben: „7bris“ = September, „8bris“ = Oktober, „9bris“ = November, „Xbris“ = Dezember.
5. Datum_ISO ist das Taufdatum als JJJJ-MM-TT, bei unbekanntem Tag JJJJ-MM. Bei Tabellen mit Geburts- und Taufdatum gehört das Taufdatum in Datum_ISO, das Geburtsdatum in Bemerkung („geb. 12.3.1878“).
6. Nur Taufen sind Einträge. Totgeburten oder Nottaufen ohne Namen, Randnotizen, Jahresabschlüsse und andere Texte gehören in einen eigenen Abschnitt „Sonstiges“.
7. Paten mit Vorname und Nachname. Zusätze wie „vidua“, „uxor“, „Jungfrau“ oder „loco …“ (Stellvertretung) kommen in die Bemerkung. Mehr als drei Paten ebenfalls in die Bemerkung.
8. Geschlecht m/w nach dem Vornamen des Kindes, bei Zweifel „?“.
9. Vater_Ort_Hof: Wohnort, Hof oder Bauerschaft, wenn genannt. Stand, Beruf, „ehelich/unehelich“, laufende Nummer, Taufender und Randvermerke (z. B. spätere Heirat oder Tod) gehören in die Bemerkung.

Antwort in zwei Teilen:

TEIL 1 – Wortgetreue Lesung: pro Eintrag ein Absatz, Zeilenumbrüche durch „/“ getrennt, mit „?“ an unsicheren Stellen.

TEIL 2 – Tabelle als ein einziger Codeblock (```csv), Trennzeichen Semikolon, erste Zeile genau dieser Kopf:
Nr;Seite;Datum_Quelle;Datum_ISO;Kind_Vorname;Geschlecht;Vater_Vorname;Vater_Nachname;Vater_Ort_Hof;Mutter_Vorname;Mutter_Nachname;Pate1;Pate2;Pate3;Unsicher;Bemerkung
- Nr = laufende Nummer des Eintrags auf diesem Bild (1, 2, 3 …), Seite = links oder rechts
- Kein Semikolon innerhalb eines Feldes (stattdessen Komma). Leere Felder leer lassen.

Zum Schluss: Anzahl der Taufen, und die fünf unsichersten Stellen mit kurzer Begründung.
```
