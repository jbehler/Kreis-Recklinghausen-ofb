# Kirchenbücher mit kurzer Eingabe erfassen

Python ab 3.10 mit Pillow verwenden. Befehle im Hauptverzeichnis ausführen. Die Bilder werden nur lokal verarbeitet. Kein lokales Sprachmodell und kein API-Schlüssel erforderlich.

## Paket vorbereiten

```powershell
python -X utf8 erfassung/paket.py waltrop KB028 --status
python -X utf8 erfassung/paket.py waltrop KB028
```

Der erste Aufruf meldet offene Bilder, das letzte erfasste Datum und die Registernummer. Der zweite lädt fehlende Scans laut Bildindex und erzeugt Ausschnitte unter `tiles/erfassung/<ORT>_<Signatur>_<Bild>/`. Die Kurzvorlage gilt je Bild. Den Kopf für jedes Bild neu setzen. Mit `--anzahl 1` nur das nächste Bild vorbereiten. Nach jeder gespeicherten Seite ist das nächste offene Bild maßgebend.

- Tabellen erhalten vier überlappende Ausschnitte von maximal 900 Pixeln Breite. L1 und R1 zusammen lesen, dann L2 und R2. Kopf, Ränder und Fuß sind enthalten.
- Fließtext erhält sechs überlappende Graustufenausschnitte mit Autokontrast und maximal 1100 Pixeln Breite. Erst L1–L3, dann R1–R3 lesen. Bei Buch- oder Layoutwechsel mit `--layout text` oder `--layout tabelle` wählen. Wenn Farbe oder eine schwache Linie entscheidend ist, das Original heranziehen.
- Einzelne Wörter mit `--bild 296 --detail 0.1 0.2 0.4 0.3` erneut ausschneiden. Koordinaten beziehen sich auf das ganze Bild. Die Datei heißt `detail.jpg`.

## Lesung

Pro Bild eine UTF-8-Datei mit Endung `.kurz` im lokalen Bildordner anlegen. Nur die Datenzeilen und Köpfe eintragen. Das folgende **erfundene Formatbeispiel** enthält eine Taufe und eine nummerierte Totgeburt.

```text
#DAT_KB022|6|8|0.00|1.00
01|29ten April|18400429|Test|m|A|B|Ort|C|D|E|F||Vater_Stand|Nr. 31/1840; geb. 28.4.1840 1 Uhr; ehelich; Vater Weber?; Taufender Pfr.|150 250
!02|Totgeburt|30. April|18400430||Nr. 32/1840|250 320
```

- Kopf `#ORT_Signatur|Bild|KB_Seite|x0|x1`. Bei einem Seitenwechsel wiederholen. Unbekannte Seitenzahl leer lassen. Im Fließtext die horizontalen Grenzen je Seite angeben.
- Erste Spalte ist die Position auf dem Bild, fortlaufend über beide Hälften. Die Registernummer aus der Quelle gehört in die Bemerkung. Nummerierte namenlose Not- und Totgeburten bei der Zählung berücksichtigen. In Sterbebüchern sind namenlose Totgeburten normale Sterbefälle (VN Wortlaut des Buches, NN vom Vater, Alter „Todtgeboren“), nur in Taufbüchern stehen sie unter `!`. Unnummerierte Notizen beginnen mit `!|`. Auch für ein leeres Bild eine Notiz erfassen.
- Letzte Spalte enthält die vertikalen Grenzen in Tausendsteln. `150 250` entspricht 0,15 bis 0,25 der Höhe. Grenzwerte 0 und 1000 sind zulässig. Keine automatischen Annahmen über Zeilenabstände.
- Volle Daten als JJJJMMTT oder JJJJ-MM-TT, Teildaten als JJJJ-MM oder JJJJ. Die wörtliche Datumsangabe bleibt separat. Namen und Vermerke quellengetreu lassen, unsichere Wörter mit Fragezeichen und betroffene Felder unter Unsicher nennen. Feldtexte dürfen kein Pipe-Zeichen enthalten.
- Nur bei passender Taufformulierung kann die Bemerkung aus dem Beispiel als `@31/1840~18400428~1 Uhr~e~Weber?~Pfr.` eingegeben werden. Reihenfolge Nr./Jahr, Geburt, Zeit, e oder u, Beruf, Taufender. Leere Angaben behalten ihren Platz. Abweichende Formulierungen, weitere Hinweise oder Randvermerke immer als vollständige Bemerkung schreiben.

