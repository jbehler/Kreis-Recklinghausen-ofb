#!/usr/bin/env python3
"""WikiTree-Abgleich für das OFB Horneburg (nur Python-Standardbibliothek).

  python wikitree.py suchen        personen.csv -> wikitree_treffer.csv (öffentliche WikiTree-API)
     -> in LibreOffice Spalte "Entscheidung": J = diese WikiTree-ID ist dieselbe Person
     Die Profilangaben von WikiTree (Name, Geburt, Geburtsort, Tod) stehen nur in der lokalen
     Datei wikitree_treffer_wt.csv (nicht eingecheckt): Die WikiTree-Bedingungen (§ 6) erlauben
     Kopien nur für die eigene Forschung, nicht die Veröffentlichung. Eingecheckt werden nur
     unsere Angaben, die WikiTree-ID und der Link.
  python wikitree.py uebernehmen   bestätigte IDs -> Spalte WikiTree_ID in personen.csv
  python wikitree.py profiltexte   Personen ohne WikiTree_ID -> wikitree_neue_profile.txt

API-Doku: https://github.com/wikitree/wikitree-api (searchPerson, getProfile)
Hinweis: Profile mit Geburt vor 1700 darf man auf WikiTree erst nach der
Pre-1700-Selbstzertifizierung anlegen, und nur mit Originalquelle.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ofb import lesen, schreiben, P, PERSONEN, VORKOMMEN, TAUFEN, vorname_norm, sauber

API = "https://api.wikitree.com/api.php"
APP_ID = "OFB_Horneburg"
TREFFER = P("wikitree_treffer.csv")
TREFFER_WT = P("wikitree_treffer_wt.csv")  # nur lokal (.gitignore), siehe oben
NEU = P("wikitree_neue_profile.txt")
FELDER = "Id,Name,FirstName,MiddleName,LastNameAtBirth,BirthDate,BirthLocation,DeathDate,DeathLocation,Father,Mother"
T_FELDER = ["Entscheidung", "PID", "Name_OFB", "Jahr_OFB", "WikiTree_ID", "Link_WT"]
WT_FELDER = ["PID", "WikiTree_ID", "Name_WT", "Geburt_WT", "Geburtsort_WT", "Tod_WT", "Link_WT"]

def api(params):
    params = dict(params, appId=APP_ID, format="json")
    req = urllib.request.Request(API, data=urllib.parse.urlencode(params).encode(),
                                 headers={"User-Agent": "OFB-Horneburg-Abgleich"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))

def geburtsjahr_schaetzung(p, vk):
    if p["Taufe"]:
        return int(p["Taufe"][:4]), 1
    jahre = [int(vk[x]["Ereignisjahr"]) for x in p["Vorkommen"].split(",") if vk[x]["Ereignisjahr"]]
    return (min(jahre) - 35, 20) if jahre else (None, None)  # Erwachsene: grob, Spanne max. 20

def cmd_suchen():
    vk = {v["VID"]: v for v in lesen(VORKOMMEN)}
    alt = {}
    if os.path.exists(TREFFER):
        for z in lesen(TREFFER):
            alt[(z["PID"], z["WikiTree_ID"])] = z["Entscheidung"]
    out = []
    for p in lesen(PERSONEN):
        nn = sauber(p["Nachname"]).split()
        if p.get("WikiTree_ID") or not nn or not sauber(p["Vorname"]):
            continue
        if "--nur-taeuflinge" in sys.argv and not p["Taufe"]:
            continue
        ab = next((a.split("=")[1] for a in sys.argv if a.startswith("--ab=")), "")
        if ab and (p["Taufe"] or "0") < ab:
            continue
        j, spanne = geburtsjahr_schaetzung(p, vk)
        q = {"action": "searchPerson", "FirstName": vorname_norm(p["Vorname"]).split()[0], "LastName": nn[-1],
             "fields": FELDER, "limit": 20}
        if j:
            q.update(BirthDate=f"{j}-01-01", dateSpread=spanne, dateInclude="neither")
        try:
            antw = api(q)
        except Exception as e:
            print(f"{p['PID']}: Fehler {e}"); continue
        block = antw[0] if isinstance(antw, list) else antw
        for m in block.get("matches", []) or []:
            out.append({"Entscheidung": alt.get((p["PID"], m.get("Name", "")), ""), "PID": p["PID"],
                        "Name_OFB": f"{p['Vorname']} {p['Nachname']}", "Jahr_OFB": j or "",
                        "WikiTree_ID": m.get("Name", ""),
                        "Name_WT": " ".join(x for x in (m.get("FirstName"), m.get("MiddleName"), m.get("LastNameAtBirth")) if x),
                        "Geburt_WT": m.get("BirthDate", ""), "Geburtsort_WT": m.get("BirthLocation", ""),
                        "Tod_WT": m.get("DeathDate", ""), "Link_WT": f"https://www.wikitree.com/wiki/{m.get('Name','')}"})
        print(f"{p['PID']} {p['Vorname']} {p['Nachname']}: {len(block.get('matches') or [])} Treffer", flush=True)
        time.sleep(1)
    if any(a.startswith("--ab=") for a in sys.argv) and os.path.exists(TREFFER):
        alt_rows = lesen(TREFFER)
        neu_pids = {z["PID"] for z in out}
        out = [z for z in alt_rows if z["PID"] not in neu_pids] + out
        felder = [f for f in alt_rows[0].keys() if f not in WT_FELDER[2:6]] if alt_rows else T_FELDER
        for f in T_FELDER:
            if f not in felder: felder.append(f)
        schreiben(TREFFER, out, felder)
        if os.path.exists(TREFFER_WT):
            out = [z for z in lesen(TREFFER_WT) if z["PID"] not in neu_pids] + out
    else:
        schreiben(TREFFER, out, T_FELDER)
    schreiben(TREFFER_WT, out, WT_FELDER)
    print(f"-> {TREFFER} (WikiTree-Angaben nur lokal: {TREFFER_WT})")

def cmd_uebernehmen():
    ids = {z["PID"]: z["WikiTree_ID"] for z in lesen(TREFFER) if z["Entscheidung"].strip().upper() == "J"}
    pers = lesen(PERSONEN)
    for p in pers:
        if p["PID"] in ids:
            p["WikiTree_ID"] = ids[p["PID"]]
    schreiben(PERSONEN, pers, list(pers[0].keys()))
    print(f"{len(ids)} WikiTree-IDs übernommen")

MONATE = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
def de_datum(iso):
    """1658-01-20 -> 20. Januar 1658; Teildaten -> 'im Januar 1658' / 'um 1658' """
    t = iso.replace("?", "").split("-")
    if len(t) == 3:
        return f"{int(t[2])}. {MONATE[int(t[1])-1]} {t[0]}" + (" (?)" if "?" in iso else "")
    if len(t) == 2:
        return f"im {MONATE[int(t[1])-1]} {t[0]}"
    return f"um {t[0]}"

def quelle(e):
    return (f"<ref>Katholische Kirchengemeinde St. Maria Magdalena Horneburg, Taufbuch {e['Signatur']}, "
            f"S. {e['KB_Seite']}, Eintrag „{e['Datum_Quelle']}“; Digitalisat: [{e['Link']} Matricula, Bild {e['Matricula_Bild']}]</ref>")

def cmd_profiltexte():
    vk = {v["VID"]: v for v in lesen(VORKOMMEN)}
    taufen = {e["ID"]: e for e in lesen(TAUFEN)}
    pers = {p["PID"]: p for p in lesen(PERSONEN)}
    name = lambda pid: f"{pers[pid]['Vorname']} {pers[pid]['Nachname']}".replace("?", "") if pid in pers else ""
    kinder = {}
    for p in pers.values():
        for el in (p.get("Vater_PID"), p.get("Mutter_PID")):
            if el:
                kinder.setdefault(el, []).append(p["PID"])
    bloecke = [f"WikiTree – vorbereitete neue Profile (OFB Horneburg), erstellt {date.today()}\n"
               "Vor dem Anlegen: Dublettensuche auf WikiTree; für Geburt vor 1700 Pre-1700-Selbstzertifizierung nötig.\n"]
    for p in pers.values():
        if p.get("WikiTree_ID"):
            continue
        vks = [vk[x] for x in p["Vorkommen"].split(",")]
        if "--mit-paten" not in sys.argv and all(v["Rolle"].startswith("Pate") for v in vks):
            continue  # reine Paten nur auf Wunsch
        unsicher = any(v["Unsicher"] for v in vks)
        bio, refs = [], []
        kind = next((v for v in vks if v["Rolle"] == "Kind"), None)
        voll = name(p["PID"])
        if kind:
            e = taufen[kind["Eintrag"]]
            el = " und ".join(x for x in (name(p.get("Vater_PID")), name(p.get("Mutter_PID"))) if x)
            paten = [f"{v['Vorname_Quelle']} {v['Nachname_Quelle']}".replace("?", "").strip()
                     for v in vk.values() if v["Eintrag"] == kind["Eintrag"] and v["Rolle"].startswith("Pate")]
            bio.append(f"{voll} wurde {"am " if kind["Datum_ISO"].count("-")==2 else ""}{de_datum(kind['Datum_ISO'])} in Horneburg getauft"
                       + (f", {'Tochter' if p['Geschlecht']=='w' else 'Sohn'} von {el}" if el else "") + "."
                       + quelle(e) + (f" Taufpaten: {', '.join(paten)}." if paten else ""))
        for v in vks:
            if v["Rolle"] in ("Vater", "Mutter"):
                e = taufen[v["Eintrag"]]
                kn = name(next((k for k in kinder.get(p["PID"], []) if f"{v['Eintrag']}-Kind" in pers[k]["Vorkommen"]), ""))
                hof = f" ({v['Ort_Hof']})" if v["Ort_Hof"] else ""
                bio.append(f"{'Am ' if v['Datum_ISO'].count('-')==2 else ''}{de_datum(v['Datum_ISO'])} wurde {'sein' if v['Rolle']=='Vater' else 'ihr'} Kind {kn} in Horneburg getauft{hof}." + quelle(e))
            elif v["Rolle"].startswith("Pate"):
                e = taufen[v["Eintrag"]]
                kn = name(next((q["PID"] for q in pers.values() if f"{v['Eintrag']}-Kind" in q["Vorkommen"]), ""))
                bio.append(f"{'Am ' if v['Datum_ISO'].count('-')==2 else ''}{de_datum(v['Datum_ISO'])} {'war er Taufpate' if p['Geschlecht']=='m' else 'war sie Taufpatin'} von {kn}." + quelle(e))
        geb = f"{kind['Datum_ISO']} (Taufe)" if kind else "unbekannt"
        bloecke.append("\n".join([
            "=" * 70, f"{p['PID']}  {voll}" + ("   [LESUNG UNSICHER – erst am Original prüfen]" if unsicher else ""),
            f"Vorname(n): {p['Vorname']}", f"Geburtsname (LNAB): {sauber(p['Nachname'])}",
            f"Geschlecht: {'männlich' if p['Geschlecht']=='m' else 'weiblich' if p['Geschlecht']=='w' else '?'}",
            f"Geburt/Taufe: {geb}" + (", Horneburg, Recklinghausen, Westfalen, Deutschland" if kind else ""),
            f"Vater: {name(p.get('Vater_PID')) or '-'}   Mutter: {name(p.get('Mutter_PID')) or '-'}",
            "", "--- Biografie (zum Einfügen) ---", "== Biografie ==", *bio, "", "== Quellen ==", "<references />", ""]))
    with open(NEU, "w", encoding="utf-8") as f:
        f.write("\n".join(bloecke))
    print(f"{len(bloecke)-1} Profiltexte -> {NEU}")

if __name__ == "__main__":
    b = {"suchen": cmd_suchen, "uebernehmen": cmd_uebernehmen, "profiltexte": cmd_profiltexte}
    if len(sys.argv) < 2 or sys.argv[1] not in b:
        print(__doc__); sys.exit(1)
    b[sys.argv[1]]()
