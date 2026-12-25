#!/usr/bin/env python3
"""Fügt die Agenten-Transkriptionen der Dattelner Heiratsbücher (St. Amandus) zu heiraten_datteln.csv zusammen
(Spaltenformat wie horneburg/heiraten.csv).
Aufruf: python3 datteln/heiraten2csv.py   (Dateien datteln/agenten/heiraten/<SIG>_<von>-<bis>.txt)
"""
import csv, glob, os, re

D = os.path.dirname(os.path.abspath(__file__))
F = (
    "Signatur ID Bild KB_Seite Datum_Quelle Datum_ISO Br_VN Br_NN Br_Herkunft_Stand Br_Eltern "
    "Braut_VN Braut_NN Braut_Herkunft_Stand Braut_Eltern Zeuge1 Zeuge2 Zeuge3 Witwenstand Unsicher Bemerkung Ausschnitt Link"
).split()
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

with open(f"{D}/heiraten_datteln.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F, delimiter=";")
    w.writeheader()
    w.writerows(rows[k] for k in sorted(rows))

with open(f"{D}/heiraten_datteln_sonstiges.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows(
        [["Signatur", "Bild", "Seite_oder_Art", "Art_oder_Datum", "Inhalt", "..."]] + sonst
    )

print(f"{len(rows)} Heiraten -> heiraten_datteln.csv; {len(sonst)} sonstige Einträge")
for x in fehler:
    print("  !", x)
