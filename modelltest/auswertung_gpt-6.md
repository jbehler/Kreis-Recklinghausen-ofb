# Auswertung Modelltest: ChatGPT „gpt-6“, erste zwei Bilder (7.12.2026)

ChatGPT hat selbständig im Repository gearbeitet. Es hat die Bilder mit `bilder_laden.py` geladen, Hälften
und eigene Ausschnitte gelesen und Antworten sowie Protokoll gepusht (Commit 25bb503 auf main).
Blindlesung laut Protokoll eingehalten.

| Test | Jahre | Taufen Ref./Modell | Zeit | automatische Wertung „gut“ |
|---|---|---|---|---|
| HOR_KB001_1_004 | 1651–1652 | 10 / 10 | 3 Min. | 92,5 % |
| HOR_KB001_1_020 | 1664–1665 | 8 / 8 | 2 Min. | 86,5 % |

## Die automatische Wertung allein trägt hier nicht
- **Die Referenz ist selbst unsicher:** 17 der 18 Referenz-Taufen haben unsichere Felder. 28 Felder wertet
  `vergleich.py` deshalb gar nicht, darunter fast alle Paten.
- **Gebeugte Formen:** Die Quelle schreibt „Vincenten“, „Nicolaßen“, „Malchioren“, „Henrichen“. ChatGPT übernimmt
  das wörtlich, wie der Prompt es verlangt. Unsere Erfassung hat die Grundform (Vincent, Nicolas, Melchior).
  Das ist kein Lesefehler. Seit 7.12. zählt `vergleich.py` gebeugte Formen und Abkürzungen (Joh.) höchstens als
  „ähnlich“, einen falschen Tag im Datum dagegen als „falsch“ (Werte oben nach dieser Änderung).
- **Namen aus dem Register:** Einige Familiennamen der Referenz stammen aus dem späteren Namensregister R001_RT
  und nicht aus dem Taufeintrag selbst.

## Strittige Stellen, am Bild nachgesehen (Claude, Lesung ebenfalls nicht abschließend)
| Eintrag | Referenz | ChatGPT | Bild (Einschätzung Claude) |
|---|---|---|---|
| 004-02 Vater NN | Becker | Krabben? | Anfang verdeckt, „…ecker“: eher **Referenz** |
| 004-03 Vater NN | Klauerkamp | Planckerman? | deutlich „Planckerman“: eher **ChatGPT** |
| 004-05 Vater VN | Joannes | Hermen (ohne ?) | eher „Joannes“: **Referenz**, ChatGPT unbemerkt falsch |
| 004-07 Vater VN | Joachim | Jorgen (ohne ?) | „Joachim“: **Referenz**, ChatGPT unbemerkt falsch |
| 004-08 Kind | Wessel (Sohn) | Elsabell? (Geschl. ?) | „Sohn … Wessell“: **Referenz**; ChatGPT hat den Widerspruch selbst gemeldet |
| 004-09 Mutter | (Spalten verschoben) | Elisabeth Richters | **ChatGPT**; die Referenzzeile war um eine Spalte verschoben (Datenfehler, am 7.12. mit 26 weiteren Zeilen behoben) |
| 020-01/03 Paten | Vincent Schaucke?, Anna Schaucke? | Vincent Schmit, Anna Schmit | eher „Schmidt“: eher **ChatGPT** |
| 020-04 Datum | 14 Xbris | 17 Xbris (ohne ?) | „14“: **Referenz**, ChatGPT unbemerkt falsch |
| 020-05 Ort | zu Meckinghoven | Maltinckhausen? | „Mecking-hoven“: **Referenz**; ChatGPT liest Meckinghoven mehrfach als Maltinckhausen |
| 020-08 Vater NN | Brot (Jörg) | Ebert? | **Referenz**, ChatGPT mit ? markiert |

## Zwischenfazit nach 2 Bildern
- **Sehr schnell:** 2–3 Minuten je Doppelseite, ohne Nachfragen. Alle Einträge gefunden; bei einem (004-08)
  hat ChatGPT Kind und Vater verwechselt.
- **Datum, Kindername, Geschlecht** fast immer richtig: 17 von 18 Daten, 17 von 18 Kindernamen.
- **Gefährlich:** 3 sichere Fehllesungen ohne ? (Hermen, Jorgen, 17. Dezember). Ortsnamen der Umgebung
  (Meckinghoven) kennt das Modell offenbar nicht.
- **Nützlich als Zweitlesung:** An mindestens drei Stellen ist ChatGPT wohl besser als unsere Ersterfassung
  (Planckerman, Mutter Richters, Pate Schmidt). Den Spaltenfehler in 004-09 hat erst der Test sichtbar gemacht.
- **Bildqualität:** Die Scans von KB001_1 sind nur ca. 1450 px breit (ganze Doppelseite). Das begrenzt jede Lesung.

Offen: 8 weitere Testbilder (1698–1885), dann Vergleich früh/spät.
