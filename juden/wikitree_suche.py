#!/usr/bin/env python3
"""WikiTree-Suche für das Zivilregister der Israeliten (LAV NRW OWL, P 8 Nr. 30).

  python3 wikitree_suche.py
     sucht je Familienname (NAMEN) in drei Zeitfenstern (1740-1860) über die öffentliche
     WikiTree-API (searchPerson) und behält Profile, deren Geburts- oder Sterbeort in der
     Umgebung liegt (ORTE) oder die keinen Ort haben.
     -> wikitree_kandidaten_wt.csv  (NUR LOKAL, .gitignore: WikiTree erlaubt Kopien der
        Profilangaben nur für die eigene Forschung)

Eingecheckt wird nur die Zuordnung JUD-ID -> WikiTree-ID mit Link (wikitree_abgleich.csv).
API-Doku: https://github.com/wikitree/wikitree-api/blob/main/searchPerson.md
"""
import csv, json, os, time, urllib.parse, urllib.request

API = "https://api.wikitree.com/api.php"
APP_ID = "OFB_Horneburg"
R = os.path.dirname(os.path.abspath(__file__))
AUS = os.path.join(R, "wikitree_kandidaten_wt.csv")
FELDER = "Id,Name,FirstName,MiddleName,LastNameAtBirth,LastNameCurrent,BirthDate,BirthLocation,DeathDate,DeathLocation,Father,Mother"
# Familien- und Vatersnamen aus dem Register (Schreibvarianten einzeln)
NAMEN = ["Rosenthal", "Cosmann", "Cossmann", "Kosmann", "Levy", "Levi", "Löwenberg", "Loewenberg",
         "Heimann", "Heymann", "Schluckebier", "Samuel", "Mendel", "Salomon", "Herz", "Hertz",
         "Abraham", "Cain", "Kain", "Kahn", "Cahn", "Kufels", "Leser", "Eisendrath", "Joel",
         "Marcus", "Markus", "Philipp", "Isaak", "Jacob", "Bonheur", "Steinmetz", "Jonas", "Lehmann"]
ORTE = ["datteln", "waltrop", "horneburg", "ahsen", "flaesheim", "recklinghausen", "dorsten",
        "haltern", "kettwig", "huckarde", "castrop", "dorstfeld", "mengede", "olfen", "lünen",
        "luenen", "dortmund", "marl", "herten", "bochum", "selm", "lüdinghausen", "dülmen"]
FENSTER = [1760, 1800, 1840]  # +-20 Jahre

def api(params):
    params = dict(params, appId=APP_ID, format="json")
    req = urllib.request.Request(API, data=urllib.parse.urlencode(params).encode(),
                                 headers={"User-Agent": "OFB-Abgleich"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def main():
    gesehen, out = set(), []
    for nn in NAMEN:
        n = 0
        for j in FENSTER:
            start = 0
            while True:
                q = {"action": "searchPerson", "LastName": nn, "BirthDate": f"{j}-01-01", "dateSpread": 20,
                     "dateInclude": "neither", "skipVariants": 1, "fields": FELDER, "limit": 100, "start": start}
                try:
                    block = api(q)[0]
                except Exception as e:
                    print(nn, j, "Fehler", e); break
                m = block.get("matches") or []
                for p in m:
                    if not p.get("Name") or p["Name"] in gesehen:
                        continue
                    orte = f"{p.get('BirthLocation') or ''} {p.get('DeathLocation') or ''}".lower()
                    if orte.strip() and not any(o in orte for o in ORTE):
                        continue
                    gesehen.add(p["Name"]); n += 1
                    out.append({"Suchname": nn, "WikiTree_ID": p["Name"],
                                "Name_WT": " ".join(x for x in (p.get("FirstName"), p.get("MiddleName"), p.get("LastNameAtBirth")) if x),
                                "Name_aktuell_WT": p.get("LastNameCurrent") or "",
                                "Geburt_WT": p.get("BirthDate") or "", "Geburtsort_WT": p.get("BirthLocation") or "",
                                "Tod_WT": p.get("DeathDate") or "", "Sterbeort_WT": p.get("DeathLocation") or "",
                                "Vater_Id_WT": p.get("Father") or "", "Mutter_Id_WT": p.get("Mother") or "",
                                "Link_WT": f"https://www.wikitree.com/wiki/{p['Name']}"})
                time.sleep(1)
                start += 100
                if start >= int(block.get("total") or 0) or start >= 500:
                    break
        print(f"{nn}: {n} Kandidaten", flush=True)
    with open(AUS, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter=";")
        w.writeheader(); w.writerows(out)
    print(f"{len(out)} Kandidaten -> {AUS} (nur lokal)")

if __name__ == "__main__":
    main()
