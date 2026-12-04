#!/usr/bin/env python3
"""Ergänzt fehlende Ausschnitt-Angaben (18. Feld) grob geschätzt, markiert mit '~'.
Seite links/rechts aus der KB-Seitenzahl, Höhe aus der Reihenfolge der Einträge auf der Seite."""
import glob, os, re
from collections import defaultdict
D = os.path.dirname(os.path.abspath(__file__))
TABELLE = {"KB006_1", "KB007"}
for pfad in sorted(glob.glob(os.path.join(D, "erfassung_*.txt"))):
    sig = os.path.basename(pfad)[10:-4]
    zeilen = open(pfad, encoding="utf-8").read().splitlines()
    kopf = [z for z in zeilen if z.startswith("#")]
    rows = [(z.split("|") + [""] * 18)[:18] for z in zeilen if z.strip() and not z.startswith("#")]
    nach_bild = defaultdict(list)
    for t in rows:
        nach_bild[t[1]].append(t)
    n_neu = 0
    for bild, ts in nach_bild.items():
        seiten = sorted({t[2] for t in ts}, key=lambda s: (int(re.sub(r"\D", "", s) or 0), s))
        for t in ts:
            if t[17].strip():
                continue
            if sig in TABELLE or (sig == "KB003" and 38 <= int(bild) <= 61):
                gleiche = [x for x in ts]
                k, n = gleiche.index(t), len(gleiche)
                y0, y1 = 0.17 + k / max(n, 7) * 0.78, 0.17 + (k + 1) / max(n, 7) * 0.78
                x0, x1 = 0.0, 1.0
            else:
                links = len(seiten) == 1 or t[2] == seiten[0]
                gleiche = [x for x in ts if x[2] == t[2]]
                k, n = gleiche.index(t), len(gleiche)
                y0, y1 = 0.03 + k / n * 0.94, 0.03 + (k + 1) / n * 0.94
                x0, x1 = (0.02, 0.52) if links else (0.48, 0.98)
                if len(seiten) == 1:
                    x0, x1 = 0.0, 1.0
            t[17] = f"~{x0:.2f} {max(0, y0 - 0.04):.2f} {x1:.2f} {min(1, y1 + 0.04):.2f}"
            n_neu += 1
    with open(pfad, "w", encoding="utf-8") as f:
        f.write((kopf[0] if kopf else "#") .replace("|Bemerkung\n", "|Bemerkung") + ("" if "Ausschnitt" in (kopf[0] if kopf else "") else "|Ausschnitt") + "\n")
        for t in rows:
            f.write("|".join(t) + "\n")
    print(sig, "geschätzt:", n_neu)
