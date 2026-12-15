#!/usr/bin/env python3
"""OFB Horneburg – Arbeitswerkzeug (nur Python-Standardbibliothek).

Ablauf:
  1. python ofb.py personen     Taufen-CSV -> vorkommen.csv (jede Nennung einer Person)
  2. python ofb.py dubletten    vorkommen.csv -> dubletten_vorschlaege.csv
     -> in LibreOffice Spalte "Entscheidung" mit J oder N füllen, speichern (CSV, ; , UTF-8)
  3. python ofb.py zusammenfuehren   -> personen.csv + horneburg.ged (GEDCOM 5.5.1, UTF-8)

Alle CSV-Dateien: Trennzeichen Semikolon, UTF-8.
"""
import csv, sys, os, re, itertools
from collections import defaultdict

DIR = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(DIR, n)
TAUFEN = P("taufen.csv")
VORKOMMEN = P("vorkommen.csv")
VORSCHLAEGE = P("dubletten_vorschlaege.csv")
PERSONEN = P("personen.csv")
GEDCOM = P("horneburg.ged")

# ---------------------------------------------------------------- CSV-Helfer
def lesen(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))

def schreiben(pfad, zeilen, felder):
    with open(pfad, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(zeilen)

# ---------------------------------------------------------------- Normierung
# Rufname-Varianten -> Normform. Erweiterbar (vornamen_normen.csv: Variante;Norm).
VORNAMEN = {
    "joannes": "Johann", "johannes": "Johann", "johan": "Johann", "johann": "Johann", "jan": "Johann",
    "diederich": "Dietrich", "dietherich": "Dietrich", "diderich": "Dietrich", "dirich": "Dietrich", "theodor": "Dietrich",
    "gertrudis": "Gertrud", "gertrudt": "Gertrud", "gardrut": "Gertrud", "gertrud": "Gertrud", "trude": "Gertrud",
    "elisabeth": "Elisabeth", "elisabetha": "Elisabeth", "elsa": "Elisabeth", "liese": "Elisabeth",
    "catharina": "Katharina", "catharine": "Katharina", "katharina": "Katharina", "trina": "Katharina",
    "margaretha": "Margaretha", "margareta": "Margaretha", "grete": "Margaretha",
    "christoffel": "Christoph", "christopher": "Christoph", "christophorus": "Christoph", "christ.": "Christoph",
    "engell": "Engel", "engel": "Engel", "angela": "Engel",
    "mechtildt": "Mechthild", "mechtildis": "Mechthild", "mechthild": "Mechthild",
    "wilhelm": "Wilhelm", "wilhelmus": "Wilhelm", "herman": "Hermann", "hermannus": "Hermann", "hermann": "Hermann",
    "jorgen": "Jürgen", "jürgen": "Jürgen", "georg": "Jürgen", "georgius": "Jürgen",
    "petrus": "Peter", "peter": "Peter", "reiner": "Reiner", "reinerus": "Reiner",
    "jobst": "Jobst", "jodocus": "Jobst", "melchior": "Melchior", "vincent": "Vincenz", "vincentius": "Vincenz",
    "wessel": "Wessel", "anna": "Anna", "josina": "Josina", "sophia": "Sophia",
    # weibliche Formen eigens, sonst würde die Endung -a abgeschnitten (Johanna -> Johann, Theodora -> Dietrich)
    "johanna": "Johanna", "joanna": "Johanna", "joana": "Johanna", "johana": "Johanna", "theodora": "Theodora",
}
WEIBLICH = {"Gertrud", "Elisabeth", "Katharina", "Margaretha", "Engel", "Mechthild", "Anna", "Josina", "Sophia", "Agatha", "Maria", "Sibilla", "Clara", "Christina", "Gertrudis", "Helena", "Ursula", "Magdalena", "Agnes", "Lucia", "Barbara", "Adelheid", "Bernardina", "Johanna", "Theodora"}

def lade_zusatznormen():
    pfad = P("vornamen_normen.csv")
    if os.path.exists(pfad):
        for z in lesen(pfad):
            VORNAMEN[z["Variante"].strip().lower()] = z["Norm"].strip()

def sauber(s):
    return (s or "").replace("?", "").strip()

VORNAMEN.update({"joes": "Johann", "joan": "Johann", "joann": "Johann", "joannis": "Johann", "jois": "Johann",
                 "bartholdus": "Barthold", "bartholdi": "Barthold", "barthold": "Barthold",
                 "vincentius": "Vincenz", "vincent": "Vincenz", "henricus": "Heinrich", "henrich": "Heinrich",
                 "hinrich": "Heinrich", "theodorus": "Dietrich", "jodocus": "Jobst", "jobst": "Jobst",
                 "angela": "Engel", "engel": "Engel", "engell": "Engel", "agatha": "Agatha", "agata": "Agatha",
                 # Friedrich in allen Schreibungen (Jörg 12/2026, z. B. Wegmann: Heirat „Friedrich“ = Taufe „Friederich“)
                 "friedrich": "Friedrich", "friederich": "Friedrich", "friderich": "Friedrich", "friderick": "Friedrich",
                 "fridericus": "Friedrich", "friedericus": "Friedrich"})
BEKANNTE_VORNAMEN = set()  # wird aus den Taufen gefüllt (Kind/Vater/Mutter-Vornamen)

def vorname_token(t):
    t = t.lower().strip(".,;:?")
    if t in VORNAMEN:
        return VORNAMEN[t]
    for end in ("us", "is", "um", "i", "a", "o"):
        if len(t) > 5 and t.endswith(end) and t[: -len(end)] in VORNAMEN:
            return VORNAMEN[t[: -len(end)]]
    return t.capitalize()

_KURZ = None
def kurzformen():
    """Kurzformen aus vornamen_kurzformen.csv: normierter Name -> Menge normierter Vollformen (in beide Richtungen),
    z. B. Dina -> {Bernhardine, Gerhardina, ...}. Mehrdeutige Kurzformen (Lena = Helena oder Magdalena) gelten nur als
    vereinbar; ob eine Verknüpfung eindeutig ist, entscheidet weiter die Kandidatenprüfung."""
    global _KURZ
    if _KURZ is None:
        _KURZ = defaultdict(set)
        pfad = P("vornamen_kurzformen.csv")
        if os.path.exists(pfad):
            for z in lesen(pfad):
                k = vorname_token(z["Kurzform"].strip())
                for v in z["Vollformen"].split("|"):
                    v = vorname_token(v.strip())
                    if v and v != k:
                        _KURZ[k].add(v); _KURZ[v].add(k)
    return _KURZ

def vornamen_vereinbar(x, y):
    """zwei normierte Einzelnamen gleich oder als Kurz-/Vollform bekannt"""
    return x == y or y in kurzformen().get(x, ())

def vorname_norm(v):
    """alle Vornamen normiert, z.B. 'Joes Theodorus' -> 'Johann Dietrich'"""
    return " ".join(vorname_token(t) for t in re.split(r"\s+", sauber(v)) if t)

GESCHL_KIND = {}  # erster Vorname -> Geschlecht laut Täuflingen
def geschlecht_aus_vorname(vn):
    erster = vorname_token(sauber(vn).split()[0]) if sauber(vn) else ""
    if not erster:
        return ""
    if erster in GESCHL_KIND:
        return GESCHL_KIND[erster]
    return "w" if erster in WEIBLICH else "m"

def ist_vorname(t):
    t0 = t.lower().strip(".,;:?")
    return t0 in VORNAMEN or t0 in BEKANNTE_VORNAMEN

def koelner_phonetik(wort):
    """Kölner Phonetik (Postel 1969) – Lautcode für Nachnamen-Vergleich."""
    w = sauber(wort).lower()
    w = w.replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "s")
    w = re.sub(r"[^a-z]", "", w)
    if not w:
        return ""
    codes = []
    for i, c in enumerate(w):
        vor = w[i - 1] if i > 0 else ""
        nach = w[i + 1] if i + 1 < len(w) else ""  # leerer String: Python wertet "" in "xyz" als wahr, daher unten "nach and …"
        if c in "aeijouy": k = "0"
        elif c == "h": k = ""
        elif c == "b": k = "1"
        elif c == "p": k = "3" if nach == "h" else "1"
        elif c in "dt": k = "8" if nach and nach in "csz" else "2"
        elif c in "fvw": k = "3"
        elif c in "gkq": k = "4"
        elif c == "c":
            if i == 0: k = "4" if nach and nach in "ahkloqrux" else "8"
            else: k = "8" if vor in "sz" or not nach or nach not in "ahkoqux" else "4"
        elif c == "x": k = "8" if vor and vor in "ckq" else "48"
        elif c == "l": k = "5"
        elif c in "mn": k = "6"
        elif c == "r": k = "7"
        elif c in "sz": k = "8"
        else: k = ""
        codes.append(k)
    s = "".join(codes)
    s = re.sub(r"(.)\1+", r"\1", s)
    return s[0] + s[1:].replace("0", "") if s else ""

