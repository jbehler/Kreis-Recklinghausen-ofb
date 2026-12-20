# Grafische Auswertungen zum OFB Horneburg

| Diagramm | Daten | Darstellung und Berechnung |
|---|---|---|
| [Größte zusammenhängende Gruppe](familiennetz.png) | [familiennetz.csv](familiennetz.csv) | Das Netz zeigt die nach Knotenzahl größte Gruppe. Kreise stehen für Personen, Rauten für Familien. Die Kanten verbinden Partner bzw. Eltern mit ihrer Familie und die Familie mit ihren Kindern. Die CSV enthält eine Zeile je gezeichneten Knoten und je gezeichnete Kante. Die Cluster ergeben sich aus einer lokalen Modularitätsoptimierung. Fünf Cluster sind farbig hervorgehoben. Die Koordinaten dienen der Darstellung. |
| [Personen nach Netzgröße](personen_nach_netzgroesse.png) | [personen_nach_netzgroesse.csv](personen_nach_netzgroesse.csv) | Gezählt werden Personen in der größten Komponente, in den übrigen verbundenen Komponenten und ohne Familienkante. Die Kantenrichtung spielt bei der Bestimmung der Komponenten keine Rolle. |
| [Die am stärksten verknüpften Familien](familienverbindungen.png) | [familienverbindungen.csv](familienverbindungen.csv) | Die ersten zehn Familien nach der Zahl weiterer Familien, mit denen sie mindestens eine Person teilen. Jede weitere Familie zählt einmal. Bei gleicher Anzahl entscheidet die Reihenfolge der GEDCOM-Familien-IDs. |

Alle drei Diagramme verwenden [horneburg/horneburg_ofb.ged](../../horneburg/horneburg_ofb.ged). Die GEDCOM-Datei hat anstelle von CSV-Spalten die folgenden Felder.

| Diagramm | Eingabefelder |
|---|---|
| Größte zusammenhängende Gruppe | Datensatz-IDs von `INDI` und `FAM` für die Knoten. `INDI/NAME` liefert die Personennamen. `FAM/HUSB`, `FAM/WIFE` und `FAM/CHIL` liefern die Beziehungen. Die Familienbezeichnung setzt sich aus den Namen der in `HUSB` und `WIFE` geführten Personen zusammen, soweit vorhanden. |
| Personen nach Netzgröße | Datensatz-IDs von `INDI` und `FAM` sowie `FAM/HUSB`, `FAM/WIFE` und `FAM/CHIL`. |
| Die am stärksten verknüpften Familien | `FAM`-IDs und Personenreferenzen in `FAM/HUSB`, `FAM/WIFE` und `FAM/CHIL`. `INDI/NAME` liefert wie im Netz die Namen für die Familienbezeichnungen. |

Der ausgewertete Bestand (Stand 20.12.2026) umfasst 8.071 Horneburger Personen, 2.093 Familien und 6.687 Beziehungen. Dazu kommen 39 auswärtige Personen und 23 auswärtige Familien. Sie verbinden im Netz nur Teilbäume und zählen in keiner Auswertung. Die größte zusammenhängende Gruppe hat 1.665 Horneburger Personen und 367 Familien, dazu 39 auswärtige Personen und 23 auswärtige Familien als Verbindung. Personen- und Familien-IDs sind seit 20.12.2026 feste Schlüssel (`horneburg/pid_register.csv`, `fid_register.csv`). Die Auswertungen zeigen die im OFB erfassten Familienbeziehungen. Namensschreibweisen folgen der GEDCOM-Datei.

## Neu erzeugen

Voraussetzungen sind Python 3.10 oder neuer, NumPy und Pillow ab Version 10.1. Der Aufruf aus dem Repository-Hauptverzeichnis schreibt die sechs Ausgabedateien in diesen Ordner.

```text
python auswertung/chatgpt/erzeuge_auswertungen.py
```

Die CSV-Dateien sind UTF-8-kodiert und verwenden Semikolons als Trennzeichen. Mit `--ausgabe` lässt sich ein abweichender Ausgabeordner angeben.
