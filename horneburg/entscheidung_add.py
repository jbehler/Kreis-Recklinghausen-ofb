#!/usr/bin/env python3
"""Hängt Entscheidungen mit Begründung an verknuepfungen_manuell.csv an (ersetzt gleiche Typ/Quelle/Ziel).
Benutzung im Code: add([("J","Heirat->Taufe","KB..:F","KB..","kurz","Person","Begründung mit [[ID]]"), ...])"""
import csv, os
D = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(D, "verknuepfungen_manuell.csv")
FELDER = ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund", "Person", "Begruendung"]
def add(neu):
    alt = list(csv.DictReader(open(F, encoding="utf-8-sig"), delimiter=";")) if os.path.exists(F) else []
    k = {(r[1], r[2], r[3]) for r in neu}
    zeilen = [r for r in alt if (r["Typ"], r["Quelle"], r["Ziel"]) not in k] + [dict(zip(FELDER, r)) for r in neu]
    with open(F, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, FELDER, delimiter=";", extrasaction="ignore"); w.writeheader(); w.writerows(zeilen)
    print(len(neu), "Entscheidung(en) gespeichert")
