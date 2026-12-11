# Auftrag an Gemini: Taufbücher Ahsen St. Marien erfassen

Stand 7.12.2026. Diese Datei liegt auf `main`.

Lies zuerst diese Dateien:
1. `AGENTS.md`
2. diese Datei
3. `ahsen/agenten/ANLEITUNG_TAB.md` (Ahsen, KB015)
4. `waltrop/agenten/ANLEITUNG_TAB.md` und `datteln/agenten/ANLEITUNG_TAB.md` (Grundanleitung: Ausschnitte, Format, Beispiele)
5. **Vor jedem Paket** `ahsen/agenten/RUECKMELDUNGEN.md`: Dort stehen Jörgs Korrekturen zu deinen Ahsener Paketen.

Anders als in Waltrop bist du hier die **Erstlesung**. Es gibt keine Lesung von ChatGPT oder Claude, mit der
Jörg vergleichen kann. Deine Fragezeichen sind deshalb das Einzige, woran er sieht, welche Stellen er am
Original prüfen muss.

## Was zu tun ist
Die Taufbücher von Ahsen St. Marien (Matricula `ahsen-st-marien`), in dieser Reihenfolge (mit Jörg abgestimmt):
1. **KB015** Taufen 1860–1901 (102 Bilder)
2. danach rückwärts: KB012 (1846–1859), KB009 (1833–1845), KB005_1, KB004, KB003, KB001

Heiraten und Sterbefälle gehören **nicht** zu diesem Auftrag.

## Arbeitsweise
1. Arbeite auf dem Branch **`antigravity/ahsen-kb015`**, der von `main` abzweigt. Nach jedem Paket wird gepusht;
   Claude oder Jörg prüfen und mergen nach `main`.
2. `python3 ahsen/status.py` zeigt den Stand und das nächste offene Bild.
3. Bilder laden, immer nur die des aktuellen Pakets: `python3 ahsen/bilder_laden.py KB015 1 5`.
   Bilder **nie einchecken** (CC BY-NC-ND, `*.jpg` steht in `.gitignore`).
4. **Pakete zu 5 Bildern**, nacheinander. Ausschnitte mit `horneburg/tile.py` wie in der Datteln-Anleitung
   (je Doppelseite links und rechts mit gleichen y-Bereichen, für schwierige Wörter enger und breiter).
5. Ausgabe: `ahsen/agenten/<SIG>_<von>-<bis>.txt` (18 Felder, Pipe-getrennt, kein `|` im Feldtext) und `…_sonstiges.txt`.
   IDs `AHS_<SIG>-<Bild dreistellig>-<Nr. zweistellig>`, z. B. `AHS_KB015-003-01`.
6. **Nach jedem Bild** die Datei speichern und `KB015 <Bild> fertig` an `ahsen/agenten/fortschritt.txt` anhängen.
7. Nach jedem Paket `python3 ahsen/ahsen2csv.py`. Das Skript prüft Feldanzahl und doppelte IDs. Kontrolle:
   Die laufenden Nummern sind je Jahrgang lückenlos. Nottaufen und Totgeburten ohne Namen stehen in sonstiges
   mit „Nr. x/Jahr“ und zählen mit.
8. Beim ersten Paket ergänzt du `ahsen/agenten/ANLEITUNG_TAB.md`, was die Stichprobe nicht zeigt: was auf Bild 2
   steht, die Taufenden, häufige Wohnorte und Stände. Schreibe dazu „Lesung Gemini, ungeprüft“, nichts „gesichert“.

## Regel für das Fragezeichen (aus Waltrop übernommen)
Setze ein `?` an das Wort und trage das Feld in `Unsicher` ein, wenn **einer** dieser Punkte zutrifft:
1. **Anfangsbuchstabe:** Großbuchstaben, die sich ähneln: F/G, T/F/L/S, N/V, M/N/H/W, K/R/H, P/B, Th/M.
   Ist der erste Buchstabe nicht eindeutig, bekommt der Name ein `?`.
