#!/usr/bin/env python3
"""Fügt die Agenten-Transkriptionen der Oerer Sterbebücher (St. Peter und Paul) zu sterbefaelle_oer.csv zusammen
(Spaltenformat wie horneburg/sterbefaelle.csv).
Erzeugt außerdem sterbefaelle_oer_dubletten.csv: Einträge in KB003_3, die auch in KB009 stehen (1779–1781). Grundlage ist
der Vermerk „auch OER_KB003_3-…“ in der Bemerkung von KB009. Haupteintrag ist KB009 (ausführlicher).
Ebenso Einträge der Zivilstandsregister (ZR016–ZR020, 1809–1811) mit dem Vermerk „auch OER_KB009-…“.
Aufruf: python3 oer/sterbefaelle2csv.py   (Dateien oer/agenten/sterbefaelle/<SIG>_<von>-<bis>.txt)
"""
import csv, glob, os, re

D = os.path.dirname(os.path.abspath(__file__))
F = [
    "Signatur", "ID", "Bild", "KB_Seite", "Datum_Quelle", "Datum_Tod", "Datum_Begraebnis",
    "VN", "NN", "Geschl", "Alter", "Stand_Beruf_Ort", "Eltern", "Ehepartner",
    "Todesursache", "Sakramente", "Unsicher", "Bemerkung", "Ausschnitt", "Link",
]
BASE = "https://data.matricula-online.eu/de/deutschland/muenster/oer-erkenschwick-st-peter-und-paul/"
DFG = ("https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2F"
       "Abt_Ostwestfalen-Lippe%2FP7%2F~008%2F00873%2Fmets.xml&tx_dlf[page]=")


def link(sig, bild):
    """LA873_1 bis LA873_3 = Landesarchiv NRW, P 7 Nr. 873 (Bildnummer im DFG-Viewer), sonst Matricula."""
    return f"{DFG}{bild}" if sig.startswith("LA873") else f"{BASE}{sig}/?pg={bild}"


rows, fehler, sonst = {}, [], []
for f in sorted(glob.glob(f"{D}/agenten/sterbefaelle/[KLZ]*_*.txt")):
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
        m_sig = re.match(r"(?:[A-Z]+_)?((?:KB|ZR|LA)[0-9A-Z_]+?)-\d+-\d+$", t[0])
        sig = m_sig.group(1) if m_sig else t[0].split("-")[0]
        if t[0] in rows:
            fehler.append(f"{os.path.basename(f)}:{n}: doppelte ID {t[0]}")
        bild = int(re.sub(r"\D", "", t[1]) or 0)
        rows[t[0]] = dict(zip(F, [sig, t[0], f"{bild:03d}"] + t[2:18] + [link(sig, bild)]))

with open(f"{D}/sterbefaelle_oer.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F, delimiter=";")
    w.writeheader()
    w.writerows(rows[k] for k in sorted(rows))

with open(f"{D}/sterbefaelle_oer_sonstiges.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows(
        [["Signatur", "Bild", "Seite_oder_Art", "Inhalt", "..."]] + sonst
    )

doppelt = [(m, k) for k in sorted(rows) if rows[k]["Signatur"] == "KB009"
           for m in re.findall(r"auch (OER_KB003_3-\d{3}-\d\d)", rows[k]["Bemerkung"])]
doppelt += [(k, m) for k in sorted(rows) if rows[k]["Signatur"].startswith(("ZR", "LA873_3"))
            for m in re.findall(r"auch (OER_KB009-\d{3}-\d\d)", rows[k]["Bemerkung"])]
# Zweitschriften (ZR017, ZR019): Haupteintrag ist die erste Ausfertigung
doppelt += [(k, m) for k in sorted(rows) if rows[k]["Signatur"].startswith("ZR")
            for m in re.findall(r"Zweitschrift, auch (OER_ZR\d{3}-\d{3}-\d\d)", rows[k]["Bemerkung"])]
for paar in doppelt:
    for i in paar:
        if i not in rows:
            fehler.append(f"{' / '.join(paar)}: Verweis auf unbekannten Eintrag {i}")
with open(f"{D}/sterbefaelle_oer_dubletten.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows([["ID", "Haupteintrag"]] + sorted(doppelt))

print(f"{len(rows)} Sterbefälle -> sterbefaelle_oer.csv; {len(sonst)} sonstige Einträge")
for x in fehler:
    print("  !", x)
