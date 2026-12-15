#!/usr/bin/env python3
"""Plausibilitätsprüfung der Verknüpfung -> ofb_unstimmigkeiten.csv
python3 pruefe.py   (nach ofb_link.py)"""
import csv, re
from datetime import date

L = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))
P = {p["PID"]: p for p in L("ofb_personen.csv")}
F = {f["FID"]: f for f in L("ofb_familien.csv")}
AUTO = {(a["Typ"], a["Quelle"]): a for a in L("verknuepfungen_auto.csv")}
MAN_TH = {(r["Quelle"], r["Ziel"]) for r in L("verknuepfungen_manuell.csv")
          if (r.get("Entscheidung") or "").strip().upper() == "J" and r["Typ"] == "Taufe->Heirat"}

def d(s):
    m = re.match(r"(\d{4})(?:-(\d\d))?(?:-(\d\d))?", s or "")
    if not m: return None
    try:
        return date(int(m[1]), int(m[2] or 7), int(m[3] or 1))
    except ValueError:
        return None
def jahre(a, b): return (b - a).days / 365.25

out = []
def melde(art, pid, text, fid=""):
    p = P.get(pid, {})
    out.append({"Art": art, "PID": pid, "Name": f"{p.get('Vorname','')} {p.get('Familienname','')}".strip(),
                "FID": fid, "Text": text, "Taufe_ID": p.get("Taufe_ID", ""), "Tod_ID": p.get("Tod_ID", ""),
                "Heiraten": p.get("Heiraten", "")})

for pid, p in P.items():
    t, tod = d(p["Taufe"]), d(p["Tod"])
    if t and tod and tod < t:
        melde("Tod vor Taufe", pid, f"Taufe {p['Taufe']}, Tod {p['Tod']}")
    if t and tod and jahre(t, tod) > 100:
        melde("Alter > 100", pid, f"Taufe {p['Taufe']}, Tod {p['Tod']}")
    for h in re.findall(r"(\d{4}-\d\d-\d\d|\d{4}(?:-\d\d)?)", p["Heiraten"]):
        hd = d(h)
        if tod and hd and hd > tod:
            melde("Heirat nach Tod", pid, f"Heirat {h}, Tod {p['Tod']}")
        if t and hd and not (14 <= jahre(t, hd) <= 75):
            melde("Heiratsalter", pid, f"Taufe {p['Taufe']}, Heirat {h} ({jahre(t, hd):.0f} J.)")

for fid, f in F.items():
    m, w = P.get(f["Mann"]), P.get(f["Frau"])
    if m and m["Geschlecht"] == "w" or w and w["Geschlecht"] == "m":
        melde("Geschlecht Ehepartner", f["Mann"] or f["Frau"], "Mann/Frau vertauscht?", fid)
    kinder = sorted((d(P[k]["Taufe"]), k) for k in [x.strip() for x in f["Kinder"].split(",")] if k in P and d(P[k]["Taufe"]))
    hd = d(f["Heirat"])
    for kt, k in kinder:
        if hd and kt < hd and jahre(kt, hd) > 1 and not any((P[k]["Taufe_ID"], hid) in MAN_TH for hid in re.findall(r"\(([^)]+)\)", f["Heirat"])):
            melde("Kind lange vor Heirat", k, f"Taufe {kt}, Heirat Eltern {f['Heirat']}", fid)
        for el, rolle, mn, mx, nach in ((w, "Mutter", 14, 52, 0), (m, "Vater", 16, 75, 0.8)):
            if not el: continue
            et, etod = d(el["Taufe"]), d(el["Tod"])
            if et and not (mn <= jahre(et, kt) <= mx):
                melde(f"Alter {rolle} bei Geburt", k, f"{rolle} {el['PID']} get. {el['Taufe']}, Kind get. {kt} ({jahre(et, kt):.0f} J.)", fid)
            if etod and jahre(etod, kt) > nach:
                melde(f"Kind nach Tod {rolle}", k, f"{rolle} {el['PID']} gest. {el['Tod']}, Kind get. {kt}", fid)
    for (a, ka), (b, kb) in zip(kinder, kinder[1:]):
        if 0 < (b - a).days < 270:
            melde("Geschwister < 9 Monate", kb, f"{ka} get. {a}, {kb} get. {b}", fid)
        if a == b and P[ka]["Vorname"] == P[kb]["Vorname"]:
            melde("Doppelte Taufe?", kb, f"{ka}/{kb} gleicher Name und Tag", fid)

# gleicher Vorname bei lebenden Geschwistern (zweites Kind gleichen Namens, erstes noch nicht tot)
for fid, f in F.items():
    ks = [P[k] for k in [x.strip() for x in f["Kinder"].split(",")] if k in P and P[k]["Taufe"]]
    for a in ks:
        for b in ks:
            if a["PID"] < b["PID"] and a["Vorname"] == b["Vorname"] and a["Heiraten"] and b["Heiraten"]:
                melde("Zwei gleichnamige Geschwister heiraten", b["PID"], f"{a['PID']} und {b['PID']} {a['Vorname']}", fid)

felder = ["Art", "PID", "Name", "FID", "Text", "Taufe_ID", "Tod_ID", "Heiraten"]
with open("ofb_unstimmigkeiten.csv", "w", encoding="utf-8-sig", newline="") as fh:
    wr = csv.DictWriter(fh, felder, delimiter=";"); wr.writeheader(); wr.writerows(out)
from collections import Counter
for art, n in Counter(o["Art"] for o in out).most_common():
    print(f"{n:5d}  {art}")
print(len(out), "-> ofb_unstimmigkeiten.csv")