Die Feldreihenfolge steht im ausgegebenen Auftrag. Es sind 16 Felder für Taufen und Sterbefälle, 18 für Heiraten und 7 für Sonstiges. Quellenregeln und Sonderfälle der Ortsanleitungen bleiben gültig. Für Datteln [Tabellen](../datteln/agenten/ANLEITUNG_TAB.md) bzw. [KB006](../datteln/agenten/ANLEITUNG_KB006.md) und [KB013](../datteln/agenten/ANLEITUNG_KB013.md), für Waltrop [Taufen](../waltrop/agenten/ANLEITUNG_TAB.md), [Sterbefälle](../waltrop/agenten/ANLEITUNG_KB028.md) und [Querverweise](../waltrop/agenten/AUFTRAG_CHATGPT.md), für Ahsen [Taufen](../ahsen/agenten/ANLEITUNG_TAB.md) beachten. Bei Blindtests ausschließlich den neutralen Auftrag verwenden.

## Prüfung und Übernahme

```powershell
python -X utf8 erfassung/paket.py waltrop KB028 --bild 296 --pruefen tiles/erfassung/WAL_KB028_296/lesung.kurz --kontrolle
python -X utf8 erfassung/paket.py waltrop KB028 --bild 296 --speichern tiles/erfassung/WAL_KB028_296/lesung.kurz
```

Prüfen verändert keine Register. Mit `--kontrolle` entstehen zusätzlich lokale Originalausschnitte zu markierten Zeilen. Die Prüfung kontrolliert Feldzahl, ID-Reihenfolge, Datumsformate, Koordinaten, fehlende Unsicherheitsangaben und Registernummern einschließlich Sonstiges. Sie weist auf Begräbnisse vor dem Tod und auf bestimmte aus der Bemerkung erkennbare Geburtsdaten nach der Taufe hin. Widersprüche am Bild nachsehen. Die automatischen Prüfungen können Lesefehler, falsche Spaltenzuordnungen und ausgelassene Randnotizen übersehen.

Nur das erste offene Bild mit vorhandenem Scan lässt sich speichern. Bei einer belegten Lücke die Ursache mit `--luecke "Quellenhinweis"` dokumentieren. Die Begründung bleibt unter Sonstiges. Keine Einträge zur Schließung einer Lücke erfinden. Nach jedem Bild speichern und am Jahresende die Nummern mit dem Abschluss abgleichen.

- Datteln und Waltrop Taufen sowie Ahsen Taufen, Heiraten und Sterbefälle nutzen die bisherigen Ortskonverter in einer temporären Kopie. Die fertigen Rohdateien haben jeweils den Bereich eines Bildes. Bereits vorhandene Belege werden vor dem Schreiben verglichen.
- Waltroper Sterbefälle werden direkt an die beiden bestehenden CSV-Dateien angefügt. Die Fertigmeldung erfolgt zuletzt. Ein fehlgeschlagener Schreibvorgang wird bei einer abgefangenen Ausnahme zurückgerollt. Nicht gleichzeitig in denselben Bestand schreiben.
- Horneburger Taufen bleiben direkt gepflegt. Hier ist ausschließlich der Blindtest vorgesehen. Manuelle Entscheidungen, Querverweise und Verknüpfungen werden durch die Erfassung nicht geändert.

## Blindtest und Wartung

```powershell
python -X utf8 erfassung/paket.py datteln KB024 --blind --bild 71
python -X utf8 erfassung/paket.py datteln KB024 --blind --bild 71 --pruefen modelltest/antworten/gpt-6.2-sol-mittel/DAT_KB024_071.kurz
python -X utf8 modelltest/vergleich.py gpt-6.2-sol-mittel
python -X utf8 -m unittest discover -s erfassung
python -X utf8 erfassung/pruefe_rohdaten.py
```

Mit `--nativ` (nur zusammen mit `--blind`) entstehen dieselben Ausschnitte ohne Verkleinerung unter `tiles/erfassung_nativ/`. Das dient dem [Claude-Blindtest](../modelltest/ANLEITUNG_CLAUDE_KURZ.md). Im Blindmodus bleiben frühere Lesungen und Fortschrittsdateien ungelesen. Die auswertende Person führt den Vergleich erst nach Abschluss durch. `pruefe_rohdaten.py` untersucht die alten Paketdateien separat und endet bei Auffälligkeiten mit Code 1. Im Ausgangsbestand gibt es 24 Dattelner Zeilen mit 19 Feldern. Diese Altfälle sind einzeln zu klären. Der alte Konverter fügt die beiden vorletzten Textteile zusammen, was bei einer verschobenen Elternspalte nicht ausreicht.