ZUSATZ = {"junior", "jun", "jun.", "iunior", "iun", "senior", "sen", "sen.", "jr", "sr"}
def stamm(nn):
    """letztes Namenswort ohne Zusätze wie junior/senior"""
    w = [x for x in sauber(nn).split() if x.lower() not in ZUSATZ]
    if not w:
        return ""
    x = w[-1]
    # Genitiv-/weibliches -s bzw. -sche abwerfen (Schluters -> Schluter, Mollersche -> Moller)
    for end in ("sche", "s"):
        if len(x) > 4 and x.lower().endswith(end) and not x.lower().endswith("ss"):
            return x[: -len(end)]
    return x

def generation(nn):
    t = (nn or "").lower()
    return "jun" if re.search(r"\bi?jun", t) else ("sen" if re.search(r"\bsen", t) else "")

def jahr(iso):
    m = re.match(r"(\d{4})", iso or "")
    return int(m.group(1)) if m else None

def zerlege_name(text):
    """'Johan Schulte zu Meckinghoven?' -> (Vorname, Nachname, Ort, unsicher)"""
    t = (text or "").strip()
    unsicher = "?" in t
    ort = ""
    m = re.search(r"\s+zu[mr]?\s+(.+)$", t)
    if m:
        ort, t = m.group(1).strip(), t[: m.start()].strip()
    teile = t.split()
    # Titel am Anfang weglassen
    while teile and teile[0].lower().strip(".") in {"d", "dn", "dnus", "dna", "dns", "herr", "fraw", "frau", "rdus", "adm", "reverendissimus", "dr"}:
        teile = teile[1:]
    if not teile:
        return "", "", ort, unsicher
    n = 1
    while n < len(teile) - 1 and ist_vorname(teile[n]):
        n += 1
    return " ".join(teile[:n]), " ".join(teile[n:]), ort, unsicher

