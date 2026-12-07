#!/usr/bin/env python3
"""Fügt alle erfassung_<Signatur>.txt (Pipe-getrennt) zu taufen.csv zusammen.
ACHTUNG (12/2026): taufen.csv wird inzwischen direkt gepflegt (Lesungskorrekturen stehen nur dort).
Ein Neuaufbau aus den erfassung_*.txt würde diese Korrekturen überschreiben -> nur mit --erzwingen."""
import csv, glob, os, sys
if "--erzwingen" not in sys.argv:
    sys.exit("taufen.csv wird direkt gepflegt; Neuaufbau würde Korrekturen überschreiben. Nur mit --erzwingen.")
D = os.path.dirname(os.path.abspath(__file__))
F = ["ID","Signatur","Matricula_Bild","KB_Seite","Datum_Quelle","Datum_ISO","Kind_Vorname","Geschlecht","Vater_Vorname",
     "Vater_Nachname","Vater_Ort_Hof","Mutter_Vorname","Mutter_Nachname","Pate1","Pate2","Pate3","Unsicher","Bemerkung","Ausschnitt","Link"]
BASE = "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/"
rows = []
for pfad in sorted(glob.glob(os.path.join(D, "erfassung_*.txt"))):
    sig = os.path.basename(pfad)[10:-4]
    for line in open(pfad, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        t = line.rstrip("\n").split("|")
        t += [""] * (18 - len(t))
        r = dict(zip(["ID","Matricula_Bild","KB_Seite","Datum_Quelle","Datum_ISO","Kind_Vorname","Geschlecht","Vater_Vorname",
                      "Vater_Nachname","Vater_Ort_Hof","Mutter_Vorname","Mutter_Nachname","Pate1","Pate2","Pate3","Unsicher","Bemerkung","Ausschnitt"], t))
        r["Signatur"] = sig
        r["Link"] = f"{BASE}{sig}/?pg={r['Matricula_Bild']}"
        rows.append(r)
dop = {}
if os.path.exists(os.path.join(D, "doppelt.csv")):
    for z in csv.DictReader(open(os.path.join(D, "doppelt.csv"), encoding="utf-8"), delimiter=";"):
        dop[z["ID_verworfen"]] = z["ID_behalten"]
behalten = {v: k for k, v in dop.items()}
rows = [r for r in rows if r["ID"] not in dop]
for r in rows:
    if r["ID"] in behalten:
        r["Bemerkung"] = (r["Bemerkung"] + "; " if r["Bemerkung"] else "") + f"auch eingetragen als {behalten[r['ID']]}"
rows.sort(key=lambda r: (r["Datum_ISO"], r["ID"]))
ids = [r["ID"] for r in rows]
assert len(ids) == len(set(ids)), "doppelte IDs"
with open(os.path.join(D, "taufen.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=F, delimiter=";"); w.writeheader(); w.writerows(rows)
print(len(rows), "Einträge -> taufen.csv")
