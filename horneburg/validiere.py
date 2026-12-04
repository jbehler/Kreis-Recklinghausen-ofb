#!/usr/bin/env python3
"""Zeigt den n-ten starken WikiTree-Treffer: Lesung, Originalausschnitt, WikiTree-Daten.
python validiere.py <n>   (n ab 1, sortiert nach Taufdatum)"""
import csv, json, os, subprocess, sys, urllib.parse, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
L = lambda f: list(csv.DictReader(open(os.path.join(D, f), encoding="utf-8-sig"), delimiter=";"))
pers = {p["PID"]: p for p in L("personen.csv")}
taufen = {t["ID"]: t for t in L("taufen.csv")}
hits = [z for z in L("wikitree_treffer.csv") if z["Bewertung"].startswith("STARK")]
hits.sort(key=lambda z: pers[z["PID"]]["Taufe"])
n = int(sys.argv[1]); z = hits[n - 1]; p = pers[z["PID"]]
eid = next(v.rsplit("-Kind", 1)[0] for v in p["Vorkommen"].split(",") if v.endswith("-Kind"))
t = taufen[eid]
q = urllib.parse.urlencode({"action": "getProfile", "key": z["WikiTree_ID"], "appId": "OFB_Horneburg",
     "fields": "Name,FirstName,MiddleName,LastNameAtBirth,BirthDate,BirthLocation,DeathDate,Father,Mother,Parents,Bio", "bioFormat": "text"})
prof = json.loads(urllib.request.urlopen("https://api.wikitree.com/api.php?" + q, timeout=30).read())[0]["profile"]
par = prof.get("Parents") or {}
eltern = {str(k): f"{v.get('FirstName','')} {v.get('MiddleName','') or ''} {v.get('LastNameAtBirth','')}".replace("  ", " ").strip() for k, v in par.items()} if isinstance(par, dict) else {}
print(f"TREFFER {n}/{len(hits)}")
print(f"Kirchenbuch {eid}: {t['Kind_Vorname']} ({t['Geschlecht']}), Taufe {t['Datum_ISO']} [{t['Datum_Quelle']}]")
print(f"  Vater: {t['Vater_Vorname']} {t['Vater_Nachname']} {t['Vater_Ort_Hof']}".rstrip())
print(f"  Mutter: {t['Mutter_Vorname']} {t['Mutter_Nachname']}")
print(f"  Paten: {', '.join(x for x in (t['Pate1'], t['Pate2'], t['Pate3']) if x)}")
print(f"  Unsicher: {t['Unsicher'] or '-'} | Bemerkung: {t['Bemerkung'][:200]}")
print(f"  Matricula: {t['Link']}")
print(f"WikiTree {z['WikiTree_ID']}: {prof.get('FirstName','')} {prof.get('MiddleName','') or ''} {prof.get('LastNameAtBirth','')}, geb. {prof.get('BirthDate')} {prof.get('BirthLocation','')}, gest. {prof.get('DeathDate')}")
print(f"  Vater: {eltern.get(str(prof.get('Father')), '-')} | Mutter: {eltern.get(str(prof.get('Mother')), '-')}")
import re as _re
bio = prof.get("bio", "") or prof.get("Bio", "") or ""
bio = _re.sub(r"\[\[Category:[^\]]*\]\]", "", bio)
bio = _re.sub(r"\{\{[^}]*\}\}", "", bio)
bio = _re.sub(r"\s+", " ", bio).strip()
print(f"  Bio/Quellen: {bio[:400]}")
print(f"  https://www.wikitree.com/wiki/{z['WikiTree_ID']}")
subprocess.run([sys.executable, os.path.join(D, "zeige.py"), eid], check=True)
