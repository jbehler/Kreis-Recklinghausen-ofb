#!/usr/bin/env python3
"""Ordnet PIDs einer älteren Personenliste (Format personen_zeitungssuche.csv) den heutigen festen PIDs zu.
Über die Quellen-IDs der Person (alte IDs ohne Ortskürzel über id_umstellung_2026-12.csv) und pid_register.csv
(Erwähnung -> PID), Name zur Kontrolle.
python3 pid_umschluessel.py [zeitung/personen_zeitungssuche_vorher.csv] -> zeitung/pid_alt_neu.csv
Seit 12/2026 sind die PIDs feste Schlüssel (ofb_link.py, pid_register.csv); das Skript ist nur noch für Listen
aus der Zeit davor nötig."""
import csv, difflib, sys, os
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
L = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))
alt = L(sys.argv[1] if len(sys.argv) > 1 else "zeitung/personen_zeitungssuche_vorher.csv")
id_neu = {z["ID_alt"]: z["ID_neu"] for z in L("../id_umstellung_2026-12.csv")}
quelle_zu_pid, als_kind = {}, set()
for z in L("pid_register.csv"):
    teile = z["Erwaehnung"].split(":")
    if len(teile) >= 2:
        quelle_zu_pid.setdefault(teile[1], set()).add(z["PID"])
        if teile[-1] == "K":
            als_kind.add((teile[1], z["PID"]))
nn = {r["PID"]: r for r in L("ofb_personen.csv")}
norm = lambda s: s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
out = []
for r in alt:
    qs = [id_neu.get(q.strip(), q.strip()) for q in r["Quellen_IDs"].split(",") if q.strip()]
    score = {}
    for q in qs:
        for p in quelle_zu_pid.get(q, ()):
            score[p] = score.get(p, 0) + 1
    fam_alt = {norm(w) for w in r["Suchnamen"].replace(",", " ").split()} | {norm(w) for w in r["Familienname"].split()}
    vn_alt = [w.rstrip(".") for w in norm(r["Vornamen"]).split()]
    def gut(p):
        n = nn[p]
        fn = max([difflib.SequenceMatcher(None, f, w).ratio() for f in fam_alt
                  for w in norm(n["Familienname"]).split() if w not in ("geb.", "gt.", "gt", "genannt")] or [0]) >= 0.8
        vn_neu = [w.rstrip(".") for w in norm(n["Vorname"]).split()]
        vn = any(difflib.SequenceMatcher(None, a, b).ratio() >= 0.8 or (len(a) >= 3 and b.startswith(a)) or (len(b) >= 3 and a.startswith(b))
                 for a in vn_alt for b in vn_neu)
        gs = not r["Geschlecht"] or not n["Geschlecht"] or r["Geschlecht"] == n["Geschlecht"]
        # Taufe und Tod: gleiches Datum spricht dafür, anderes Datum dagegen (Vater und Sohn gleichen Namens)
        dt = sum((1 if r[a] == n[b] else -2) for a, b in (("Taufe", "Taufe"), ("Tod", "Tod")) if r[a] and n[b])
        # Täufling dieser Quelle, obwohl die alte Liste keine Taufe kennt: eher Vater/Mutter gleichen Namens gemeint
        dt -= 3 * (not r["Taufe"] and any((q, p) in als_kind for q in qs))
        return (3 * fn + 3 * vn + 2 * gs + dt, score[p], p)
    kand = [p for p in score if p in nn]
    best = max(kand, key=gut) if kand else ""
    pruef = ""
    if best:
        g = gut(best)
        if g[0] < 8 or r["Taufe"] and not nn[best]["Taufe"]:
            pruef = "Name weicht ab, prüfen"
        if sum(1 for p in kand if gut(p)[:2] == g[:2]) > 1:
            pruef = "mehrere gleich gute Kandidaten, prüfen"
    out.append({"PID_alt": r["PID"], "PID_neu": best, "Name_alt": f"{r['Vornamen']} {r['Familienname']}",
                "Name_neu": f"{nn[best]['Vorname']} {nn[best]['Familienname']}" if best else "",
                "Hinweis": pruef if best else "keine Person zu den Quellen-IDs gefunden"})
with open("zeitung/pid_alt_neu.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, list(out[0]), delimiter=";"); w.writeheader(); w.writerows(out)
from collections import Counter
c = Counter(o["PID_neu"] for o in out if o["PID_neu"])
print(len(out), "alte PIDs;", sum(1 for o in out if not o["PID_neu"]), "ohne Ziel;",
      sum(1 for o in out if o["Hinweis"] and o["PID_neu"]), "zu prüfen;",
      sum(1 for v in c.values() if v > 1), "neue PIDs mit mehreren alten (= zusammengeführte Dubletten)")
