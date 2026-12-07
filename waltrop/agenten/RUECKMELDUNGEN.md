# Rückmeldungen zu den Waltrop-Paketen

Lies diese Datei **vor jedem neuen Paket**. Hier steht, was Jörg und Claude an den bisherigen Paketen geprüft
und korrigiert haben, und was daraus für die weitere Erfassung folgt. Neueste Rückmeldung oben.

## Paket KB022_1 Bilder 1–5 (1855 Nr. 1–60), geprüft am 7.12.2026

**Insgesamt gut.** Folgendes war richtig:
- Die Nummern sind lückenlos, Nottaufe Nr. 12 und Totgeburt Nr. 56 stehen in sonstiges.
- Alle Zeilen haben 18 Felder, die IDs stimmen, das Fortschrittsprotokoll ist gepflegt.
- Stellvertretungen bei den Paten („et pro eo“, „pro qua“) stehen in der Bemerkung.
- Unsicheres ist durchgehend mit `?` markiert.
- Die drei Randvermerke sind korrekt als `offen` in `querverweise.csv` eingetragen.

Geprüft wurden Bild 2 (Nr. 1–5) und Bild 4 (Nr. 31–35) am Original, dazu die Ortsangaben auf den Bildern 2, 3 und 5.

**Korrekturen von Jörg (in den Daten schon geändert):**

| Eintrag | Erfassung | richtig | Was daraus folgt |
|---|---|---|---|
| WAL_KB022_1-002-05, Vater | Mathes? Kibbrock? | **Theodor Ribbrock** | Großes Kurrent-**Th** ist hier ein einziger Zug, der wie „M“ aussieht. **R** und **K** sind in dieser Hand leicht zu verwechseln: das R hat einen offenen Bogen und keinen Querstrich. |
| WAL_KB022_1-002-05, Stand | Schäfer | **Schuster** | Dasselbe Wortbild hast du bei Nr. 9, 38 und 47 richtig als „Schuster“ gelesen. **Gleiches Wortbild in derselben Hand = gleiche Lesung.** Vergleiche ein unsicheres Wort mit Stellen, die du schon gelesen hast, bevor du dich festlegst. |
| WAL_KB022_1-004-05, Stand | Schäfer | **Schuster** | wie oben |
| Wort vor „Lünen“ (Nr. 3, 4, 29, 57/1855) | Bezirk | **ungeklärt**, jetzt `?` | Jörg liest weder „Bezirk“ noch „Kirchspiel“, der erste Buchstabe könnte ein B sein. Das Wort sieht anders aus als „Kirchspiel“ bei Nr. 8 („Kirchspiel Marl“). Schreibe es bis zur Klärung als `? Lünen`, nimm `Vater_Ort_Hof` in Unsicher auf und schreib in die Bemerkung: „Wort vor Lünen ungeklärt“. Rate keinen Begriff, auch wenn er historisch passen würde. |

**Für die nächsten Pakete:**
1. Ein Wort, das du nur aus dem Zusammenhang erschließt (z. B. ein Verwaltungsbegriff), bekommt immer ein `?`.
   „Bezirk“ war ohne Fragezeichen erfasst, obwohl es nicht dasteht.
2. Lies wiederkehrende Wörter wie Stände, Ortszusätze und Taufende einheitlich. Bei Zweifel alle gleichen Stellen
   markieren, nicht nur eine.
3. Für Vergleiche stehen die schon geprüften Lesungen oben in der Tabelle.
