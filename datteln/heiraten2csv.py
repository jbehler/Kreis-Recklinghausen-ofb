#!/usr/bin/env python3
"""Fügt die Agenten-Transkriptionen der Dattelner Heiratsbücher (St. Amandus) zu heiraten_datteln.csv zusammen
(Spaltenformat wie horneburg/heiraten.csv) und bereinigt Dubletten zwischen sich überschneidenden Büchern (KB017/KB020).
Aufruf: python3 datteln/heiraten2csv.py   (Dateien datteln/agenten/heiraten/<SIG>_<von>-<bis>.txt)
"""
import csv, glob, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
if D not in sys.path:
    sys.path.insert(0, D)
from dubletten import dedupliziere_heiraten

F = (
    "Signatur ID Bild KB_Seite Datum_Quelle Datum_ISO Br_VN Br_NN Br_Herkunft_Stand Br_Eltern "
    "Braut_VN Braut_NN Braut_Herkunft_Stand Braut_Eltern Zeuge1 Zeuge2 Zeuge3 Witwenstand Unsicher Bemerkung Ausschnitt Link"
).split()
F_BEREINIGT = F + ["Weitere_Quellen"]
F_DUB = [
    "ID", "Haupteintrag", "Buecher", "Match_Typ", "Max_Datum_Diff_Tage",
    "Datum_Haupteintrag", "Datum_Varianten", "Braeutigam_Haupteintrag", "Braut_Haupteintrag",
]
BASE = "https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/"

rows, fehler, sonst = {}, [], []
for f in sorted(glob.glob(f"{D}/agenten/heiraten/KB*_*.txt")):
    if "_sonstiges" in f:
        sig = re.match(r"(.+)_\d+-\d+_sonstiges", os.path.basename(f)).group(1)
        for z in open(f, encoding="utf-8"):
            if z.strip() and not z.startswith("#"):
                sonst.append([sig] + z.rstrip("\n").split("|"))
        continue
    for n, z in enumerate(open(f, encoding="utf-8"), 1):
        z = z.rstrip("\n")
        if not z.strip() or z.startswith("#"):
            continue
        t = z.split("|")
        if len(t) != 20:
            fehler.append(f"{os.path.basename(f)}:{n}: {len(t)} Felder (erwartet 20)")
            continue
        m_sig = re.match(r"(?:[A-Z]+_)?(KB[0-9A-Z_]+?)-\d+-\d+$", t[0])
        sig = m_sig.group(1) if m_sig else t[0].split("-")[0]
        if t[0] in rows:
            fehler.append(f"{os.path.basename(f)}:{n}: doppelte ID {t[0]}")
        bild = int(re.sub(r"\D", "", t[1]) or 0)
        rows[t[0]] = dict(zip(F, [sig, t[0], f"{bild:03d}"] + t[2:20] + [f"{BASE}{sig}/?pg={bild}"]))

alle = [rows[k] for k in sorted(rows)]
bereinigt, dubletten, stats = dedupliziere_heiraten(alle)

with open(f"{D}/heiraten_datteln_alle.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F, delimiter=";")
    w.writeheader()
    w.writerows(alle)

with open(f"{D}/heiraten_datteln.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F_BEREINIGT, delimiter=";")
    w.writeheader()
    w.writerows(bereinigt)

with open(f"{D}/heiraten_datteln_dubletten.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F_DUB, delimiter=";")
    w.writeheader()
    w.writerows(dubletten)

with open(f"{D}/heiraten_datteln_sonstiges.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows(
        [["Signatur", "Bild", "Seite_oder_Art", "Art_oder_Datum", "Inhalt", "..."]] + sonst
    )

print(
    f"{len(bereinigt)} eindeutige Heiraten -> heiraten_datteln.csv "
    f"(aus {len(alle)} Einzelbelegen in heiraten_datteln_alle.csv, "
    f"{stats['dubletten_zeilen']} Dubletten -> heiraten_datteln_dubletten.csv); "
    f"{len(sonst)} sonstige Einträge"
)
if stats["kollisionen"]:
    print(f"  ! WARNUNG: {stats['kollisionen']} Buch-Kollisionen in Dubletten-Clustern")
for x in fehler:
    print("  !", x)
