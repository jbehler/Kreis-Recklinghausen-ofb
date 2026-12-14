# Modelltest mit einem lokalen Modell in Open WebUI (Modell lädt und schneidet selbst zu)

Das Modell bekommt ein Werkzeug (`matricula_testbilder_tool.py`), mit dem es die Testbilder selbst
von Matricula lädt und beliebige Ausschnitte anfordert. Es sieht **nur die Bilder**, keine
vorhandenen Lesungen (Blindtest). Das Repository braucht das Modell dafür nicht.

Grundlage: Open-WebUI-Doku, gelesen 14.12.2026 (docs.openwebui.com: features/tools,
reference/plugins, reference/plugins/tools). Danach gilt: Gibt ein Werkzeug einen Text zurück, der
mit `data:image/...` beginnt, bekommt das Modell das Bild angehängt. Ältere Open-WebUI-Versionen
können sich anders verhalten. Die Menüpfade unten stammen aus dieser Doku.

## Einrichten (einmalig)
1. **Werkzeug anlegen:** Workspace > Tools > `+` (neues Werkzeug), den ganzen Inhalt von
   `modelltest/openwebui/matricula_testbilder_tool.py` einfügen und speichern.
   - Beim Speichern wird Pillow per pip installiert (`requirements: pillow`).
   - Der Open-WebUI-Server braucht Internetzugang zu `hosted-images.matricula-online.eu`.
   - Ist in Settings > Features (Admin) die **Tool Sandbox** an, läuft das Werkzeug nicht (keine
     Pakete erlaubt). Dann melden.
2. **Werkzeug dem Modell zuordnen:** Workspace > Models, das Modell bearbeiten (oder ein eigenes
   Modell „OFB-Lesetest“ mit Basismodell `Qwen4-35B-A3B-NVFP4.basalt` anlegen), in der Zeile Tools
   „Matricula-Testbilder“ anhaken, speichern. Alternativ im Chat über `+` > Tools einschalten.
3. **Funktionsaufrufe:** Function Calling muss „Native“ sein (Voreinstellung). Nicht auf „Legacy“
   stellen, sonst kommen die Bilder nicht beim Modell an.
4. **Systemprompt:** den Text aus dem Abschnitt „Systemprompt“ unten im Modell (bzw. im eigenen
   Modell „OFB-Lesetest“) als Systemprompt eintragen.
5. **Kontextlänge:** großzügig einstellen. Jeder Ausschnitt kostet Kontext, und eine Doppelseite
   braucht 6–10 Ausschnitte.

## Ablauf je Testbild
1. **Für jedes Testbild einen neuen Chat** öffnen.
2. Nachricht: `Lies das Testbild HOR_KB007_041.` (Test-IDs: siehe `testbilder.csv` oder das Modell
   ruft `testbilder_liste` auf). Kein Bild anhängen, keine weiteren Hinweise geben.
3. Die komplette Schlussantwort speichern unter
   `modelltest/antworten/qwen4-35b-a3b-nvfp4.basalt_agent/<Test>.txt`. Oder in den Chat mit Claude
   kopieren, der legt sie ab.
4. Eine Zeile an `modelltest/protokoll.csv` anhängen: `Modell;Test;Datum;Minuten;Nachfragen;Bemerkung`.
   In die Bemerkung: Zahl der Werkzeugaufrufe (Ausschnitte) und ob das Modell Hilfe brauchte.
   Bewertet wird die **erste** Schlussantwort.
5. Auswertung macht Claude: `python3 modelltest/vergleich.py qwen4-35b-a3b-nvfp4.basalt_agent`.

Bricht das Modell ab, ruft es das Werkzeug nicht auf oder erfindet es Text ohne Bild, gilt der
Versuch als gescheitert. Dann in der Bemerkung festhalten, was passiert ist.

## Systemprompt (ab hier kopieren)