# ---------------------------------------------------------------- 1. Vorkommen
V_FELDER = ["VID", "Eintrag", "Rolle", "Vorname_Quelle", "Nachname_Quelle", "Ort_Hof", "Vorname_Norm",
            "Nachname_Code", "Geschlecht", "Ereignisjahr", "Datum_ISO", "Unsicher", "Bezug", "Partner", "Link"]

def partner(e, rolle):
    """Ehepartner aus demselben Eintrag als Vergleichsschlüssel (Vorname-Norm + Lautcode)"""
    if rolle == "Vater" and sauber(e.get("Mutter_Nachname")):
        vn, nn = e.get("Mutter_Vorname", ""), e["Mutter_Nachname"]
    elif rolle == "Mutter" and sauber(e.get("Vater_Nachname")):
        vn, nn = e.get("Vater_Vorname", ""), e["Vater_Nachname"]
    else:
        return ""
    return f"{vorname_norm(vn)}|{koelner_phonetik(stamm(nn))}"

def cmd_personen():
    lade_zusatznormen()
    out = []
    taufen = lesen(TAUFEN)
    for e in taufen:
        for f in ("Kind_Vorname", "Vater_Vorname", "Mutter_Vorname"):
            BEKANNTE_VORNAMEN.update(x.lower().strip(".,;:?") for x in (e.get(f) or "").split())
    BEKANNTE_VORNAMEN.discard("")
    zaehl = defaultdict(lambda: defaultdict(int))
    for e in taufen:
        if sauber(e.get("Kind_Vorname")) and e.get("Geschlecht") in ("m", "w"):
            zaehl[vorname_token(sauber(e["Kind_Vorname"]).split()[0])][e["Geschlecht"]] += 1
    for k, z in zaehl.items():
        GESCHL_KIND[k] = max(z, key=z.get)
    for e in taufen:
        eid, datum, link = e["ID"], e["Datum_ISO"], e.get("Link", "")
        kn_name = sauber(e["Vater_Nachname"])
        rollen = [
            ("Kind", e["Kind_Vorname"], kn_name, "", e["Geschlecht"], "Kind_Vorname" in e["Unsicher"]),
            ("Vater", e["Vater_Vorname"], e["Vater_Nachname"], e["Vater_Ort_Hof"], "m",
             "?" in e["Vater_Vorname"] + e["Vater_Nachname"]),
        ]
        if sauber(e.get("Mutter_Vorname")):
            rollen.append(("Mutter", e["Mutter_Vorname"], e["Mutter_Nachname"], "", "w", "?" in e["Mutter_Nachname"]))
        for i in (1, 2, 3):
            txt = e.get(f"Pate{i}", "")
            if sauber(txt):
                vn, nn, ort, uns = zerlege_name(txt)
                g = geschlecht_aus_vorname(vn)
                rollen.append((f"Pate{i}", vn, nn, ort, g, uns))
        for rolle, vn, nn, ort, g, uns in rollen:
            out.append({
                "VID": f"{eid}-{rolle}", "Eintrag": eid, "Rolle": rolle,
                "Vorname_Quelle": vn.strip(), "Nachname_Quelle": nn.strip(), "Ort_Hof": sauber(ort),
                "Vorname_Norm": vorname_norm(vn), "Nachname_Code": koelner_phonetik(stamm(nn)),
                "Geschlecht": g, "Ereignisjahr": jahr(datum) or "", "Datum_ISO": datum,
                "Unsicher": "ja" if uns else "", "Bezug": f"{eid}-Vater" if rolle == "Kind" else "",
                "Partner": partner(e, rolle), "Link": link,
            })
    schreiben(VORKOMMEN, out, V_FELDER)
    print(f"{len(out)} Vorkommen -> {VORKOMMEN}")

