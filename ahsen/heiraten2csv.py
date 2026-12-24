#!/usr/bin/env python3
"""Fügt die Agenten-Transkriptionen der Ahsener Heiratsbücher (St. Marien) zu heiraten_ahsen.csv zusammen
(Spaltenformat wie horneburg/heiraten.csv).

heiraten_ahsen_alle.csv enthält jeden Eintrag jedes Buchs, heiraten_ahsen.csv jede Heirat nur einmal. Die doppelten
Einträge und ihre Haupteinträge stehen in heiraten_ahsen_dubletten.csv (Jörg 12/2026: KB006 bis 1811, KB007 ab 1812, beim Wechsel zu KB010 und KB013 das ältere Buch).
Ergaenzung (Feld=Wert, getrennt mit |) füllt leere Felder des Haupteintrags, Abweichung kommt in die Bemerkung,
beides mit Angabe des Buchs.
Aufruf: python3 ahsen/heiraten2csv.py   (Dateien ahsen/agenten/heiraten/<SIG>_<von>-<bis>.txt)
"""
import csv, glob, os, re

D = os.path.dirname(os.path.abspath(__file__))
F = [
    "Signatur", "ID", "Bild", "KB_Seite", "Datum_Quelle", "Datum_ISO",
    "Br_VN", "Br_NN", "Br_Herkunft_Stand", "Br_Eltern",
    "Braut_VN", "Braut_NN", "Braut_Herkunft_Stand", "Braut_Eltern",
    "Zeuge1", "Zeuge2", "Zeuge3", "Witwenstand",
    "Unsicher", "Bemerkung", "Ausschnitt", "Link",
]
BASE = "https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/"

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

with open(f"{D}/heiraten_ahsen_alle.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F, delimiter=";")
    w.writeheader()
    w.writerows(rows[k] for k in sorted(rows))

haupt = {k: {**r, "Weitere_Quellen": ""} for k, r in rows.items()}
dub_datei = f"{D}/heiraten_ahsen_dubletten.csv"
if os.path.exists(dub_datei):
    with open(dub_datei, encoding="utf-8-sig", newline="") as fh:
        paare = list(csv.DictReader(fh, delimiter=";"))
    doppelt = {p["ID"] for p in paare}
    for p in paare:
        h = haupt.get(p["Haupteintrag"])
        if h is None or p["ID"] not in rows or p["Haupteintrag"] in doppelt:
            fehler.append(f"heiraten_ahsen_dubletten.csv: Paar {p['ID']} / {p['Haupteintrag']} passt nicht")
            continue
        buch = rows[p["ID"]]["Signatur"]
        zusatz = []
        for teil in filter(None, p["Ergaenzung"].split("|")):
            feld, wert = teil.split("=", 1)
            if h[feld]:
                fehler.append(f"heiraten_ahsen_dubletten.csv: {feld} in {h['ID']} ist nicht leer")
                continue
            h[feld] = wert
            zusatz.append(f"{feld} aus {buch}")
        if p["Abweichung"]:
            zusatz.append(f"laut {buch}: {p['Abweichung']}")
        h["Bemerkung"] = "; ".join(filter(None, [h["Bemerkung"]] + zusatz))
        h["Weitere_Quellen"] = ", ".join(filter(None, [h["Weitere_Quellen"], p["ID"]]))
    haupt = {k: r for k, r in haupt.items() if k not in doppelt}

with open(f"{D}/heiraten_ahsen.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, F + ["Weitere_Quellen"], delimiter=";")
    w.writeheader()
    w.writerows(haupt[k] for k in sorted(haupt))

with open(f"{D}/heiraten_ahsen_sonstiges.csv", "w", encoding="utf-8-sig", newline="") as fh:
    csv.writer(fh, delimiter=";").writerows(
        [["Signatur", "Bild", "Seite_oder_Art", "Art_oder_Datum", "Inhalt", "..."]] + sonst
    )

print(f"{len(haupt)} Heiraten -> heiraten_ahsen.csv (aus {len(rows)} Einträgen in heiraten_ahsen_alle.csv); {len(sonst)} sonstige Einträge")
for x in fehler:
    print("  !", x)
