#!/usr/bin/env python3
"""Ordnet PIDs einer älteren personen_zeitungssuche.csv den aktuellen PIDs zu (über die Quellen-IDs der Person).
python3 pid_umschluessel.py zeitung/personen_zeitungssuche_vorher.csv -> zeitung/pid_alt_neu.csv"""
import csv, sys, os
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
L = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))
alt = L(sys.argv[1] if len(sys.argv) > 1 else "zeitung/personen_zeitungssuche_vorher.csv")
neu = L("personen_zeitungssuche.csv")
quelle_zu_neu = {}
for r in neu:
    for q in r["Quellen_IDs"].split(","):
        quelle_zu_neu.setdefault(q.strip(), set()).add(r["PID"])
nn = {r["PID"]: r for r in neu}
out = []
for r in alt:
    qs = [q.strip() for q in r["Quellen_IDs"].split(",") if q.strip()]
    score = {}
    for q in qs:
        for p in quelle_zu_neu.get(q, ()):
            score[p] = score.get(p, 0) + 1
    def gut(p):
        n = nn[p]
        return (score[p] + 3 * (n["Familienname"][:4] == r["Familienname"][:4]) + 3 * (n["Vornamen"].split()[:1] == r["Vornamen"].split()[:1]))
    best = max(score, key=gut) if score else ""
    out.append({"PID_alt": r["PID"], "PID_neu": best, "Name_alt": f"{r['Vornamen']} {r['Familienname']}",
                "Name_neu": f"{nn[best]['Vornamen']} {nn[best]['Familienname']}" if best else "",
                "Hinweis": "" if best else "nicht mehr in der Liste (z. B. jetzt mit Tod vor 1850 verknüpft)"})
with open("zeitung/pid_alt_neu.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, list(out[0]), delimiter=";"); w.writeheader(); w.writerows(out)
from collections import Counter
c = Counter(o["PID_neu"] for o in out if o["PID_neu"])
print(len(out), "alte PIDs;", sum(1 for o in out if not o["PID_neu"]), "ohne Ziel;", sum(1 for v in c.values() if v > 1), "neue PIDs mit mehreren alten (= zusammengeführte Dubletten)")
