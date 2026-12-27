#!/usr/bin/env python3
"""Erzeugt aus verknuepfungen_manuell.csv (Spalte Begruendung) Texte für WikiTree-Biografien.
python3 begruendung.py  -> wikitree_begruendungen.txt
Dazu Texte je WikiTree-Profil aus wikitree_profile_begruendungen.csv.
[[ID]] im Text wird zu einem <ref> mit Quellenangabe und Digitalisat-Link (Matricula bzw. DFG-Viewer/LAV NRW)."""
import csv, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import sta
L = lambda f: list(csv.DictReader(open(os.path.join(D, f), encoding="utf-8-sig"), delimiter=";"))
Q = {}
for t in L("taufen.csv"): t["_art"] = "T"; Q[t["ID"]] = t
for h in L("heiraten.csv"): h["_art"] = "H"; Q[h["ID"]] = h
for s in L("sterbefaelle.csv"): s["_art"] = "S"; Q[s["ID"]] = s
for h in sta.heiraten(): h["_art"] = "H"; Q[h["ID"]] = h
for s in sta.tode(): s["_art"] = "S"; Q[s["ID"]] = s
# Taufen anderer Pfarreien (Querverweise), sofern erfasst
PFARREI = {"DAT_": ("St. Amandus Datteln", "../datteln/taufen_datteln.csv"), "WAL_": ("St. Peter Waltrop", "../waltrop/taufen_waltrop.csv"),
           "AHS_": ("St. Marien Ahsen", "../ahsen/taufen_ahsen.csv")}
for kz, (_, f) in PFARREI.items():
    if os.path.exists(os.path.join(D, f)):
        for t in L(f): t["_art"] = "T"; Q.setdefault(t["ID"], t)
# Einträge anderer Pfarreien, im Original gelesen (auswaertige_eintraege.csv, z. B. Eickel EIK_, Brilon BRI_);
# erfasste Bücher (oben) haben Vorrang
if os.path.exists(os.path.join(D, "auswaertige_eintraege.csv")):
    for a in L("auswaertige_eintraege.csv"): a["_art"] = "A"; Q.setdefault(a["ID"], a)
# Dattelner Trauungen und Aufgebote zuletzt, die Einträge oben haben Vorrang
for h in L("../datteln/heiraten_datteln.csv"): h["_art"] = "H"; Q.setdefault(h["ID"], h)
FEHLT = []
MON = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
def dat(iso):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", iso or "")
    return f"{int(m[3])}. {MON[int(m[2])-1]} {m[1]}" if m else (iso or "")
def namen(*teile): return " ".join(t.strip() for t in teile if t and t.strip())
def inhalt(r):
    a = r["_art"]
    if a == "A":
        if r["Art"] == "Taufe":
            if not namen(r["Vater_VN"], r["Vater_NN"]):
                return (f"Taufe {namen(r['VN'], r['NN'])}, {dat(r['Datum_ISO'])}, "
                        f"Mutter {namen(r['Mutter_VN'], r['Mutter_NN'])}")
            return (f"Taufe {namen(r['VN'], r['NN'])}, {dat(r['Datum_ISO'])}, "
                    f"Eltern {namen(r['Vater_VN'], r['Vater_NN'])} und {namen(r['Mutter_VN'], r['Mutter_NN'])}")
        return f"{r['Art']} {namen(r['VN'], r['NN'])} und {namen(r['Partner_VN'], r['Partner_NN'])}, {dat(r['Datum_ISO'])}"
    if a == "T":
        return f"Taufe {r['Kind_Vorname']}, {dat(r['Datum_ISO'])}, Eltern {r['Vater_Vorname']} {r['Vater_Nachname']} und {r['Mutter_Vorname']} {r['Mutter_Nachname']}"
    if a == "H":
        return f"Heirat {r['Br_VN']} {r['Br_NN']} und {r['Braut_VN']} {r['Braut_NN']}, {dat(r['Datum_ISO'])}"
    return f"Sterbefall {r['VN']} {r['NN']}, {dat(r.get('Datum_Tod') or r.get('Datum_Begraebnis'))}"
