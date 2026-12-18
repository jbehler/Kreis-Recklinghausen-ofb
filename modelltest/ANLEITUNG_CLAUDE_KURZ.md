# Blindtest Kurzform mit Claude: Codex-Kacheln gegen Originalauflösung

Gleicher Test wie [GPT-6.2 Sol](auswertung_gpt-6.2-sol-mittel.md), aber mit Claude und in zwei Varianten:

| Variante | Befehl | Kacheln |
|---|---|---|
| `std` | `--blind --bild N` | wie beim GPT-Test, Tabellen auf 900 px, Fließtext auf 1100 px verkleinert |
| `nativ` | `--blind --bild N --nativ` | gleiche Ausschnitte in Originalauflösung (bis 1811 px), unter `tiles/erfassung_nativ/` |

Die Claude-Modelle ab 4.7 verarbeiten Bilder bis 2576 px lange Kante und 4784 Bildtokens. Alle nativen Kacheln der Testbilder liegen darunter. Bei den vier Bildern aus KB001_1 und KB002_1 sind beide Varianten gleich. Diese Bilder zeigen, wie stark zwei Lesungen bei identischer Vorlage schwanken.

## Regeln für die lesende Sitzung

1. **Je Variante eine eigene, frische Sitzung.** Nie beide Varianten oder dasselbe Bild zweimal in einer Sitzung lesen. Keine Sitzung verwenden, die vorher Lesungen, Ergebnisse oder Auswertungen gesehen hat.
2. **Nur diese Dateien öffnen:** `AGENTS.md`, diese Anleitung, den Abschnitt „Lesung“ in `erfassung/README.md` (Formatbeispiel ist erfunden), die Ausgabe von `paket.py`, die eigenen Kacheln der Variante und die eigenen Antwortdateien. Alles andere bleibt zu, besonders `horneburg/`, `datteln/`, `modelltest/antworten/` anderer Modelle, `modelltest/ergebnis_*`, `modelltest/auswertung_*`, `modelltest/testbilder.csv`, `modelltest/vergleich.py`, `dokumentation/` und `tiles/` der anderen Variante. Wurde doch etwas gesehen, im Hinweis vermerken.
3. **Erste Lesung zählt.** `--pruefen` nur für das Format verwenden. Wenn die Datei nicht eingelesen werden kann (Feldzahl, Datumsformat, fehlendes `Unsicher`), das Format korrigieren. Inhaltliche Hinweise der Prüfung (Datumsfolge, Geburt nach Taufe, Unsicher prüfen) nicht mehr in die Lesung einarbeiten, sondern unverändert lassen.
4. Eigene Ausschnitte nur mit `--detail` derselben Variante. Jede Zusatzansicht zählen.
5. Kleine Pakete: nach jedem Bild Antwort und Aufwand speichern, committen und pushen. Nicht parallel arbeiten.

## Ablauf je Bild

`<modell>` ist z. B. `claude-opus-5.5-mittel-std` oder `claude-opus-5.5-mittel-nativ` (Modell, Denkaufwand, Variante).

```bash
START=$(date +%s)
python3 -X utf8 erfassung/paket.py datteln KB024 --blind --bild 71            # Variante std
python3 -X utf8 erfassung/paket.py datteln KB024 --blind --bild 71 --nativ    # Variante nativ
```

Der Befehl gibt Kachelordner und Auftrag aus. Kacheln in der genannten Reihenfolge lesen, die Lesung nach `modelltest/antworten/<modell>/<Test>.kurz` schreiben, dann:

```bash
python3 -X utf8 erfassung/paket.py datteln KB024 --blind --bild 71 --pruefen modelltest/antworten/<modell>/DAT_KB024_071.kurz
echo $(( $(date +%s) - START ))
```

Eine Zeile an `modelltest/antworten/<modell>/aufwand.csv` anhängen (Kopf `Test;Sekunden;Zusatzansichten;Hinweis`).

## Testbilder

Die Reihenfolge ist für beide Varianten gleich. Angegeben sind nur Buch, Zeitraum und Aufbau, wie beim GPT-Test.

| Test | Befehl (ohne Variante) | Zeitraum, Aufbau |
|---|---|---|
| HOR_KB001_1_004 | `horneburg KB001_1 --blind --bild 4` | 1651–1652, sehr früh, Latein, Fließtext |
| HOR_KB001_1_020 | `horneburg KB001_1 --blind --bild 20` | 1664–1665, früh, Latein, Fließtext |
| HOR_KB001_1_047 | `horneburg KB001_1 --blind --bild 47` | 1698–1700, Latein, Fließtext |
| HOR_KB002_1_025 | `horneburg KB002_1 --blind --bild 25` | 1748–1749, Latein, Fließtext |
| HOR_KB003_007 | `horneburg KB003 --blind --bild 7` | 1781–1782, Latein, Fließtext |
| HOR_KB003_049 | `horneburg KB003 --blind --bild 49` | 1824–1825, Tabelle |
| HOR_KB006_1_019 | `horneburg KB006_1 --blind --bild 19` | 1845, Tabelle, Kurrent |
| HOR_KB007_041 | `horneburg KB007 --blind --bild 41` | 1884–1885, Tabelle, Kurrent |
| DAT_KB024_071 | `datteln KB024 --blind --bild 71` | 1861, Tabelle, Kurrent |
| DAT_KB028_005 | `datteln KB028 --blind --bild 5` | 1878, Tabelle, Kurrent |

Die Scans holt `paket.py` selbst von Matricula. Bilder nicht einchecken (CC BY-NC-ND, `*.jpg` und `tiles/` stehen in `.gitignore`).

## Abschluss

Committen nur `modelltest/antworten/<modell>/`. Kurz melden: fertige Bilder, Zusatzansichten, Auffälligkeiten. Keine Auswertung starten. Die macht eine andere Sitzung erst, wenn beide Varianten fertig sind:

```bash
python3 -X utf8 modelltest/vergleich.py claude-opus-5.5-mittel-std
python3 -X utf8 modelltest/vergleich.py claude-opus-5.5-mittel-nativ
```

## Startauftrag für eine frische Sitzung

> Blindtest Kurzform, Variante `nativ` (bzw. `std`). Lies `modelltest/ANLEITUNG_CLAUDE_KURZ.md` und halte dich genau daran. Modellbezeichnung `claude-opus-5.5-mittel-nativ`. Öffne keine anderen Dateien als dort erlaubt. Arbeite die zehn Bilder nacheinander ab, sichere nach jedem Bild.