# ---------------------------------------------------------------- 2. Dubletten
MINDESTALTER = {"Vater": 18, "Mutter": 16, "Pate1": 14, "Pate2": 14, "Pate3": 14}
D_FELDER = ["Entscheidung", "Punkte", "VID_A", "Name_A", "Rolle_A", "Jahr_A", "VID_B", "Name_B", "Rolle_B",
            "Jahr_B", "Gruende", "Link_A", "Link_B"]

def geburtsfenster(v):
    """Grobes Fenster für das Geburtsjahr aus der Rolle (min, max)."""
    j = int(v["Ereignisjahr"]) if v["Ereignisjahr"] else None
    if j is None:
        return (None, None)
    if v["Rolle"] == "Kind":
        return (j - 1, j)
    a = MINDESTALTER.get(v["Rolle"], 14)
    return (j - 70, j - a)

def vergleiche(a, b):
    if a["Eintrag"] == b["Eintrag"]:
        return None
    if not a["Vorname_Norm"] or a["Vorname_Norm"] != b["Vorname_Norm"]:
        return None
    if not a["Nachname_Code"] or a["Nachname_Code"] != b["Nachname_Code"]:
        return None
    if a["Geschlecht"] and b["Geschlecht"] and a["Geschlecht"] != b["Geschlecht"]:
        return None
    ga, gb = generation(a["Nachname_Quelle"]), generation(b["Nachname_Quelle"])
    if ga and gb and ga != gb:
        return None
    lo1, hi1 = geburtsfenster(a)
    lo2, hi2 = geburtsfenster(b)
    if None not in (lo1, hi1, lo2, hi2) and (max(lo1, lo2) > min(hi1, hi2)):
        return None  # Lebensdaten unvereinbar (z.B. Kind 1658 = Pate 1660)
    punkte, gruende = 40, ["Vorname+Nachname-Lautcode gleich"]
    if sauber(a["Nachname_Quelle"]).lower() == sauber(b["Nachname_Quelle"]).lower():
        punkte += 15; gruende.append("Nachname identisch geschrieben")
    if a["Ort_Hof"] and a["Ort_Hof"] == b["Ort_Hof"]:
        punkte += 25; gruende.append(f"gleicher Hof/Ort {a['Ort_Hof']}")
    elif a["Ort_Hof"] and b["Ort_Hof"]:
        punkte -= 25; gruende.append("verschiedene Höfe/Orte")
    if a.get("Partner") and a.get("Partner") == b.get("Partner"):
        punkte += 30; gruende.append("gleicher Ehepartner")
    elif a.get("Partner") and b.get("Partner") and a["Partner"].split("|")[1] != b["Partner"].split("|")[1]:
        punkte -= 10; gruende.append("anderer Ehepartner (Witwer/zweite Ehe?)")
    if a["Rolle"] == b["Rolle"] == "Vater" and a["Ereignisjahr"] and b["Ereignisjahr"]:
        d = abs(int(a["Ereignisjahr"]) - int(b["Ereignisjahr"]))
        if d <= 25:
            punkte += 10; gruende.append(f"Vater, Abstand {d} J.")
    if a["Unsicher"] or b["Unsicher"]:
        punkte -= 15; gruende.append("Lesung unsicher")
    return punkte, " | ".join(gruende)

