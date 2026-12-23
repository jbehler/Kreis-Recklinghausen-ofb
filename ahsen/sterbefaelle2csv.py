#!/usr/bin/env python3
"""Fügt die Agenten-Transkriptionen der Ahsener Sterbebücher (St. Marien) zu sterbefaelle_ahsen.csv zusammen
(Spaltenformat wie horneburg/sterbefaelle.csv).
Aufruf: python3 ahsen/sterbefaelle2csv.py   (Dateien ahsen/agenten/sterbefaelle/<SIG>_<von>-<bis>.txt)
"""
import csv, glob, os, re

D = os.path.dirname(os.path.abspath(__file__))
F = [
    "Signatur", "ID", "Bild", "KB_Seite", "Datum_Quelle", "Datum_Tod", "Datum_Begraebnis",
    "VN", "NN", "Geschl", "Alter", "Stand_Beruf_Ort", "Eltern", "Ehepartner",
    "Todesursache", "Sakramente", "Unsicher", "Bemerkung", "Ausschnitt", "Link",
]
BASE = "https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/"
DFG = ("https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2F"
       "Abt_Ostwestfalen-Lippe%2FP7%2F~008%2F00867%2Fmets.xml&tx_dlf[page]=")


def link(sig, bild):
    """Matricula, für das Kirchenbuchduplikat P7_867 (Landesarchiv NRW) der DFG-Viewer."""
    return f"{DFG}{bild}" if sig == "P7_867" else f"{BASE}{sig}/?pg={bild}"


rows, fehler, sonst = {}, [], []
for f in sorted(glob.glob(f"{D}/agenten/sterbefaelle/KB*_*.txt") + glob.glob(f"{D}/agenten/sterbefaelle/P7_*.txt")):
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
        if len(t) != 18:
            fehler.append(f"{os.path.basename(f)}:{n}: {len(t)} Felder (erwartet 18)")
            continue
        m_sig = re.match(r"(?:[A-Z]+_)?((?:KB|P7_)[0-9A-Z_]+?)-\d+-\d+$", t[0])
        sig = m_sig.group(1) if m_sig else t[0].split("-")[0]
        if t[0] in rows:
            fehler.append(f"{os.path.basename(f)}:{n}: doppelte ID {t[0]}")
        bild = int(re.sub(r"\D", "", t[1]) or 0)
        rows[t[0]] = dict(zip(F, [sig, t[0], f"{bild:03d}"] + t[2:18] + [link(sig, bild)]))

with open(f"{D}/sterbefaelle_ahsen.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F, delimiter=";")
    w.writeheader()
    w.writerows(rows[k] for k in sorted(rows))

with open(f"{D}/sterbefaelle_ahsen_sonstiges.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows(
        [["Signatur", "Bild", "Seite_oder_Art", "Inhalt", "..."]] + sonst
    )

print(f"{len(rows)} Sterbefälle -> sterbefaelle_ahsen.csv; {len(sonst)} sonstige Einträge")
for x in fehler:
    print("  !", x)
