# Auswertung Modelltest: ChatGPT „gpt-6“, alle 10 Testbilder (7.12.2026)

## Wie ChatGPT gearbeitet hat
ChatGPT hat selbständig im Repository gearbeitet:
- Bilder mit `bilder_laden.py` geladen, Hälften und eigene Ausschnitte gelesen;
- je Bild Antwort und Protokoll nach `main` gepusht;
- laut Protokoll blind gelesen, also ohne unsere vorhandenen Lesungen.

Insgesamt 27 Minuten für 10 Doppelseiten mit 102 Taufen (ca. 16 Sekunden je Taufe), ohne Nachfragen.

## Ergebnis (`python3 modelltest/vergleich.py gpt-6`)
| Test | Jahre | Art | Taufen Ref./Modell | Min. | gut % | sicher falsch* |
|---|---|---|---|---|---|---|
| HOR_KB001_1_004 | 1651–1652 | Fließtext dt., sehr früh | 10 / 10 | 3 | 92,9 | 2 |
| HOR_KB001_1_020 | 1664–1665 | Fließtext dt., früh | 8 / 8 | 2 | 86,5 | 1 |
| HOR_KB001_1_047 | 1698–1700 | Latein | 13 / 13 | 2 | 96,1 | 0 |
| HOR_KB002_1_025 | 1748–1749 | Latein | 8 / 8 | 3 | 93,2 | 2 |
| HOR_KB003_007 | 1781–1782 | Latein | 15 / 15 | 3 | 97,3 | 1 |
| HOR_KB003_049 | 1824–1825 | Tabelle dt. | 9 / 9 | 3 | 95,0 | 2 |
| HOR_KB006_1_019 | 1845 | Tabelle Kurrent | 10 / 10 | 3 | 100 | 0 |
| HOR_KB007_041 | 1884–1885 | Tabelle Kurrent | 7 / 7 | 2 | 91,8 | 1 |
| DAT_KB024_071 | 1861 | Tabelle Kurrent | 10 / 10 | 3 | 100 | 0 |
| DAT_KB028_005 | 1878 | Tabelle Kurrent | 12 / 12 | 3 | 99,0 | 1 |

\* „sicher falsch“ = falsch, ohne dass ChatGPT ein ? gesetzt hat. Felder, die schon in unserer Lesung unsicher sind,
wertet das Skript nicht. In den frühen Bildern sind das sehr viele, deshalb sind die Werte dort weniger aussagekräftig.

### Was davon wirklich Lesefehler sind (am Bild nachgesehen)
Nicht jede Abweichung ist ein Fehler. Kein Lesefehler sind:
- **Lateinische Fallformen:** ChatGPT schreibt die Formen, wie sie dastehen („Theodoro Adolpho Wulf“, „Annā Mechtildē“,
  „nicoli“). Unsere Erfassung hat den Nominativ.
- **Paten:** Ortsangaben und „geborne …“ stehen bei ChatGPT in der Bemerkung statt im Patenfeld.
- **Abkürzungen:** „Elis.“ gegenüber „Eliz“.
- **Fehlender Wohnort:** Bei KB007 fehlt dreimal der Wohnort, der in der Tabelle nur als Wiederholungszeichen steht.

Echte Fehllesungen **ohne** Fragezeichen:
- 1651 Hermen statt Joannes, Jorgen statt Joachim
- 1664 17. statt 14. Dezember
- 1749 Kind „Henricus Everardus“ statt Henricus Fridericus (Vater Schlüter), Vater „Joannis Alberici?“ statt Joannis Friderici
- 1878 Mutter „Steifeld“ statt Heitfeld (Kurrent-H als St gelesen)

Echte Fehllesungen **mit** Fragezeichen: u. a. 1781 „Settler?“ statt **Behler** (im Bild deutlich), 1651 „Krabben?“
statt Becker, Meckinghoven als „Maltinckhausen?“.

### Wo ChatGPT wohl besser liest als unsere Erfassung
| Eintrag | Erfassung | ChatGPT | Stand |
|---|---|---|---|
| HOR_KB001_1-004-03 Vater | Klauerkamp | Planckerman | von Jörg bestätigt, übernommen |
| HOR_KB001_1-004-09 Mutter | (Spalten verschoben) | Elisabeth Richters | von Jörg bestätigt, übernommen |
| HOR_KB001_1-020-01 Pate | Vincent Schaucke? | Vincent Schmit | Jörg liest Schenck, übernommen |
| HOR_KB003-007-08 Taufdatum | 2 may 1782 | 3 maij 1782 | von Jörg bestätigt (3), übernommen |
| HOR_KB007-041-16 Taufdatum | 22 Mai 1885 | 23. Mai 1885 | von Jörg bestätigt (23), übernommen |

Den Spaltenfehler bei HOR_KB001_1-004-09 hat erst der Test sichtbar gemacht. Danach wurden 27 verschobene Zeilen behoben.

## Fazit
- **Ab etwa 1700 sehr gut, Tabellen des 19. Jh. fast fehlerfrei:**
  - Latein: 93–97 % gut.
  - Kurrent-Tabellen 1845–1878 (Horneburg und Datteln): 99–100 % gut.
  - Datum, Kindername und Geschlecht sind fast immer richtig: 99 von 100 Daten, 101 von 101 Geschlechtern.
- **Frühe Bücher (1651–1665) deutlich schwächer,** besonders bei Familien- und Ortsnamen. Die Scans sind dort klein
  (ca. 1450 px je Doppelseite), und auch unsere Erfassung ist dort sehr unsicher.
- **Gefährlich sind die unbemerkten Fehler:** 5–6 echte Fehllesungen ohne ? bei 102 Taufen. Bei Namen der Gegend
  (Meckinghoven, Behler, Heitfeld) fehlt Ortskenntnis. Eine Namenshilfe im Prompt, wie in `ANLEITUNG_TAB.md`, würde
  wahrscheinlich helfen.
- **Aufwand:** ca. 3 Minuten je Doppelseite. Als Erstlesung mit anschließender Prüfung oder als Zweitlesung zum
  Gegenlesen bestehender Erfassungen gut brauchbar. Ohne Prüfung nicht übernehmen.