def cmd_dubletten():
    vk = lesen(VORKOMMEN)
    alt = {}
    if os.path.exists(VORSCHLAEGE):  # bereits getroffene Entscheidungen behalten
        for z in lesen(VORSCHLAEGE):
            alt[(z["VID_A"], z["VID_B"])] = z["Entscheidung"]
    nach_code = defaultdict(list)
    for v in vk:
        nach_code[(v["Vorname_Norm"], v["Nachname_Code"])].append(v)
    out = []
    for gruppe in nach_code.values():
        for a, b in itertools.combinations(gruppe, 2):
            r = vergleiche(a, b)
            if r:
                name = lambda v: f"{v['Vorname_Quelle']} {v['Nachname_Quelle']}".strip()
                out.append({"Entscheidung": alt.get((a["VID"], b["VID"]), ""), "Punkte": r[0],
                            "VID_A": a["VID"], "Name_A": name(a), "Rolle_A": a["Rolle"], "Jahr_A": a["Ereignisjahr"],
                            "VID_B": b["VID"], "Name_B": name(b), "Rolle_B": b["Rolle"], "Jahr_B": b["Ereignisjahr"],
                            "Gruende": r[1], "Link_A": a["Link"], "Link_B": b["Link"]})
    out.sort(key=lambda z: -int(z["Punkte"]))
    schreiben(VORSCHLAEGE, out, D_FELDER)
    print(f"{len(out)} Paar-Vorschläge -> {VORSCHLAEGE}  (Spalte Entscheidung: J/N)")
    schreibe_gruppen({v["VID"]: v for v in vk}, out)

