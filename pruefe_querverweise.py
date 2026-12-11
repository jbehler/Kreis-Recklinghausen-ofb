#!/usr/bin/env python3
"""Prüft querverweise.csv: jede Zeile muss genau 10 Spalten haben (Trennzeichen Semikolon).
Ein Semikolon im Text (z. B. in der Begründung) erzeugt eine Spalte zu viel. Im Text deshalb
kein Semikolon verwenden, sondern Komma oder Gedankenstrich.
python3 pruefe_querverweise.py   (Rückgabewert 1 bei Fehlern)"""
import csv
import sys
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "querverweise.csv"
SPALTEN = 10

with open(DATEI, encoding="utf-8-sig", newline="") as f:
    zeilen = list(csv.reader(f, delimiter=";"))

kopf = zeilen[0]
if len(kopf) != SPALTEN:
    print(f"Kopfzeile hat {len(kopf)} statt {SPALTEN} Spalten: {kopf}")
    sys.exit(1)

fehler = [(nr, z) for nr, z in enumerate(zeilen[1:], start=2) if len(z) != SPALTEN]
for nr, z in fehler:
    print(f"Zeile {nr}: {len(z)} Spalten ({z[0] if z else 'leer'}) – Semikolon im Text?")
print(f"{len(zeilen) - 1} Zeilen geprüft, {len(fehler)} fehlerhaft")
sys.exit(1 if fehler else 0)
