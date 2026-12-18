# Blindtest der Kurzform mit Claude Opus 5.5

Am 18. Dezember 2026 las Claude Opus 5.5 mit mittlerem Denkaufwand dieselben zehn Doppelseiten wie [GPT-6.2 Sol](auswertung_gpt-6.2-sol-mittel.md). Es gab zwei Varianten nach [Anleitung](ANLEITUNG_CLAUDE_KURZ.md), jede in einer eigenen frischen Sitzung:

- **std:** Bildausschnitte wie beim GPT-Test. Tabellen werden auf 900 px verkleinert, Fließtext auf 1100 px.
- **nativ:** dieselben Ausschnitte in Originalauflösung (`--nativ`), bis 1811 px.

Beide Sitzungen bekamen nur den neutralen Auftrag, Buch, Zeitraum und die Kacheln. Nach eigener Meldung öffneten sie keine Referenz. Ausgewertet wurde in einer dritten Sitzung mit `vergleich.py` gegen die aktuelle Referenz. Die GPT-Werte sind mit derselben Referenz neu gerechnet und unverändert.

## Ergebnis

Alle zehn Bildzählungen stimmen in beiden Varianten. Bei [Horneburg KB001_1, Bild 4](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=4) bleibt wie bei GPT ein Eintrag ohne automatische Zuordnung.

| Gruppe | Taufen | GPT-6.2 Sol | Claude std | Claude nativ |
|---|---:|---:|---:|---:|
| Frühe Handschriften 1651–1665 | 18 | 80,2 % | 90,1 % | 90,1 % |
| Fließtext 1698–1782 | 36 | 92,9 % | 92,1 % | 92,1 % |
| Tabellen 1824–1885 | 48 | 97,8 % | 99,0 % | 97,8 % |
| **Gesamt (737 Felder)** | **102** | **94,2 %** | **95,7 %** | **95,0 %** |
| Abweichend ohne Unsicherheitsvermerk | | 24 | 17 | 11 |

Angegeben ist der Anteil gleicher oder ähnlicher Felder. Die Wertung ist dieselbe wie im GPT-Bericht.

## Originalauflösung

Bei vier Bildern (KB001_1 und KB002_1) sind die Kacheln in beiden Varianten gleich. Dort liegen die Varianten bei 92,6 % und 92,1 % mit je 8 unmarkierten Abweichungen. Das ist die Schwankung zwischen zwei Lesungen derselben Vorlage.

Bei den sechs Bildern mit unterschiedlicher Auflösung:

| | std | nativ |
|---|---:|---:|
| gleich oder ähnlich | 96,9 % | 96,2 % |
| ohne die 6 Strich-Fälle (siehe unten) | 96,9 % | 97,3 % |
| abweichend ohne Unsicherheitsvermerk | 9 | 3 |

- Die Feldquote unterscheidet sich kaum mehr als zwischen zwei Lesungen derselben Vorlage. Eine bessere Lesung durch die volle Auflösung ist **nicht belegt**.
- nativ markierte mehr Stellen mit `?`. Unmarkierte Fehler gab es dort 3 statt 9. Bei nur sechs Bildern kann das auch Zufall sein.
- In [Horneburg KB007, Bild 41](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB007/?pg=41) ließ nativ sechs Wiederholungsstriche beim Wohnort als `—` stehen. std schrieb `Horneburg?`. Der Auftrag erlaubt beides („Wiederholungen nur bei eindeutigem Bezug auflösen“). Das Vergleichsskript wertet die Striche als fehlend.
- Einzelne Lesungen gingen in beide Richtungen: nativ las „Francisca Wilhelmina“, den 23.5.1885 und „Elis.“ richtig, std nicht. Dafür las nativ in [Datteln KB028, Bild 5](https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB028/?pg=5) zweimal „Kleifeld“ statt „Heitfeld“, einmal ohne `?`.

## Prüffälle

- [Horneburg KB003, Bild 7](https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB003/?pg=7), Nr. 2 (Judentaufe): Vater, Herkunft und Datum lasen beide Varianten verschieden und anders als die Referenz.
- Gleicher Datumsfehler in beiden Varianten: Nr. 15, Referenz 22.9.1782, beide lesen den 24.
- Die meisten unmarkierten Fehler betreffen bei Claude Vornamen der Väter, bei GPT das Taufdatum.

## Aufwand

Laut eigenem Protokoll brauchten std 433 s und nativ 467 s für zehn Bilder, GPT 405 s. Beide Claude-Sitzungen brauchten je eine Zusatzansicht. Die nativ-Sitzung hält ihre Zeitangaben selbst für zu niedrig. Die Zeiten taugen nur als grobe Größenordnung.

Die Bildtokens sind gerechnet: Je Tabellenbild sind es bei nativ etwa 10.600–13.700 statt 3.400–3.500, also rund das Dreifache. Den Gesamtverbrauch der beiden Lesesitzungen meldet die Sitzungsverwaltung:

| | std | nativ |
|---|---:|---:|
| Ausgabetokens | 50.970 | 54.170 |
| Cache-Lesetokens | 6,51 Mio. | 8,32 Mio. |
| Kosten zu API-Preisen | 3,33 USD | 4,12 USD |

Je Sitzung zählen dazu auch Einlesen der Anleitung, Prüfungen und Commits. Die ganze Sitzung kostet bei nativ also rund 24 % mehr, nicht das Dreifache. Die Bilder bleiben im Gesprächsverlauf und werden bei jedem weiteren Schritt aus dem Cache erneut gelesen. Deshalb steigen die Cache-Lesetokens. Bei einem Abonnement gilt statt des Preises das Nutzungslimit. Die Werte zeigen nur das Verhältnis.

## Einordnung

- Claude Opus 5.5 liest die Kurzform mindestens so gut wie GPT-6.2 Sol. Bei den frühen Handschriften ist der Abstand am deutlichsten. Bei zehn Bildern sind Unterschiede von ein bis zwei Prozentpunkten aber unsicher.
- Ein Teil der Referenz stammt aus früheren Claude-Sitzungen, die Jörg geprüft hat. Ein kleiner Heimvorteil ist möglich.
- Bei HOR_KB003_049 korrigierte std nach der Formatprüfung einen eigenen Tippfehler beim Geschlecht. Laut Protokoll war das kein Prüfhinweis.
- Empfehlung: Für die Erfassung mit Claude die Standardkacheln behalten. Die volle Auflösung kostet etwa dreimal so viele Bildtokens, in der ganzen Sitzung rund ein Viertel mehr, und bringt keinen gesicherten Gewinn. Für unsichere Stellen ist `--detail` der günstigere Weg.

Erneut auswerten:

```bash
python3 -X utf8 modelltest/vergleich.py claude-opus-5.5-mittel-std
python3 -X utf8 modelltest/vergleich.py claude-opus-5.5-mittel-nativ
```

Einzelfälle: [std](ergebnis_claude-opus-5.5-mittel-std.csv), [nativ](ergebnis_claude-opus-5.5-mittel-nativ.csv), [Antworten](antworten/).