def vertraeglich(vk, g1, g2):
    """Keine zwei Rollen aus demselben Eintrag, Geburtsfenster müssen sich überschneiden."""
    if {vk[x]["Eintrag"] for x in g1} & {vk[x]["Eintrag"] for x in g2}:
        return False
    alle = g1 + g2
    gens = {generation(vk[x]["Nachname_Quelle"]) for x in alle} - {""}
    if len(gens) > 1:
        return False  # junior und senior
    vj = [int(vk[x]["Ereignisjahr"]) for x in alle if vk[x]["Rolle"] in ("Vater", "Mutter") and vk[x]["Ereignisjahr"]]
    if vj and max(vj) - min(vj) > 30:
        return False  # Elternschaft über mehr als 30 Jahre: eher zwei Generationen
    aj = [int(vk[x]["Ereignisjahr"]) for x in alle if vk[x]["Ereignisjahr"]]
    if aj and max(aj) - min(aj) > 55:
        return False
    fenster = [geburtsfenster(vk[x]) for x in alle if vk[x]["Ereignisjahr"]]
    return not fenster or max(f[0] for f in fenster) <= min(f[1] for f in fenster)

GRUPPEN = P("dubletten_gruppen.csv")
G_FELDER = ["Entscheidung", "Gruppe", "Anzahl", "Namen", "Nennungen", "Punkte_min", "Punkte_max", "VIDs", "Link_erste"]
GRUPPEN_SCHWELLE = 55

def schreibe_gruppen(vk, paare):
    """Fasst starke Paare (>= Schwelle) widerspruchsfrei zu Personen-Gruppen zusammen."""
    alt = {}
    if os.path.exists(GRUPPEN):
        for z in lesen(GRUPPEN):
            alt[z["VIDs"]] = z["Entscheidung"]
    wurzel = {}
    mitgl = {}
    def finde(x):
        while wurzel.get(x, x) != x:
            x = wurzel[x]
        return x
    punkte = defaultdict(list)
    for z in paare:
        if int(z["Punkte"]) < GRUPPEN_SCHWELLE:
            continue
        a, b = finde(z["VID_A"]), finde(z["VID_B"])
        if a == b:
            punkte[a].append(int(z["Punkte"])); continue
        ga, gb = mitgl.get(a, [a]), mitgl.get(b, [b])
        if vertraeglich(vk, ga, gb):
            wurzel[a] = b
            mitgl[b] = gb + ga
            mitgl.pop(a, None)
            punkte[b] += punkte.pop(a, []) + [int(z["Punkte"])]
    out = []
    reihen = list(vk)
    for r, g in mitgl.items():
        g = sorted(g, key=reihen.index)
        vids = ",".join(g)
        namen = sorted({f"{vk[x]['Vorname_Quelle']} {vk[x]['Nachname_Quelle']}".strip() for x in g})
        nenn = "; ".join(f"{vk[x]['Rolle']} {vk[x]['Datum_ISO']}" + (f" ({vk[x]['Ort_Hof']})" if vk[x]['Ort_Hof'] else "") for x in g)
        pk = punkte.get(r, [0])
        out.append({"Entscheidung": alt.get(vids, ""), "Gruppe": "", "Anzahl": len(g), "Namen": " / ".join(namen),
                    "Nennungen": nenn, "Punkte_min": min(pk), "Punkte_max": max(pk), "VIDs": vids,
                    "Link_erste": vk[g[0]]["Link"]})
    out.sort(key=lambda z: (z["Namen"].split()[-1] if z["Namen"] else "", z["Namen"]))
    for n, z in enumerate(out, 1):
        z["Gruppe"] = f"G{n:04d}"
    schreiben(GRUPPEN, out, G_FELDER)
    print(f"{len(out)} Gruppen-Vorschläge ({sum(z['Anzahl'] for z in out)} Nennungen) -> {GRUPPEN}  (Entscheidung: J/N)")

