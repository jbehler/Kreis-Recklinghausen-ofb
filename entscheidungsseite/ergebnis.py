#!/usr/bin/env python3
"""Wandelt das Ergebnis einer Entscheidungsseite in eine Semikolon-CSV.

Eingabe ist eine der beiden Formen:
  - die Datei von „Ergebnis herunterladen“ ({"entscheidungen": [...]})
  - eine Liste der Datenbank-Dokumente des Claude-Artefakts (Sammlung
    „entscheidungen“, je Dokument paket, id, feld, wahl, lesung, kommentar, zeit)

Aufruf:
  python3 entscheidungsseite/ergebnis.py <ergebnis.json> [ausgabe.csv]

Ohne Ausgabedatei wird auf den Bildschirm geschrieben. Spalten:
  Paket;ID;Feld;Wahl;Lesung;Kommentar;Zeit
Semikolons und Zeilenumbrüche im Text werden durch Komma bzw. „ / “ ersetzt
(AGENTS.md, Grundregel 10). Wie die Entscheidungen in die Daten kommen,
regelt das Paket-Skript des jeweiligen Themas (siehe STANDARD.md, Schritt 6).
"""
import csv
import json
import sys

SPALTEN = ["Paket", "ID", "Feld", "Wahl", "Lesung", "Kommentar", "Zeit"]


def sauber(t):
    return str(t or "").replace(";", ",").replace("\r", "").replace("\n", " / ").strip()


def lesen(pfad):
    d = json.load(open(pfad, encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("entscheidungen") or d.get("docs") or d.get("documents") or []
    zeilen = []
    for x in d:
        v = x.get("data", x) if isinstance(x, dict) else {}
        if not (v.get("wahl") or v.get("kommentar")):
            continue
        zeilen.append({
            "Paket": sauber(v.get("paket")), "ID": sauber(v.get("id")), "Feld": sauber(v.get("feld")),
            "Wahl": sauber(v.get("wahl")), "Lesung": sauber(v.get("lesung")),
            "Kommentar": sauber(v.get("kommentar")), "Zeit": sauber(v.get("zeit")),
        })
    zeilen.sort(key=lambda z: (z["Paket"], z["ID"] == "allgemein", z["ID"], z["Feld"]))
    return zeilen


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    zeilen = lesen(sys.argv[1])
    aus = open(sys.argv[2], "w", encoding="utf-8", newline="") if len(sys.argv) == 3 else sys.stdout
    w = csv.DictWriter(aus, SPALTEN, delimiter=";")
    w.writeheader()
    w.writerows(zeilen)
    if aus is not sys.stdout:
        aus.close()
        print(f"{len(zeilen)} Entscheidungen -> {sys.argv[2]}", file=sys.stderr)
