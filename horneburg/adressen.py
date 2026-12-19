#!/usr/bin/env python3
"""Adressen und Wohnorte der Horneburger Familien.

Sammelt jede Nennung einer Wohnadresse aus Kirchenbuch, Standesamt und dem
Einwohnerbuch 1939 und hängt, wo das OFB den Eintrag schon einer Person zuordnet,
deren Personennummer (PID) und Familie (FID) an. Ergebnis:

  adressen.csv           eine Zeile je Nennung (Quelle, Rolle, Name, PID, Adresse)
  adressen_haeuser.csv   eine Zeile je Adresse mit Zeitraum und Familiennamen
  adressen_ort_offen.csv Ortsangaben aus den Kirchenbüchern, die keinem Ortsteil
                         aus ortsteile.csv zugeordnet sind (Prüfliste)

Ebenen (mit Jörg abgestimmt, getrennt gehalten, keine Konkordanz):
  No. domus     Hausnummern KB005 1808-1815
  Hausnummer    „Horneburg Nr. …“ im Standesamt (bis etwa 1910)
  Straße        Straße und Hausnummer (ab 1910, Einwohnerbuch 1939)
  Ortsteil      Dorf, Bauerschaft oder Ortsteil laut ortsteile.csv

Die Adresse steht in Adresse_Quelle wörtlich, Strasse und Hausnr sind nur
für die Auswertung vereinheitlicht. Personen aus dem Einwohnerbuch 1939 sind
noch nicht mit dem OFB verknüpft (PID leer).
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

HIER = Path(__file__).resolve().parent


def lies(name):
    with open(HIER / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def schreibe(name, zeilen, felder):
    for z in zeilen:
        for k in felder:
            z[k] = str(z.get(k, "") or "").replace(";", ",")
    with open(HIER / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(zeilen)


# ---------------------------------------------------------------- OFB-Index
def ofb_index():
    personen = lies("ofb_personen.csv")
    familien = {f["FID"]: f for f in lies("ofb_familien.csv")}
    taufe, tod, heirat = {}, defaultdict(list), defaultdict(list)
    for p in personen:
        if p["Taufe_ID"]:
            taufe[p["Taufe_ID"]] = p
        for t in p["Tod_ID"].split(","):
            if t.strip():
                tod[t.strip()].append(p)
        for h in re.findall(r"\(([A-Z]{3}_[^)\s]+)\)", p["Heiraten"]):
            heirat[h].append(p)
    return {p["PID"]: p for p in personen}, familien, taufe, tod, heirat


def name(p):
    return f"{p['Vorname']} {p['Familienname']}".strip() if p else ""


def ehepartner(p, pers, familien):
    """Ehepartner nur, wenn die Person genau eine Ehe im OFB hat."""
    ehen = [f for f in p["Ehe_Familien"].split(",") if f.strip()] if p else []
    if len(ehen) != 1 or ehen[0].strip() not in familien:
        return None
    f = familien[ehen[0].strip()]
    andere = f["Frau"] if f["Mann"] == p["PID"] else f["Mann"]
    return pers.get(andere)


# ---------------------------------------------------------------- Muster
STRASSEN = r"(?:Hauptstraße|Kreuzstraße|Im Ort|Am breiten Teich|Grenzstraße|Schulstraße|Hagemerweg|Hagemerstraße|Hagemer Straße|Ortstraße|Kirchhofstraße|Hochstraße|Suderwicher ?[Ss]tra(?:ße|\.)|Suderwicherstraße)"
RE_STRASSE = re.compile(STRASSEN + r"\s*(\d+\s*[a-z]?)\b")
RE_NR = re.compile(r"(?:Dorf\s+)?Horneburg[,\s]*(?:Haus\s*)?N[or]\.?\s*(\d+(?:\s+\d/\d|/\d+|\s?[a-z]\b)?)")
RE_DOMUS = re.compile(r"No\.?\s*(?:domus\s*:?\s*)?(\d+(?:\s?[A-Z]\b)?|Schafstall)")
RE_DOMUNCULA = re.compile(r"in domuncula ad No\.?\s*(\d+)")


def strasse_norm(s):
    s = re.sub(r"Suderwicher ?[Ss]tra(?:ße|\.)|Suderwicherstraße", "Suderwicher Straße", s)
    return s.replace("Hagemerstraße", "Hagemer Straße")


def abschnitt(text, pos):
    """Text vom letzten Trennzeichen (; oder Klammer auf) bis zur Fundstelle."""
    a = max(text.rfind(";", 0, pos), text.rfind("(", 0, pos), text.rfind("„", 0, pos))
    return text[a + 1:pos]


def adressen_im_text(text, feld_ist_ort):
    """Hausnummern und Straßen in Horneburg aus einem Textfeld des Standesamts."""
    funde = []
    for m in RE_NR.finditer(text):
        funde.append(("Hausnummer", "", re.sub(r"\s+", " ", m.group(1)), m.group(0)))
    for m in RE_STRASSE.finditer(text):
        vor = abschnitt(text, m.start())
        if "Horneburg" in vor or (feld_ist_ort and text.startswith("Horneburg") and not re.search(
                r"Waltrop|Datteln|Henrichenburg|Bochum|Erkenschwick|Recklinghausen", vor)):
            strasse = m.group(0)[: m.start(1) - m.start()].strip()
            funde.append(("Straße", strasse_norm(strasse), m.group(1).replace(" ", ""), m.group(0)))
    return funde


def ortsteile():
    return [(re.compile(r"\b" + z["Muster"] + r"\b"), z["Ortsteil"]) for z in lies("ortsteile.csv")]


def ortsteil_im_text(text, muster):
    """Ortsteile in einem Kirchenbuchfeld; Abschnitte mit Pfarre/Kirchspiel gelten als unklar."""
    treffer, offen = [], []
    for teil in re.split(r"[;]", text):
        teil = teil.strip()
        if not teil:
            continue
        gef = None
        pfarrei = re.search(r"Pfarr|parochi|Kirchspiel|Kirspel", teil)
        for rx, ort in muster:
            m = rx.search(teil)
            if m and not (pfarrei and ort == "Horneburg"):
                gef = (ort, teil, "?" in teil[m.end():m.end() + 1])
                break
        if gef:
            treffer.append(gef)
        elif re.search(r"\b(?:in|zu|aus|ex|von|auf|tho|zum|zur|bei|Pfarr\w*|parochi\w*|Kirchspiel|Kirspel)\b", teil):
            offen.append(teil)
    return treffer, offen


def jahr(*werte):
    for w in werte:
        m = re.search(r"(1[5-9]\d\d)", w or "")
        if m:
            return m.group(1)
    return ""


# ---------------------------------------------------------------- Sammeln
def main():
    pers, familien, taufe, tod, heirat = ofb_index()
    muster = ortsteile()
    zeilen, offen = [], defaultdict(list)

    def neu(quelle, r, datum, rolle, name_quelle, p=None, fid="", ebene="", strasse="", hausnr="",
            ort="", adr="", unsicher="", nn=""):
        zeilen.append({"Familienname": (p["Familienname"] if p else "") or nn,
            "Quelle_ID": r["ID"], "Quelle": quelle, "Datum": datum, "Jahr": jahr(datum),
            "Rolle": rolle, "Name_Quelle": name_quelle, "PID": p["PID"] if p else "", "OFB_Name": name(p),
            "FID": fid, "Ebene": ebene, "Ort": ort or ("Horneburg" if ebene in ("Hausnummer", "Straße", "No. domus") else ""),
            "Strasse": strasse, "Hausnr": hausnr, "Adresse_Quelle": adr, "Unsicher": unsicher,
            "Link": r.get("Link", ""), "Ausschnitt": r.get("Ausschnitt", "")})

    # --- Standesamt Sterbefälle
    for r in lies("standesamt_sterbefaelle.csv"):
        p = (tod.get(r["ID"]) or [None])[0]
        fid = p["Eltern_Familie"] if p else ""
        d = r["Datum_Tod_ISO"] or r["Datum_Anzeige"]
        verst = f"{r['VN']} {r['NN']}".strip()
        felder = [("Wohnort", "Verstorbene(r), Wohnort", verst, p, ""),
                  ("Sterbeort", "Verstorbene(r), Sterbeort", verst, p, ""),
                  ("Geburtsdatum_Geburtsort", "Verstorbene(r), Geburtsort", verst, p, ""),
                  ("Eltern", "Eltern", r["Eltern"], None, fid),
                  ("Ehepartner", "Ehepartner", r["Ehepartner"], ehepartner(p, pers, familien), ""),
                  ("Anzeigender", "Anzeigende(r)", r["Anzeigender"].split("(")[0].strip(), None, "")]
        for feld, rolle, nm, pp, ff in felder:
            for ebene, st, nr, adr in adressen_im_text(r[feld], feld in ("Wohnort", "Sterbeort")):
                dd = jahr(r[feld]) if feld == "Geburtsdatum_Geburtsort" else d
                neu("Standesamt Sterbefall", r, dd, rolle, nm, pp, ff, ebene, st, nr, adr=adr, nn=r["NN"] if rolle.startswith("Verst") else "",
                    unsicher="J" if feld.split("_")[0] in r["Unsicher"] or "Hausnummer" in r["Unsicher"] else "")
        if not adressen_im_text(r["Wohnort"], True):
            for ort, teil, uns in ortsteil_im_text(r["Wohnort"], muster)[0]:
                neu("Standesamt Sterbefall", r, d, "Verstorbene(r), Wohnort", verst, p, "", "Ortsteil",
                    ort=ort, adr=teil, nn=r["NN"], unsicher="J" if uns else "")

    # --- Standesamt Heiraten
    for r in lies("standesamt_heiraten.csv"):
        paar = heirat.get(r["ID"], [])
        br = next((x for x in paar if x["Geschlecht"] == "m"), None)
        bt = next((x for x in paar if x["Geschlecht"] == "w"), None)
        d = r["Datum_ISO"]
        for feld, rolle, nm, pp, nachn in (("Br_Wohnort", "Bräutigam", f"{r['Br_VN']} {r['Br_NN']}", br, r["Br_NN"]),
                                    ("Braut_Wohnort", "Braut", f"{r['Braut_VN']} {r['Braut_NN']}", bt, r["Braut_NN"]),
                                    ("Br_Eltern", "Eltern des Bräutigams", r["Br_Eltern"], None, ""),
                                    ("Braut_Eltern", "Eltern der Braut", r["Braut_Eltern"], None, ""),
                                    ("Zeugen", "Zeuge", r["Zeugen"], None, "")):
            fid = ""
            if feld.endswith("Eltern"):
                kind = br if feld == "Br_Eltern" else bt
                fid = kind["Eltern_Familie"] if kind else ""
            for ebene, st, nr, adr in adressen_im_text(r[feld], feld.endswith("Wohnort")):
                neu("Standesamt Heirat", r, d, rolle, nm.strip(), pp, fid, ebene, st, nr, adr=adr, nn=nachn)
            if feld.endswith("Wohnort") and not adressen_im_text(r[feld], True):
                for ort, teil, uns in ortsteil_im_text(r[feld], muster)[0]:
                    neu("Standesamt Heirat", r, d, rolle, nm.strip(), pp, "", "Ortsteil", ort=ort, adr=teil, nn=nachn,
                        unsicher="J" if uns else "")

    # --- Kirchenbuch Taufen (Wohnort der Familie)
    for r in lies("taufen.csv"):
        if r["Signatur"] == "KB014":
            continue
        kind = taufe.get(r["ID"])
        fam = familien.get(kind["Eltern_Familie"]) if kind else None
        vater = pers.get(fam["Mann"]) if fam else None
        nm = f"{r['Vater_Vorname']} {r['Vater_Nachname']}".strip()
        d = r["Datum_ISO"]
        m = RE_DOMUNCULA.search(r["Vater_Ort_Hof"])
        if m:
            neu("Kirchenbuch Taufe", r, d, "Vater (Familie)", nm, vater, fam["FID"] if fam else "", ebene="No. domus", nn=r["Vater_Nachname"],
                hausnr=m.group(1), adr=r["Vater_Ort_Hof"])
        for m in RE_DOMUS.finditer(r["Bemerkung"]) if "domus" in r["Bemerkung"] else []:
            neu("Kirchenbuch Taufe", r, d, "Vater (Familie)", nm, vater, fam["FID"] if fam else "", ebene="No. domus", nn=r["Vater_Nachname"],
                hausnr=m.group(1), adr=m.group(0))
        tr, of = ortsteil_im_text(r["Vater_Ort_Hof"], muster)
        for ort, teil, uns in tr:
            neu("Kirchenbuch Taufe", r, d, "Vater (Familie)", nm, vater, fam["FID"] if fam else "", ebene="Ortsteil", nn=r["Vater_Nachname"],
                ort=ort, adr=teil, unsicher="J" if uns or "Vater_Ort_Hof" in r["Unsicher"] else "")
        if r["Vater_Ort_Hof"] and not tr and not m:
            offen[r["Vater_Ort_Hof"]].append(r["ID"])

    # --- Kirchenbuch Sterbefälle
    for r in lies("sterbefaelle.csv"):
        if r["Signatur"] == "KB014":
            continue
        p = (tod.get(r["ID"]) or [None])[0]
        nm = f"{r['VN']} {r['NN']}".strip()
        d = r["Datum_Tod"] or r["Datum_Begraebnis"]
        txt = r["Stand_Beruf_Ort"]
        if r["Signatur"] == "KB005":
            for m in RE_DOMUS.finditer(txt):
                neu("Kirchenbuch Sterbefall", r, d, "Verstorbene(r)", nm, p, "", "No. domus", hausnr=m.group(1), nn=r["NN"],
                    adr=m.group(0))
        tr, of = ortsteil_im_text(txt, muster)
        for ort, teil, uns in tr:
            neu("Kirchenbuch Sterbefall", r, d, "Verstorbene(r)", nm, p, "", "Ortsteil", ort=ort, adr=teil, nn=r["NN"],
                unsicher="J" if uns or "Stand_Beruf_Ort" in r["Unsicher"] else "")
        for t in of:
            if not RE_DOMUS.search(t):
                offen[t].append(r["ID"])

    # --- Kirchenbuch Heiraten (Herkunft)
    for r in lies("heiraten.csv"):
        paar = heirat.get(r["ID"], [])
        d = r["Datum_ISO"]
        for feld, rolle, nm, g, nachn in (("Br_Herkunft_Stand", "Bräutigam (Herkunft)", f"{r['Br_VN']} {r['Br_NN']}", "m", r["Br_NN"]),
                                          ("Braut_Herkunft_Stand", "Braut (Herkunft)", f"{r['Braut_VN']} {r['Braut_NN']}", "w", r["Braut_NN"])):
            pp = next((x for x in paar if x["Geschlecht"] == g), None)
            tr, of = ortsteil_im_text(r[feld], muster)
            for ort, teil, uns in tr:
                neu("Kirchenbuch Heirat", r, d, rolle, nm.strip(), pp, "", "Ortsteil", ort=ort, adr=teil, nn=nachn,
                    unsicher="J" if uns or feld in r["Unsicher"] else "")
            for t in of:
                offen[t].append(r["ID"])

    # --- Einwohnerbuch 1939
    for datei, rolle in (("einwohnerbuch_1939.csv", "Bewohner (Straßenverzeichnis)"),
                         ("einwohnerbuch_1939_einwohner.csv", "Einwohner (Einwohnerverzeichnis)")):
        for r in lies(datei):
            adr = r.get("Adresse_Quelle") or f"{r['Strasse']} {r['Hausnr']}"
            neu("Einwohnerbuch 1939", r, "1939", rolle, f"{r['Vorname']} {r['Nachname']}".strip(), None, "",
                "Straße", strasse_norm(r["Strasse"]), r["Hausnr"], adr=adr, nn=r["Nachname"], unsicher="J" if r["Unsicher"] else "")

    # --- Ausgabe
    def hausnr_key(h):
        m = re.match(r"(\d+)(.*)", h)
        return (int(m.group(1)), m.group(2)) if m else (9999, h)

    ebenen = {"No. domus": 0, "Hausnummer": 1, "Straße": 2, "Ortsteil": 3}
    zeilen.sort(key=lambda z: (ebenen[z["Ebene"]], z["Ort"], z["Strasse"], hausnr_key(z["Hausnr"]), z["Jahr"], z["Quelle_ID"]))
    felder = ["Ebene", "Ort", "Strasse", "Hausnr", "Jahr", "Datum", "Quelle", "Quelle_ID", "Rolle", "Name_Quelle", "Familienname",
              "PID", "OFB_Name", "FID", "Adresse_Quelle", "Unsicher", "Link", "Ausschnitt"]
    schreibe("adressen.csv", zeilen, felder)

    haeuser = defaultdict(list)
    for z in zeilen:
        haeuser[(z["Ebene"], z["Ort"], z["Strasse"], z["Hausnr"])].append(z)
    hz = []
    for (eb, ort, st, nr), zz in haeuser.items():
        jahre = sorted(z["Jahr"] for z in zz if z["Jahr"])
        namen = defaultdict(set)
        for z in zz:
            if z["Rolle"].startswith(("Eltern", "Zeuge", "Anzeigende", "Ehepartner")):
                continue
            fam = z["Familienname"]
            if fam and z["Jahr"]:
                namen[fam].add(z["Jahr"])
        hz.append({"Ebene": eb, "Ort": ort, "Strasse": st, "Hausnr": nr,
                   "Von": jahre[0] if jahre else "", "Bis": jahre[-1] if jahre else "", "Nennungen": len(zz),
                   "Personen_OFB": len({z["PID"] for z in zz if z["PID"]}),
                   "Familiennamen": ", ".join(f"{n} ({min(j)}" + (f"–{max(j)})" if max(j) != min(j) else ")")
                                              for n, j in sorted(namen.items(), key=lambda x: min(x[1])))})
    hz.sort(key=lambda z: (ebenen[z["Ebene"]], z["Ort"], z["Strasse"], hausnr_key(z["Hausnr"])))
    schreibe("adressen_haeuser.csv", hz, ["Ebene", "Ort", "Strasse", "Hausnr", "Von", "Bis", "Nennungen",
                                          "Personen_OFB", "Familiennamen"])

    oz = [{"Ortsangabe": t, "Anzahl": len(ids), "Beispiele": ", ".join(ids[:5])}
          for t, ids in sorted(offen.items(), key=lambda x: -len(x[1]))]
    schreibe("adressen_ort_offen.csv", oz, ["Ortsangabe", "Anzahl", "Beispiele"])

    from collections import Counter
    print(len(zeilen), "Nennungen ->", "adressen.csv")
    for eb, n in sorted(Counter(z["Ebene"] for z in zeilen).items(), key=lambda x: ebenen[x[0]]):
        print(f"  {eb}: {n} Nennungen, {sum(1 for h in hz if h['Ebene'] == eb)} Adressen, "
              f"mit PID {sum(1 for z in zeilen if z['Ebene'] == eb and z['PID'])}")
    print(len(hz), "Adressen -> adressen_haeuser.csv;", len(oz), "offene Ortsangaben -> adressen_ort_offen.csv")


if __name__ == "__main__":
    main()