# ---------------------------------------------------------------- 3. Zusammenführen + GEDCOM
P_FELDER = ["PID", "Vorname", "Nachname", "Geschlecht", "Taufe", "Ort_Hof", "Vater_PID", "Mutter_PID",
            "Vorkommen", "WikiTree_ID"]

def cmd_zusammenfuehren():
    vk = {v["VID"]: v for v in lesen(VORKOMMEN)}
    eltern = {}
    for v in vk.values():
        eltern[v["VID"]] = v["VID"]
    def finde(x):
        while eltern[x] != x:
            eltern[x] = eltern[eltern[x]]; x = eltern[x]
        return x
    mitglieder = {vid: [vid] for vid in vk}
    abgelehnt = []
    paare = []
    if os.path.exists(GRUPPEN):  # bestätigte Gruppen zuerst
        for z in lesen(GRUPPEN):
            if z["Entscheidung"].strip().upper() == "J":
                g = z["VIDs"].split(",")
                paare += [(g[0], x) for x in g[1:]]
    if os.path.exists(VORSCHLAEGE):
        for z in sorted(lesen(VORSCHLAEGE), key=lambda z: -int(z["Punkte"] or 0)):
            if z["Entscheidung"].strip().upper() == "J":
                paare.append((z["VID_A"], z["VID_B"]))
    for a, b in paare:
        if a in vk and b in vk:
                ra, rb = finde(a), finde(b)
                if ra == rb:
                    continue
                if vertraeglich(vk, mitglieder[ra], mitglieder[rb]):
                    eltern[ra] = rb
                    mitglieder[rb] += mitglieder.pop(ra)
                else:
                    abgelehnt.append(f"{a} + {b}")
    for a in abgelehnt:
        print("WIDERSPRUCH, nicht zusammengeführt (Lebensdaten/gleicher Eintrag):", a)
    gruppen = defaultdict(list)
    for vid in vk:
        gruppen[finde(vid)].append(vid)
    # stabile Personen-IDs: P0001 … in Reihenfolge des ersten Vorkommens
    alt_wt = {}
    if os.path.exists(PERSONEN):
        for z in lesen(PERSONEN):
            for vid in z["Vorkommen"].split(","):
                alt_wt[vid] = z.get("WikiTree_ID", "")
    reihen = sorted(gruppen.values(), key=lambda g: min(list(vk).index(x) for x in g))
    vid2pid, personen = {}, []
    for n, g in enumerate(reihen, 1):
        pid = f"P{n:04d}"
        for vid in g:
            vid2pid[vid] = pid
        kind = next((vk[x] for x in g if vk[x]["Rolle"] == "Kind"), None)
        best = kind or max((vk[x] for x in g), key=lambda v: (not v["Unsicher"], len(v["Nachname_Quelle"])))
        orte = sorted({vk[x]["Ort_Hof"] for x in g if vk[x]["Ort_Hof"]})
        personen.append({"PID": pid, "Vorname": best["Vorname_Quelle"], "Nachname": best["Nachname_Quelle"],
                         "Geschlecht": best["Geschlecht"], "Taufe": kind["Datum_ISO"] if kind else "",
                         "Ort_Hof": ", ".join(orte), "Vorkommen": ",".join(g),
                         "WikiTree_ID": next((alt_wt[x] for x in g if alt_wt.get(x)), "")})
    for p in personen:
        for vid in p["Vorkommen"].split(","):
            v = vk[vid]
            if v["Rolle"] == "Kind":
                eid = v["Eintrag"]
                p["Vater_PID"] = vid2pid.get(f"{eid}-Vater", "")
                p["Mutter_PID"] = vid2pid.get(f"{eid}-Mutter", "")
    schreiben(PERSONEN, personen, P_FELDER)
    schreibe_gedcom(personen, vk, vid2pid)
    print(f"{len(vk)} Vorkommen -> {len(personen)} Personen -> {PERSONEN}, {GEDCOM}")

