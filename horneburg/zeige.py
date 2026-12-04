#!/usr/bin/env python3
"""Zeigt die Originalstelle eines Eintrags: python zeige.py <ID> [<ID> ...]
Schneidet aus dem Scan den Bereich laut Spalte Ausschnitt (mit Rand) aus und speichert ihn unter belege/<ID>.jpg.
Ohne Ausschnitt-Angabe wird die ganze Doppelseite verkleinert gespeichert."""
import csv, glob, os, sys
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
rows = {}
for _f in ("taufen.csv", "heiraten.csv", "sterbefaelle.csv"):
    for r in csv.DictReader(open(os.path.join(D, _f), encoding="utf-8-sig"), delimiter=";"):
        r.setdefault("Matricula_Bild", r.get("Bild", ""))
        if not r.get("Matricula_Bild"): r["Matricula_Bild"] = r.get("Bild", "")
        rows[r["ID"]] = r
sys.path.insert(0, D)
import sta
for r in sta.tode() + sta.heiraten():
    rows[r["ID"]] = r
os.makedirs(os.path.join(D, "belege"), exist_ok=True)
for id_ in sys.argv[1:]:
    r = rows[id_]
    if r.get("STA"):
        bild = sta.scan(r["Signatur"], r["Matricula_Bild"])
    else:
        bild = glob.glob(os.path.join(D, "scans", r["Signatur"], f"{r['Signatur']}_{int(r['Matricula_Bild']):03d}_*.jpg"))[0]
    im = Image.open(bild); W, H = im.size
    try:
        x0, y0, x1, y1 = [float(v) for v in r.get("Ausschnitt", "").replace("~", "").split()]
        rand = 0.09 if "~" in r.get("Ausschnitt", "") else 0.03  # geschätzte Lage: größerer Rand
        x0, y0, x1, y1 = max(0, x0 - .02), max(0, y0 - rand), min(1, x1 + .02), min(1, y1 + rand)
        c = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
        if x1 - x0 > 0.8:  # Tabellenzeile über beide Seiten: linke und rechte Hälfte untereinander
            h = c.width // 2
            l, r_ = c.crop((0, 0, h, c.height)), c.crop((h, 0, c.width, c.height))
            c = Image.new("RGB", (h, c.height * 2 + 10), "white"); c.paste(l, (0, 0)); c.paste(r_, (0, l.height + 10))
        breite = min(1400, c.width)
    except ValueError:
        c = im; breite = 1600
    c = c.resize((breite, int(c.height * breite / c.width)))
    out = os.path.join(D, "belege", f"{id_}.jpg"); c.save(out, quality=88); print(out)
