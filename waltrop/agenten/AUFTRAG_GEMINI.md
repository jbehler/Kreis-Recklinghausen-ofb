# Auftrag an Gemini: Drittlesung Waltrop KB022_1, mit Fragezeichen

Stand 7.12.2026. Diese Datei liegt auf `main`. Lies sie mit
`git show origin/main:waltrop/agenten/AUFTRAG_GEMINI.md`, ohne `main` in deinen Branch zu mergen.

## Rückmeldung zu deinen Paketen 1 und 2 (Bilder 1–10)

**Gut war:**
- Alle 15 Namensfelder, die Jörg in Paket 2 entschieden hat, hast du richtig gelesen: Köster, Tigges,
  Natermann, Predeck, Pepping, Henning und Vogelsang. Du kanntest diese Korrekturen nicht.
- Die Totgeburten Nr. 62, 63, 66/1855 und die Nottaufe Nr. 12/1855 hast du richtig als Knäbchen gelesen.
- Die Buchübersicht in `ANLEITUNG_TAB.md` und der Vorschlag zu Henrich Rüping in Meckinghoven sind nützlich.

**Was sich ändern muss: Du setzt fast keine Fragezeichen.** In Paket 2 hast du 7 von 550 Feldern mit `?`
markiert, ChatGPT 82, Claude 58. Bei 35 Feldern stimmt deine Lesung mit keiner der beiden anderen überein;
bei 18 davon lesen ChatGPT und Claude gleich und nur du anders, fast immer ohne `?`. Ob du dort recht hast, ist offen. Jörg muss jede dieser Stellen am Original prüfen
und kann deinen Lesungen nicht ansehen, welche du sicher gelesen hast und welche nicht.

Beispiele aus Paket 2, wo du ohne `?` anders gelesen hast als ChatGPT und Claude:

| ID | Feld | du | ChatGPT und Claude |
|---|---|---|---|
| WAL_KB022_1-006-04 | Pate2 | Ferkinghof | Gerkinghof? |
| WAL_KB022_1-006-08 | Vater_NN | Pennemeier | Mennemeier? |
| WAL_KB022_1-007-09 | Vater_NN | Neßmann | Meßmann? |
| WAL_KB022_1-007-10 | Pate2 | Antonia Röher geb. Röttiger | Antonia Röher? geb. Rüttiger? |
| WAL_KB022_1-009-09 | Pate1 | Johann Griehof | Johann Friehof? |
| WAL_KB022_1-010-10 | Pate1 | Bernard Knepper | Bernard Knopper? |

Das heißt nicht, dass du falsch liegst. Aber an solchen Stellen lässt das Bild mehr als eine Lesung zu,
und dann gehört ein `?` dazu.

## Regel für das Fragezeichen

Setze ein `?` an das Wort und trage das Feld in `Unsicher` ein, wenn **einer** dieser Punkte zutrifft:

1. **Anfangsbuchstabe:** Großbuchstaben, die in dieser Hand ähnlich aussehen: F/G, T/F/L/S, N/V, M/N/H/W,
   K/R/H, P/B. Ist der erste Buchstabe nicht eindeutig, bekommt der Name ein `?`.
2. **Ähnliche Kleinbuchstaben:** e/ö/o, u/n, langes s/f, ß/ſs, rr/w, ie/ei, c/e.
3. **Seltene Namen:** Der Name kommt im Buch nur einmal vor oder ist dir unbekannt, und du hast keine
   zweite Stelle in derselben Hand, an der er eindeutig steht.
4. **Zoom:** Du musstest vergrößern oder hin und her vergleichen, um dich zu entscheiden.
5. **Zusammenhang:** Du hast ein Wort ganz oder teilweise aus dem Zusammenhang erschlossen.

**Kein `?`** brauchst du, wenn dasselbe Wortbild in derselben Hand schon eindeutig gelesen ist (z. B. Waltrop,
Schulte, Maria, Taufende) oder wenn Jörg den Namen in `RUECKMELDUNGEN.md` bestätigt hat.

Es gibt keinen Zielwert. Ein `?` zu viel kostet Jörg einen Blick, ein fehlendes `?` kann einen Fehler
unbemerkt in das OFB bringen. Im Zweifel also mit `?`.

## Weitere Punkte zum Format
- **Stellvertretende Paten** („et pro eo …“, „pro qua …“): Sie gehören nicht in Pate3, sondern in die
  Bemerkung („et pro eo Hermann Schevenerdel?“). Pate3 nur für einen echten dritten Paten.
- **Wohnort oder Kirchspiel eines Paten** („in Meckinghoven“, „Kspl. Wattenscheid“) in die Bemerkung, das
  Patenfeld enthält nur den Namen.
- In `ANLEITUNG_TAB.md` nichts als „gesichert“ bezeichnen, was Jörg nicht geprüft hat. Schreibe stattdessen
  „Lesung Gemini, ungeprüft“.

## Nächste Aufgabe: Bilder 11–15 blind lesen

Ziel ist eine dritte, unabhängige Lesung von KB022_1 Bilder 11–15 (1856 Nr. 31–99 mit Jahresabschluss).
ChatGPT und Claude haben diese Bilder schon gelesen. Ihre Abweichungen stehen in
`vergleich_011-015.md`. Deine Lesung hilft Jörg, zu entscheiden, welche Lesung stimmt.

1. Arbeite auf deinem Branch `antigravity/waltrop-kb022-1` weiter, nicht auf `main`.
2. **Blind:** Öffne auf `main` nicht `waltrop/agenten/KB022_1_011-015*.txt`, `vergleich_011-015.md`,
   `waltrop/taufen_waltrop*.csv`, `querverweise.csv` und nicht den Branch `claude/waltrop-zweitlesung-011-015`.
   Erlaubt sind `RUECKMELDUNGEN.md` und diese Datei.
3. Bilder laden: `python3 waltrop/bilder_laden.py KB022_1 11 15`.
4. Format und Arbeitsweise wie bisher: `waltrop/agenten/KB022_1_011-015.txt` und `…_sonstiges.txt`,
   nach jedem Bild speichern und `fortschritt.txt` ergänzen, danach `python3 waltrop/waltrop2csv.py`.
5. Querverweise wie bisher in `querverweise.csv` auf deinem Branch.
6. Committen und pushen: `git push origin antigravity/waltrop-kb022-1`.
7. Bericht an Jörg:
   - Zeit von Beginn bis Push;
   - Tokenverbrauch, falls du ihn siehst;
   - Zahl der Felder mit `?`;
   - die unsichersten Stellen mit Matricula-Link
     (`https://data.matricula-online.eu/de/deutschland/muenster/waltrop-st-peter/KB022_1/?pg=<Bild>`).