def ged_datum(iso):
    """2024-03-05 -> 5 MAR 2024; 2024-03 -> ABT MAR 2024; 2024 -> ABT 2024 (Teildaten/unsicher)."""
    m = re.match(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", iso or "")
    if not m:
        return ""
    mons = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
    j, mo, t = m.groups()
    if t and "?" not in iso:
        return f"{int(t)} {mons[int(mo)-1]} {j}"
    if mo:
        return f"ABT {mons[int(mo)-1]} {j}"
    return f"ABT {j}"

def schreibe_gedcom(personen, vk, vid2pid):
    taufen = {e["ID"]: e for e in lesen(TAUFEN)}
    familien = {}
    for p in personen:
        if p.get("Vater_PID") or p.get("Mutter_PID"):
            key = (p.get("Vater_PID", ""), p.get("Mutter_PID", ""))
            familien.setdefault(key, []).append(p["PID"])
    fam_ids = {k: f"F{n:04d}" for n, k in enumerate(familien, 1)}
    L = ["0 HEAD", "1 SOUR OFB_HORNEBURG", "2 NAME OFB Horneburg Arbeitsdaten", "1 GEDC", "2 VERS 5.5.1",
         "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", "1 LANG German"]
    L += ["0 @S1@ SOUR", "1 TITL Kath. Kirchenbücher Horneburg, St. Maria Magdalena (Matricula)",
          "1 PUBL https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/"]
    for p in personen:
        L.append(f"0 @{p['PID']}@ INDI")
        L.append(f"1 NAME {p['Vorname']} /{sauber(p['Nachname'])}/")
        if p["Geschlecht"] in ("m", "w"):
            L.append("1 SEX " + ("M" if p["Geschlecht"] == "m" else "F"))
        if p["Taufe"]:
            vid = next(x for x in p["Vorkommen"].split(",") if vk[x]["Rolle"] == "Kind")
            e = taufen[vk[vid]["Eintrag"]]
            L += ["1 CHR", f"2 DATE {ged_datum(p['Taufe'])}", "2 PLAC Horneburg, Recklinghausen, Westfalen",
                  "2 SOUR @S1@", f"3 PAGE {e['Signatur']}, Bild {e['Matricula_Bild']}, S. {e['KB_Seite']}: {e['Datum_Quelle']}",
                  f"3 NOTE {e.get('Link','')}"]
        for vid in p["Vorkommen"].split(","):
            v = vk[vid]
            if v["Rolle"].startswith("Pate"):
                kind_pid = vid2pid.get(f"{v['Eintrag']}-Kind", "")
                L += ["1 ASSO @" + kind_pid + "@", "2 RELA Taufpate"]
            if v["Ort_Hof"]:
                L += ["1 RESI", f"2 DATE {v['Ereignisjahr']}", f"2 PLAC {v['Ort_Hof']}"]
        if any(vk[x]["Unsicher"] for x in p["Vorkommen"].split(",")):
            L.append("1 NOTE Lesung unsicher – am Original prüfen")
        for k, fid in fam_ids.items():
            if p["PID"] in k:
                L.append(f"1 FAMS @{fid}@")
            if p["PID"] in familien[k]:
                L.append(f"1 FAMC @{fid}@")
    for k, fid in fam_ids.items():
        L.append(f"0 @{fid}@ FAM")
        if k[0]: L.append(f"1 HUSB @{k[0]}@")
        if k[1]: L.append(f"1 WIFE @{k[1]}@")
        for c in familien[k]:
            L.append(f"1 CHIL @{c}@")
    L.append("0 TRLR")
    with open(GEDCOM, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\n".join(L) + "\n")

if __name__ == "__main__":
    befehle = {"personen": cmd_personen, "dubletten": cmd_dubletten, "zusammenfuehren": cmd_zusammenfuehren}
    if len(sys.argv) < 2 or sys.argv[1] not in befehle:
        print(__doc__); sys.exit(1)
    befehle[sys.argv[1]]()