2. **Ähnliche Kleinbuchstaben:** e/ö/o, u/n, langes s/f, ß (ſʒ)/ſs, rr/w, ie/ei, c/e.
3. **Seltener Name:** Er kommt im Buch nur einmal vor, und du hast keine zweite, eindeutige Stelle in derselben Hand.
4. **Zoom:** Du musstest vergrößern oder hin und her vergleichen, um dich zu entscheiden.
5. **Zusammenhang:** Du hast ein Wort ganz oder teilweise erschlossen, auch einen Verwaltungsbegriff, der
   historisch passen würde.

**Kein `?`** brauchst du, wenn dasselbe Wortbild in derselben Hand schon eindeutig gelesen ist (Ahsen, Leven,
Maria, der Name des Pfarrers) oder Jörg den Namen in `RUECKMELDUNGEN.md` bestätigt hat.

In Waltrop hast du in Paket 3 mit dieser Regel sehr viele `?` gesetzt (124 Felder). Das ist besser als zu wenige.
Achte trotzdem auf Punkt „Kein `?`“: Ein Name, den du auf derselben Seite schon dreimal klar gelesen hast,
braucht beim vierten Mal kein `?`.

## Was wir in Waltrop gelernt haben
- **Gleiches Wortbild in derselben Hand = gleiche Lesung.** Vergleiche ein unsicheres Wort mit Stellen, die du
  schon gelesen hast. Eine Korrektur von Jörg gilt meist für alle Stellen desselben Namens.
- **Text im Falz** (an der Bindung) nicht ergänzen, sondern mit `…` oder `?` schreiben, z. B. `Schulte (Bo…)`.
- **Stellvertretende Paten** („pro eo …“) und **Wohnorte von Paten** gehören in die Bemerkung, nicht in die Patenfelder.
- Randvermerke (spätere Heirat, Tod, Legitimation) vollständig in die Bemerkung.

## Querverweise
Wie in `waltrop/agenten/AUFTRAG_CHATGPT.md`, Abschnitt „Verweise auf andere Kirchenbücher“. Für jeden Eintrag,
der ein Ereignis in einer anderen Pfarrei nennt (Randvermerk „getraut … in Datteln“) oder dessen Eltern in
Horneburg, Datteln oder Waltrop wohnen, kommt eine Zeile in `querverweise.csv`. Ahsen grenzt an Datteln, Horneburg und Waltrop:
- Horneburg ist vollständig erfasst;
- Datteln hat Taufen 1840–1897 (`datteln/taufen_datteln.csv`);
- Waltrop hat Taufen ab 1855 (`waltrop/taufen_waltrop.csv`).
Nichts in Horneburg, Datteln oder Waltrop ändern.
**Kein Semikolon im Text von `querverweise.csv`** (Trennzeichen ist `;`, ein Semikolon in Hinweis oder Begründung verschiebt die Spalten): stattdessen Komma oder Gedankenstrich. Nach jeder Änderung `python3 pruefe_querverweise.py` (muss „0 fehlerhaft“ melden).

## Abschluss jedes Pakets
- Commit nur mit `ahsen/agenten/*.txt`, `ahsen/agenten/fortschritt.txt`, `ahsen/taufen_ahsen*.csv`,
  `querverweise.csv` und gegebenenfalls `ahsen/agenten/ANLEITUNG_TAB.md`. `RUECKMELDUNGEN.md` pflegen Jörg und Claude.
- `git push origin antigravity/ahsen-kb015`
- Bericht an Jörg:
  - Zeit von Beginn bis Push und, falls sichtbar, der Tokenverbrauch;
  - welche Bilder, Jahrgänge und Nummern fertig sind, und Lücken in den Nummern;
  - Zahl der Felder mit `?`;
  - die unsichersten Stellen mit Matricula-Link (`https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/KB015/?pg=<Bild>`);
  - neue Querverweise, getrennt nach eindeutig, vorschlag und offen.
- **Nach dem ersten Paket (Bilder 1–5) anhalten** und auf Jörgs Rückmeldung warten. Danach weiter, solange
  Jörg nichts anderes sagt.
