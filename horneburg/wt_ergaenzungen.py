#!/usr/bin/env python3
"""Liste: was auf WikiTree fehlt.
 - wikitree_ergaenzungen.csv: bestätigte Profile, denen auf WikiTree Vater/Mutter fehlen, die das Kirchenbuch nennt
 - Zählung der Personen ohne WikiTree-Profil (=> wikitree_neue_profile.txt)"""
import csv, json, os, time, urllib.parse, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
L = lambda f: list(csv.DictReader(open(os.path.join(D, f), encoding="utf-8-sig"), delimiter=";"))
pers = {p["PID"]: p for p in L("personen.csv")}
taufen = {t["ID"]: t for t in L("taufen.csv")}
out = []
for p in pers.values():
    if not p.get("WikiTree_ID"):
        continue
    q = urllib.parse.urlencode({"action": "getProfile", "key": p["WikiTree_ID"], "appId": "OFB_Horneburg", "fields": "Name,Father,Mother"})
    prof = json.loads(urllib.request.urlopen("https://api.wikitree.com/api.php?" + q, timeout=30).read())[0]["profile"]
    eid = next((v.rsplit("-Kind", 1)[0] for v in p["Vorkommen"].split(",") if v.endswith("-Kind")), "")
    t = taufen.get(eid, {})
    for rolle, feld, vn, nn in (("Vater", "Father", t.get("Vater_Vorname"), t.get("Vater_Nachname")),
                                ("Mutter", "Mother", t.get("Mutter_Vorname"), t.get("Mutter_Nachname"))):
        if not prof.get(feld) and (nn or "").strip():
            pid_el = p.get("Vater_PID" if rolle == "Vater" else "Mutter_PID", "")
            out.append({"WikiTree_ID": p["WikiTree_ID"], "Person": f"{p['Vorname']} {p['Nachname']}", "fehlt": rolle,
                        "laut_Kirchenbuch": f"{vn} {nn}".strip(), "Eltern_WikiTree": pers.get(pid_el, {}).get("WikiTree_ID", ""),
                        "Quelle": eid, "Link": t.get("Link", "")})
    time.sleep(0.5)
with open(os.path.join(D, "wikitree_ergaenzungen.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["WikiTree_ID", "Person", "fehlt", "laut_Kirchenbuch", "Eltern_WikiTree", "Quelle", "Link"], delimiter=";")
    w.writeheader(); w.writerows(out)
ohne = sum(1 for p in pers.values() if not p.get("WikiTree_ID") and p["Taufe"])
print(f"bestätigte Profile: {sum(1 for p in pers.values() if p.get('WikiTree_ID'))}, fehlende Eltern-Verknüpfungen: {len(out)}, Täuflinge ohne Profil: {ohne}")
for z in out: print(z["WikiTree_ID"], z["fehlt"], z["laut_Kirchenbuch"])