def zitat(i):
    r = Q[i]
    if r["_art"] == "A":
        if r["Art"] == "Sterbeurkunde":
            return f"Standesamt {r['Ort']}, Sterbeurkunde Nr. {r['Nr']}. {r['Bemerkung']}"
        return (f"Katholische Kirchengemeinde {r['Pfarrei']} {r['Ort']}, Kirchenbuch {r['Signatur']}, Bild {int(r['Bild'])} Nr. {r['Nr']}: "
                f"{inhalt(r)}. Digitalisat: [{r['Link']} Matricula, Bild {int(r['Bild'])}]")
    if r.get("STA"):
        band = r["Signatur"].split("_")[-1]; art = "Sterberegister" if r["Signatur"].startswith("STA_S") else "Heiratsregister"
        jahr = (r.get("Datum_ISO") or r.get("Datum_Tod") or "")[:4]
        return (f"Standesamt Waltrop, {art} {jahr} Nr. {r['Nr']} (Nebenregister), Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13 Nr. {band}: "
                f"{inhalt(r)}. Digitalisat: [{r['Link']} DFG-Viewer, Bild {sta.bildnr(r['Bild'])}] (CC BY-SA 4.0)")
    bild = r.get("Matricula_Bild") or r.get("Bild")
    gemeinde = PFARREI.get(i[:4], ("St. Maria Magdalena Horneburg",))[0]
    return (f"Katholische Kirchengemeinde {gemeinde}, Kirchenbuch {r['Signatur']}, S. {r['KB_Seite']}: {inhalt(r)}. "
            f"Digitalisat: [{r['Link']} Matricula, Bild {int(bild)}]")
def wikitext(txt):
    gesehen = set()
    def ref(m):
        i = m.group(1)
        if i not in Q: FEHLT.append(i); return m.group(0)
        if i in gesehen: return f'<ref name="{i}" />'
        gesehen.add(i); return f'<ref name="{i}">{zitat(i)}</ref>'
    return re.sub(r"\s*\[\[([^\]]+)\]\]", ref, txt)
bloecke, fertig = [], set()
for r in L("verknuepfungen_manuell.csv"):
    b = (r.get("Begruendung") or "").strip()
    if not b or (r.get("Person"), b) in fertig: continue
    fertig.add((r.get("Person"), b))
    bloecke.append("\n".join(["=" * 78, f"Profil: {r.get('Person')}", "-" * 78,
                              "=== Identifizierung ===", wikitext(b), "", "(Quellenliste: <references /> unter == Quellen ==)", ""]))
# Begründungen je WikiTree-Profil (auch für automatisch verknüpfte Personen), wikitree_profile_begruendungen.csv
if os.path.exists(os.path.join(D, "wikitree_profile_begruendungen.csv")):
    for r in L("wikitree_profile_begruendungen.csv"):
        bloecke.append("\n".join(["=" * 78, f"Profil: {r['Person']} (WikiTree: {r['WikiTree_ID']})", "-" * 78,
                                  "=== Identifizierung ===", wikitext(r["Begruendung"].strip()), "",
                                  "(Quellenliste: <references /> unter == Quellen ==)", ""]))
if FEHLT:
    sys.exit("Quelle nicht gefunden (nichts geschrieben): " + ", ".join(sorted(set(FEHLT))))
out = os.path.join(D, "wikitree_begruendungen.txt")
open(out, "w", encoding="utf-8").write("WikiTree – Begründungen der Personen-Identifizierung (OFB Horneburg)\n"
    "Abschnitt '=== Identifizierung ===' in die Biografie kopieren (vor == Quellen ==).\n\n" + "\n".join(bloecke))
print(len(bloecke), "Begründungen ->", out)