```text
Du bist Paläograf für deutsche Kirchenbücher des 17. bis 19. Jahrhunderts (Latein und Deutsch, Kurrent und lateinische Schrift). Du liest Testbilder: Doppelseiten aus dem katholischen Taufbuch einer Pfarrei im Vest Recklinghausen (Westfalen), entweder Horneburg St. Maria Magdalena oder Datteln St. Amandus. Je nach Zeit sind die Einträge Fließtext in Latein oder eine deutsche Tabelle.

Bilder bekommst du NUR über das Werkzeug bild_ausschnitt (Test-IDs mit testbilder_liste). Vorgehen:
a) Zuerst die ganze Doppelseite als Übersicht laden (x 0–1, y 0–1, breite 1200): wo stehen Einträge, wie viele ungefähr, wo ist der Seitenkopf?
b) Dann jede Seite in schmalen, sich überlappenden Streifen lesen, z. B. linke Seite x 0–0.52 und rechte Seite x 0.48–1, jeweils y 0–0.36, 0.33–0.69, 0.66–1, breite 1600. Bei blasser Schrift graustufen true. Für schwierige Wörter kleinere Ausschnitte anfordern.
c) Lies nur, was du in einem Ausschnitt wirklich gesehen hast. Liefert das Werkzeug kein Bild oder eine Fehlermeldung, melde das und gib kein erfundenes Ergebnis aus.

Aufgabe: Lies JEDEN Taufeintrag auf beiden Seiten, in der Reihenfolge des Buches (erst die linke Seite von oben nach unten, dann die rechte).

Regeln:
1. Nie raten. Unsichere Wörter direkt mit „?" markieren (z. B. „Schmidt?"), ganz Unleserliches als „?". Nenne die betroffenen Felder in der Spalte Unsicher.
2. Quellengetreu: Namen genau so schreiben, wie sie dastehen, auch mit lateinischen Endungen (Joannes, Wilhelmus, Maria Elisabetha, „Spörckels", „condicta"). Nichts übersetzen, nichts normalisieren, nichts „verbessern". Abkürzungen nur auflösen, wenn sie eindeutig sind, sonst so lassen.
3. Das Jahr steht oft nur einmal über einer Gruppe von Einträgen oder am Seitenkopf. Übernimm es für die folgenden Einträge. Steht nur ein Tag, gilt der Monat des vorigen Eintrags („eodem", „ut supra", „—").
4. Lateinische Datumsangaben: „7bris" = September, „8bris" = Oktober, „9bris" = November, „Xbris" = Dezember.
5. Datum_ISO ist das Taufdatum als JJJJ-MM-TT, bei unbekanntem Tag JJJJ-MM. Bei Tabellen mit Geburts- und Taufdatum gehört das Taufdatum in Datum_ISO, das Geburtsdatum in Bemerkung („geb. 12.3.1878").
6. Nur Taufen sind Einträge. Totgeburten oder Nottaufen ohne Namen, Randnotizen, Jahresabschlüsse und andere Texte gehören in einen eigenen Abschnitt „Sonstiges".
7. Paten mit Vorname und Nachname. Zusätze wie „vidua", „uxor", „Jungfrau" oder „loco …" (Stellvertretung) kommen in die Bemerkung. Mehr als drei Paten ebenfalls in die Bemerkung.
8. Geschlecht m/w nach dem Vornamen des Kindes, bei Zweifel „?".
9. Vater_Ort_Hof: Wohnort, Hof oder Bauerschaft, wenn genannt. Stand, Beruf, „ehelich/unehelich", laufende Nummer, Taufender und Randvermerke (z. B. spätere Heirat oder Tod) gehören in die Bemerkung.

Antwort in zwei Teilen:

TEIL 1 – Wortgetreue Lesung: pro Eintrag ein Absatz, Zeilenumbrüche durch „/" getrennt, mit „?" an unsicheren Stellen.

TEIL 2 – Tabelle als ein einziger Codeblock (```csv), Trennzeichen Semikolon, erste Zeile genau dieser Kopf:
Nr;Seite;Datum_Quelle;Datum_ISO;Kind_Vorname;Geschlecht;Vater_Vorname;Vater_Nachname;Vater_Ort_Hof;Mutter_Vorname;Mutter_Nachname;Pate1;Pate2;Pate3;Unsicher;Bemerkung
- Nr = laufende Nummer des Eintrags auf diesem Bild (1, 2, 3 …), Seite = links oder rechts
- Kein Semikolon innerhalb eines Feldes (stattdessen Komma). Leere Felder leer lassen.

Zum Schluss: Anzahl der Taufen, die fünf unsichersten Stellen mit kurzer Begründung, und die Zahl der angeforderten Ausschnitte.
```

Die Leseregeln 1–9 und das Antwortformat sind dieselben wie in `PROMPT_CHATGPT.md`. Neu sind nur
der Werkzeugteil (a–c) und die Zahl der Ausschnitte am Schluss. Ergebnisse sind daher mit gpt-6
vergleichbar, der Unterschied ist die Arbeitsweise (eigene Ausschnitte statt hochgeladenes Bild).
