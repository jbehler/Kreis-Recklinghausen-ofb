#!/usr/bin/env python3
"""Fügt die Agenten-Transkriptionen der Ahsener Taufbücher (St. Marien) zu taufen_ahsen.csv zusammen (Format wie waltrop/taufen_waltrop.csv).
python3 ahsen2csv.py   (Dateien agenten/<SIG>_<von>-<bis>.txt, SIG z. B. KB015)"""
import csv, glob, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
if D not in sys.path:
    sys.path.insert(0, D)
from dubletten import dedupliziere

F = ["ID", "Signatur", "Matricula_Bild", "KB_Seite", "Datum_Quelle", "Datum_ISO", "Kind_Vorname", "Geschlecht", "Vater_Vorname", "Vater_Nachname",
     "Vater_Ort_Hof", "Mutter_Vorname", "Mutter_Nachname", "Pate1", "Pate2", "Pate3", "Unsicher", "Bemerkung", "Ausschnitt", "Link"]
F_BEREINIGT = F + ["Weitere_Quellen"]
F_DUB = ["Gruppe_Nr", "Primaer_ID", "Weitere_IDs", "Buecher", "Anzahl_Belege", "Match_Typ",
         "Max_Datum_Diff_Tage", "Datum_Primaer", "Datum_Varianten", "Kind_Primaer", "Vater_Primaer", "Mutter_Primaer"]
BASE = "https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/"
rows, fehler, sonst = {}, [], []
for f in sorted(glob.glob(f"{D}/agenten/KB*_*.txt")):
    if "_sonstiges" in f:
        for z in open(f, encoding="utf-8"):
            if z.strip() and not z.startswith("#"): sonst.append([re.match(r"(.+)_\d+-\d+_sonstiges", os.path.basename(f)).group(1)] + z.rstrip("\n").split("|"))
        continue
    for n, z in enumerate(open(f, encoding="utf-8"), 1):
        z = z.rstrip("\n")
        if not z.strip() or z.startswith("#"): continue
        t = z.split("|")
        if len(t) == 19:   # ein Feld zu viel: meist ein Pipe in der Bemerkung -> zusammenfügen
            t = t[:16] + [t[16] + " / " + t[17], t[18]]
        if len(t) != 18:
            fehler.append(f"{os.path.basename(f)}:{n}: {len(t)} Felder"); continue
        sig = re.match(r"(?:[A-Z]+_)?(KB[0-9A-Z_]+?)-\d+-\d+$", t[0]).group(1) if re.match(r"(?:[A-Z]+_)?(KB[0-9A-Z_]+?)-\d+-\d+$", t[0]) else t[0].split("-")[0]
        if t[0] in rows: fehler.append(f"{os.path.basename(f)}:{n}: doppelte ID {t[0]}")
        bild = int(re.sub(r"\D", "", t[1]) or 0)
        rows[t[0]] = dict(zip(F, [t[0], sig, str(bild)] + t[2:18] + [f"{BASE}{sig}/?pg={bild}"]))

alle = [rows[k] for k in sorted(rows)]
bereinigt, dubletten, stats = dedupliziere(alle)

with open(f"{D}/taufen_ahsen_alle.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F, delimiter=";"); w.writeheader(); w.writerows(alle)
with open(f"{D}/taufen_ahsen.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F_BEREINIGT, delimiter=";"); w.writeheader(); w.writerows(bereinigt)
with open(f"{D}/taufen_ahsen_dubletten.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F_DUB, delimiter=";"); w.writeheader(); w.writerows(dubletten)
with open(f"{D}/taufen_ahsen_sonstiges.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows([["Signatur", "Bild", "Seite_oder_Art", "Art_oder_Datum", "Inhalt", "..."]] + sonst)

print(f"{len(bereinigt)} eindeutige Taufen -> taufen_ahsen.csv (aus {len(alle)} Einzelbelegen in taufen_ahsen_alle.csv, {stats['dubletten_zeilen']} Dubletten in {stats['dubletten_gruppen']} Gruppen -> taufen_ahsen_dubletten.csv); {len(sonst)} sonstige Einträge")
if stats["kollisionen"]:
    print(f"  ! WARNUNG: {stats['kollisionen']} Buch-Kollisionen in Dubletten-Clustern")
for x in fehler: print("  !", x)

