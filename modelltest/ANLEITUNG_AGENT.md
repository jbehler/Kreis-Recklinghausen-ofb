# Modelltest: Anleitung für ein Modell, das selbst im Repository arbeitet

Diese Anleitung ist für ChatGPT (oder ein anderes Modell) mit Zugriff auf dieses Repository.
Die Bilder lädst du selbst. Die Leseregeln stehen in `PROMPT_CHATGPT.md`, Abschnitt „Prompt“.
Sie gelten unverändert.

## Wichtig: blind lesen
Der Test misst, wie gut du die Bilder **ohne Vorwissen** liest. Öffne deshalb vor und während
des Tests **keine** Dateien mit vorhandenen Lesungen:
- `horneburg/taufen.csv`, `horneburg/agenten/`, `horneburg/erfassung_*.txt`
- `datteln/taufen_datteln.csv`, `datteln/agenten/` (außer `ANLEITUNG_TAB.md`)
- alle `ofb_*`-, `verknuepf*`- und `wikitree_*`-Dateien
- `modelltest/vergleich.py` und `modelltest/ergebnis_*.csv`

Erlaubt sind `AGENTS.md`, `modelltest/PROMPT_CHATGPT.md`, `modelltest/testbilder.csv`,
dieses Dokument und `modelltest/bilder_laden.py`. Wenn du doch eine Lesung gesehen hast,
vermerke das im Protokoll.

## Ablauf
1. Bilder laden:
   `python3 modelltest/bilder_laden.py`
   Das Skript legt sie unter `modelltest/bilder/<Test>.jpg` ab.
   - Die Bilder sind groß (die Tabellenbücher über 3000 px breit). Wenn du sie nicht in voller
     Auflösung ansehen kannst, nimm `--halb` dazu: dann gibt es zusätzlich die linke und die
     rechte Seite einzeln. Für schwierige Wörter darfst du eigene Ausschnitte erzeugen.
   - Ist ein Bild nicht abrufbar (Netzwerk, Sperre), melde das. Rate keinesfalls ein Ergebnis.
   - Bilder nicht einchecken (Lizenz CC BY-NC-ND; `*.jpg` steht in `.gitignore`).
2. Für jedes Testbild aus `modelltest/testbilder.csv` die Aufgabe aus dem Prompt in
   `PROMPT_CHATGPT.md` ausführen: Teil 1 wortgetreue Lesung, Teil 2 CSV-Block mit genau dem
   vorgegebenen Kopf, dazu die Anzahl der Taufen und die fünf unsichersten Stellen.
3. Antwort je Bild speichern unter `modelltest/antworten/<modell>/<Test>.txt`, z. B.
   `modelltest/antworten/chatgpt_agent/HOR_KB001_1_004.txt`. Als `<modell>` die genaue
   Modellbezeichnung in Kleinbuchstaben ohne Leerzeichen verwenden.
4. Nach jedem Bild eine Zeile an `modelltest/protokoll.csv` anhängen:
   `Modell;Test;Datum;Minuten;Nachfragen;Bemerkung`. Minuten = Bearbeitungszeit für dieses
   Bild, Nachfragen = 0. In die Bemerkung gehört, ob du ganze Seiten, Hälften oder eigene
   Ausschnitte gelesen hast.
5. Arbeite die Bilder nacheinander ab, nicht parallel, und speichere nach jedem Bild.
6. Zum Schluss committen: nur `modelltest/antworten/<modell>/` und `modelltest/protokoll.csv`.
   Kurz berichten: welche Bilder fertig sind, welche nicht abrufbar waren, und deine eigene
   Einschätzung der schwierigsten Bilder.

Die Auswertung macht danach Jörg bzw. Claude mit
`python3 modelltest/vergleich.py <modell>`. Du führst sie nicht selbst aus, sonst siehst du
die Referenz.
