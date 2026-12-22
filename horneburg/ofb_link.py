#!/usr/bin/env python3
"""OFB Horneburg – Verknüpfung von Taufen, Heiraten und Sterbefällen zu Personen und Familien.

Eingaben: taufen.csv, heiraten.csv, sterbefaelle.csv (+ doppelt.csv über erfassung2csv.py schon berücksichtigt)
Ausgaben:
  ofb_personen.csv            eine Zeile je Person (Taufe, Heirat(en), Tod, Eltern-Familie)
  ofb_familien.csv            eine Zeile je Familie (Mann, Frau, Heirat, Kinder)
  verknuepfungen_auto.csv     alle automatisch gesetzten Verknüpfungen – Spalte Entscheidung: N = wieder trennen
  verknuepfung_vorschlaege.csv unsichere Kandidaten – Spalte Entscheidung: J = verknüpfen
  horneburg_ofb.ged           GEDCOM 5.5.1 (UTF-8) mit Familien, Taufe/Geburt, Heirat, Tod/Begräbnis, Quellen
KB014 (vermutlich Aldekerk) wird nicht verknüpft und nicht ins GEDCOM übernommen.
Paten und Trauzeugen stehen als Text am Ereignis, nicht als eigene Personen.
"""
import csv, os, re, sys
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ofb
from ofb import vorname_norm, koelner_phonetik, sauber, stamm

AUSGESCHLOSSEN = {"KB014"}
ofb.VORNAMEN.update({"elis": "Elisabeth", "elisab": "Elisabeth", "lisette": "Elisabeth", "joh": "Johann", "jois": "Johann",
    "wilh": "Wilhelm", "wilhelmus": "Wilhelm", "jos": "Joseph", "josephus": "Joseph", "joseph": "Joseph", "cath": "Katharina",
    "cathar": "Katharina", "mar": "Maria", "theod": "Dietrich", "henr": "Heinrich", "hch": "Heinrich", "heinr": "Heinrich",
    "heinrich": "Heinrich", "bern": "Bernhard", "bernh": "Bernhard", "bernard": "Bernhard", "bernardus": "Bernhard",
    "bernhard": "Bernhard", "ant": "Anton", "antonius": "Anton", "anton": "Anton", "gertr": "Gertrud", "christ": "Christoph",
    "franciscus": "Franz", "franz": "Franz", "francisca": "Franziska", "franziska": "Franziska", "adolphus": "Adolph",
    "adolf": "Adolph", "adolph": "Adolph", "hermannus": "Hermann", "gottfried": "Gottfried", "godfrid": "Gottfried",
    "gottfrid": "Gottfried", "godefridus": "Gottfried", "nicolaus": "Nikolaus", "nikolaus": "Nikolaus", "clara": "Klara",
    "bernardina": "Bernhardine", "bernadina": "Bernhardine", "bernardine": "Bernhardine", "sybilla": "Sibilla", "sibylla": "Sibilla",
    "wilhelmina": "Wilhelmine", "wilhelmine": "Wilhelmine", "vinzenz": "Vincenz", "vincenz": "Vincenz", "theresia": "Theresia", "agnes": "Agnes", "mechtild": "Mechthild"})
P = lambda n: os.path.join(D, n)
L = lambda f: list(csv.DictReader(open(P(f), encoding="utf-8-sig"), delimiter=";"))

# ------------------------------------------------------------ Hilfen
# „genannt“ auch in allen lateinischen Formen (condicta, condicti, condicto, condictae, dictus …) und „sive“ (oder)
LAT_GEN = r"(?:con)?dict(?:a|ae|i|o|us|um)?|cond\.?|sive"
GEN = re.compile(r"\s+(?:gen\.?|gt\.?|gnt\.?|genannt|genandt|" + LAT_GEN + r"|alias|vulgo|geb\.?|geborne|geborene|nata)\s+.*$", re.I)
def fam(nn):
    """Lautcode des Familiennamens (Teil vor 'genannt/alias/geb.')"""
    t = GEN.sub("", sauber(nn or ""))
    t = re.sub(r"\(.*?\)", "", t)
    return koelner_phonetik(stamm(t))

def vn1(vn):
    n = vorname_norm(vn or "")
    return n.split()[0] if n else ""

def vnall(vn):
    return vorname_norm(vn or "")

def vnset(vn):
    return set(vorname_norm(vn or "").split()) - {"Maria"} or set(vorname_norm(vn or "").split())

TAUFNAMEN_OHNE_RUF = {"Johann", "Johanna", "Maria", "Anna"}
def rufnamen(vn):
    """normierte Vornamen ohne die üblichen Taufnamen Johann/Maria/Anna (außer wenn nur diese da sind)"""
    alle = vorname_norm(vn or "").split()
    r = [x for x in alle if x not in TAUFNAMEN_OHNE_RUF]
    return set(r or alle)

def ruf_vergleich(a, b):
    """'gleich' (alle Rufnamen gleich), 'teil' (Überschneidung), 'anders' (keine Überschneidung)"""
    A, B = rufnamen(a), rufnamen(b)
    if not A or not B:
        return "anders"
    if A == B:
        return "gleich"
    return "teil" if A & B else "anders"

def vn_passt(a, b):
    """Vornamen passen, wenn sie mindestens einen (normierten) Namen teilen (Rufname!)"""
    A, B = set(vorname_norm(a or "").split()), set(vorname_norm(b or "").split())
    if not (A and B):
        return False
    gem = A & B
    if gem - {"Maria"}:
        return True
    # bekannte Kurzformen (vornamen_kurzformen.csv): Dina = Bernardina, Billa = Sibilla, Fritz = Friedrich
    if any(ofb.vornamen_vereinbar(x, y) for x in A - TAUFNAMEN_OHNE_RUF for y in B - TAUFNAMEN_OHNE_RUF):
        return True
    return "Maria" in gem and (A == {"Maria"} or B == {"Maria"})

def jahr(d):
    m = re.match(r"(\d{4})", d or "")
    return int(m.group(1)) if m else None

def alter_jahre(a):
    a = (a or "").lower().replace(",", ".").replace("½", ".5")
    if not a.strip():
        return None
    if re.search(r"infans|proles|kind\b|totgeb|stunde|tag|woche", a) and not re.search(r"\d+\s*(j|jahr|ann)", a):
        return 0.0
    m = re.search(r"(\d+(?:\.\d+)?)\s*(j|jahr|ann|a\b)", a)
    if m:
        return float(m.group(1))
    m = re.search(r"(\d+(?:\.\d+)?)\s*(m|monat)", a)
    if m:
        return float(m.group(1)) / 12
    m = re.match(r"\s*(\d+(?:\.\d+)?)\s*$", a)
    return float(m.group(1)) if m else None

STOP = {"des", "der", "dem", "den", "die", "und", "et", "von", "zu", "zum", "zur", "aus", "ex", "in", "ehefrau", "ehemann",
        "witwe", "witwer", "wittwe", "wwe", "uxor", "vidua", "viduus", "maritus", "relicta", "verst", "sel", "geb", "kind",
        "sohn", "tochter", "filius", "filia", "eheleute", "conjugum", "hinterl", "hinterlassene", "verw", "frau", "herrn", "herr"}
def name_aus_text(text):
    """grobe Zerlegung 'Ehefrau des Johann Wilhelm Schulte (verst.)' -> ('Johann Wilhelm', 'Schulte')"""
    text = re.split(r",|;|\bwohnhaft\b|\bwohnh\b|\bzuletzt\b", text or "")[0]   # Wohnort-Zusätze abschneiden
    t = re.sub(r"\(.*?\)|[„“\"?.,;:]", " ", text or "")
    w = [x for x in t.split() if x.lower() not in STOP and x[:1].isupper()]
    if not w:
        return "", ""
    kv = lambda x: x.lower() in ofb.VORNAMEN or x.lower() in ofb.BEKANNTE_VORNAMEN
    i0 = next((i for i, x in enumerate(w[:-1]) if kv(x)), 0)   # Stand/Beruf vor dem Vornamen überspringen
    w = w[i0:]
    # Vornamen = führende bekannte Vornamen
    n = 0
    while n < len(w) - 1 and (w[n].lower() in ofb.VORNAMEN or w[n].lower() in ofb.BEKANNTE_VORNAMEN):
        n += 1
    return " ".join(w[:n]), " ".join(w[n:])

def _kp(x):
    return koelner_phonetik(x)[:4]
def text_hat_vorname(text, vn):
    """kommt der (erste) Vorname vn im Text vor? (normiert, auch lat. Genitiv: Francisci, Annae, Joannis, auch als
    bekannte Kurzform, z. B. Taufe Vater „Fritz“ = Heirat „Friedrich“, mit Jörg abgestimmt 12/2026)"""
    if not text or not vn:
        return False
    for x in re.split(r"[\s,&;()]+", sauber(text)):
        if not x or not x[:1].isupper():
            continue
        if ofb.vorname_token(x) == vn:
            return True
        if ofb.vornamen_vereinbar(ofb.vorname_token(x), vn):   # Kurzformen (vornamen_kurzformen.csv): Fritz = Friedrich
            return True
        for end in ("ae", "is", "i", "e", "a"):
            if x.lower().endswith(end) and ofb.vorname_token(x[: -len(end)] + "us") == vn:
                return True
        if len(x) > 3 and _kp(x) == _kp(vn) and x[:2].lower() == vn[:2].lower():
            return True
    return False
def text_hat_elternname(text, vn):
    """irgendein Rufname (ohne Johann/Maria/Anna, sonst der erste Name) des Elternteils kommt im Text vor"""
    return any(text_hat_vorname(text, x) for x in (rufnamen(vn) | {vn1(vn)}) if x)
def text_hat_familie(text, nn):
    c = fam(nn)
    return bool(c) and any(fam(x) == c for x in re.split(r"[\s,&;()]+", sauber(text)) if x[:1].isupper())

# ------------------------------------------------------------ Union-Find
class UF:
    def __init__(s): s.p = {}
    def f(s, x):
        s.p.setdefault(x, x)
        while s.p[x] != x:
            s.p[x] = s.p[s.p[x]]; x = s.p[x]
        return x
    def u(s, a, b):
        a, b = s.f(a), s.f(b)
        if a != b: s.p[a] = b

# ------------------------------------------------------------ Laden
taufen = [t for t in L("taufen.csv") if t["Signatur"] not in AUSGESCHLOSSEN]
heiraten = [h for h in L("heiraten.csv") if h["Signatur"] not in AUSGESCHLOSSEN]
tode = [s for s in L("sterbefaelle.csv") if s["Signatur"] not in AUSGESCHLOSSEN]
import sta
tode_sta = sta.tode()            # Standesamt Waltrop, Sterberegister 1874-1938
heiraten_sta = sta.heiraten()    # Standesamt Waltrop, Heiratsregister 1874-1899
for h in heiraten_sta:
    for f in ("Br_VN", "Braut_VN"):
        ofb.BEKANNTE_VORNAMEN.update(x.lower().strip(".,;:?") for x in (h.get(f) or "").split())
for e in taufen:  # bekannte Vornamen für name_aus_text
    for f in ("Kind_Vorname", "Vater_Vorname", "Mutter_Vorname"):
        ofb.BEKANNTE_VORNAMEN.update(x.lower().strip(".,;:?") for x in (e.get(f) or "").split())
for h in heiraten:
    for f in ("Br_VN", "Braut_VN"):
        ofb.BEKANNTE_VORNAMEN.update(x.lower().strip(".,;:?") for x in (h.get(f) or "").split())

# Entscheidungen aus beruf_dubletten_vorschlaege.csv (J/N) zuerst nach verknuepfungen_manuell.csv übernehmen
import beruf_dubletten
_ueb = beruf_dubletten.uebernehmen()
if _ueb:
    print(_ueb, "Entscheidung(en) aus beruf_dubletten_vorschlaege.csv übernommen")
# ebenso aus netz_luecken_vorschlaege.csv (getrennte Teilbäume, J/N -> Person=Person bzw. querverweise.csv)
import netz_luecken
_ueb = netz_luecken.uebernehmen()
if _ueb:
    print(_ueb, "Entscheidung(en) aus netz_luecken_vorschlaege.csv übernommen")

def lade_entscheidungen(datei, wert):
    s = set()
    if os.path.exists(P(datei)):
        for z in L(datei):
            if z.get("Entscheidung", "").strip().upper() == wert:
                s.add((z["Typ"], z["Quelle"], z["Ziel"]))
    return s
VERBOTEN = lade_entscheidungen("verknuepfungen_auto.csv", "N")
ERZWUNGEN = lade_entscheidungen("verknuepfung_vorschlaege.csv", "J") | lade_entscheidungen("verknuepfungen_manuell.csv", "J")
# manuelle Ablehnungen mit konkretem Ziel (Ziel "*" = gar kein Ziel, siehe KEIN_ZIEL)
MANUELL_N = {(t, q, z) for (t, q, z) in lade_entscheidungen("verknuepfungen_manuell.csv", "N") if z != "*"}
ABGELEHNT = lade_entscheidungen("verknuepfung_vorschlaege.csv", "N") | VERBOTEN | MANUELL_N

KEIN_ZIEL = {(t, q) for (t, q, z) in lade_entscheidungen("verknuepfungen_manuell.csv", "N") if z == "*"}
AUTO, VORSCHLAG = [], []
def auto(typ, quelle, ziel, grund):
    if (typ, quelle, ziel) in VERBOTEN or (typ, quelle, ziel) in MANUELL_N or (typ, quelle) in KEIN_ZIEL:
        return False
    AUTO.append({"Entscheidung": "", "Typ": typ, "Quelle": quelle, "Ziel": ziel, "Grund": grund})
    return True
def vorschlag(typ, quelle, kand):
    """kand: Liste (ziel, punkte, grund)"""
    if (typ, quelle) in KEIN_ZIEL:
        return
    for ziel, pkt, grund in sorted(kand, key=lambda k: -k[1])[:3]:
        VORSCHLAG.append({"Entscheidung": "J" if (typ, quelle, ziel) in ERZWUNGEN else "N" if (typ, quelle, ziel) in ABGELEHNT else "", "Typ": typ, "Quelle": quelle,
                          "Ziel": ziel, "Punkte": pkt, "Grund": grund})
def erzwungen(typ, quelle):
    return [z for (t, q, z) in ERZWUNGEN if t == typ and q == quelle]

# Personen-Erwähnungen ("M"): T:<id>:K/V/M, H:<id>:B/F, S:<id>:D
uf = UF()
info = {}   # mention -> dict(vn, nn, g, quelle)
def m(key, vn, nn, g, quelle):
    info[key] = {"vn": sauber(vn), "nn": sauber(nn), "g": g, "q": quelle}
    uf.f(key)
    return key

for t in taufen:
    vnn = t["Vater_Nachname"] or ""
    kind_nn = vnn if sauber(vnn) else t["Mutter_Nachname"]
    m(f"T:{t['ID']}:K", t["Kind_Vorname"], kind_nn, t["Geschlecht"], t)
    if sauber(t["Vater_Vorname"]) or sauber(vnn):
        m(f"T:{t['ID']}:V", t["Vater_Vorname"], vnn, "m", t)
    if sauber(t["Mutter_Vorname"]) or sauber(t["Mutter_Nachname"]):
        m(f"T:{t['ID']}:M", t["Mutter_Vorname"], t["Mutter_Nachname"], "w", t)
for h in heiraten:
    m(f"H:{h['ID']}:B", h["Br_VN"], h["Br_NN"], "m", h)
    m(f"H:{h['ID']}:F", h["Braut_VN"], h["Braut_NN"], "w", h)
for h in heiraten_sta:
    m(f"H:{h['ID']}:B", h["Br_VN"], h["Br_NN"], "m", h)
    m(f"H:{h['ID']}:F", h["Braut_VN"], h["Braut_NN"], "w", h)
for s in tode + tode_sta:
    gq = (s["Geschl"] or "").strip("? ")
    g = gq if gq in ("m", "w") else ofb.geschlecht_aus_vorname(s["VN"]) if sauber(s["VN"]) else ""
    m(f"S:{s['ID']}:D", s["VN"], s["NN"], g, s)

# Manuell: dieselbe Person in zwei Heiratseinträgen (z. B. Witwer ohne Horneburger Taufe), Quelle/Ziel "<Heirat-ID>:B" oder ":F"
for (t_, q_, z_) in ERZWUNGEN:
    if t_ == "Heirat=Heirat" and f"H:{q_}" in info and f"H:{z_}" in info:
        uf.u(f"H:{q_}", f"H:{z_}")
# Manuell: zwei Erwähnungen derselben Person ohne verbindende Heirat, z. B. Vater einer Taufe = Täufling,
# Quelle/Ziel als Erwähnung "T:<Taufe-ID>:K/V/M", "H:<Heirat-ID>:B/F" oder "S:<Tod-ID>:D"
for (t_, q_, z_) in ERZWUNGEN:
    if t_ == "Person=Person" and q_ in info and z_ in info:
        uf.u(q_, z_)

# ------------------------------------------------------------ 0. Standesamt <-> Kirchenbuch (gleiches Ereignis)
import datetime
def isod(x):
    try:
        return datetime.date.fromisoformat((x or "")[:10])
    except ValueError:
        return None
def tage(a, b):
    a, b = isod(a), isod(b)
    return (b - a).days if a and b else None
def vn_aehnlich(a, b):
    if vn_passt(a, b):
        return True
    ka = {koelner_phonetik(x) for x in rufnamen(a)} - {""}
    kb = {koelner_phonetik(x) for x in rufnamen(b)} - {""}
    if ka & kb:
        return True
    A, B = rufnamen(a), rufnamen(b)   # Viktor/Victor, Jakob/Jacob
    return any(x[:1] == y[:1] and difflib.SequenceMatcher(None, x.lower(), y.lower()).ratio() >= 0.8 for x in A for y in B)
import difflib
def nn_aehnlich(a, b):
    """Familiennamen ähnlich: gemeinsamer Lautcode oder Schreibweise zu >=80 % gleich (Schültken/Schülken/Schültchen)"""
    A, B = namensteile(a), namensteile(b)
    if A & B:
        return True
    ta = [stamm(x).lower() for x in re.split(r"\s+(?:gen\.?|gt\.?|gnt\.?|genannt|geb\.?|geborene|verw\.?)\s+", sauber(a or ""), flags=re.I) if stamm(x)]
    tb = [stamm(x).lower() for x in re.split(r"\s+(?:gen\.?|gt\.?|gnt\.?|genannt|geb\.?|geborene|verw\.?)\s+", sauber(b or ""), flags=re.I) if stamm(x)]
    return any(x[:1] == y[:1] and difflib.SequenceMatcher(None, x, y).ratio() >= 0.8 for x in ta for y in tb)
def namensteile(nn):
    """Lautcodes aller Namensteile: 'Bramsel gt. Nierhoff' -> {Bramsel, Nierhoff}; ähnliche Schreibungen über 4-stelligen Code"""
    t = re.sub(r"\(.*?\)", " ", sauber(nn or ""))
    teile = re.split(r"\s+(?:gen\.?|gt\.?|gnt\.?|genannt|geb\.?|geborene|geborne|verw\.?|alias|vulgo|" + LAT_GEN + r")\s+", t, flags=re.I)
    return {koelner_phonetik(stamm(x))[:4] for x in teile if stamm(x)} - {""}
def geburtsname(nn):
    mg = re.search(r"\b(?:geb\.?|geborene|geborne|geb)\s+(.+)$", nn or "", re.I)
    return mg.group(1) if mg else ""
# 0a. Standesamtliche Heirat = kirchliche Heirat (Kirche meist am selben Tag oder kurz danach)
kb_h_idx = defaultdict(list)
for h in heiraten:
    kb_h_idx[fam(h["Br_NN"])].append(h)
sta_partner = {}   # KB-Heirat-ID -> STA-Heirat
for hs in heiraten_sta:
    ez = erzwungen("STA-Heirat=Heirat", hs["ID"])
    kand = []
    for h in heiraten:
        d = tage(hs["Datum_ISO"], h["Datum_ISO"])
        if d is None or not (-40 <= d <= 120):
            continue
        br_nn = bool(namensteile(h["Br_NN"]) & namensteile(hs["Br_NN"]))
        br_vn = vn_aehnlich(h["Br_VN"], hs["Br_VN"])
        bt_nn = bool(namensteile(h["Braut_NN"]) & namensteile(hs["Braut_NN"]))
        bt_vn = vn_aehnlich(h["Braut_VN"], hs["Braut_VN"])
        nah = abs(d) <= 3
        if br_nn and br_vn and bt_vn and (bt_nn or nah):
            kand.append((h["ID"], 90 - abs(d) // 10 - (0 if bt_nn else 15), f"Brautpaar gleich{'' if bt_nn else ' (Braut-NN abweichend)'}, Kirche {d} Tage nach Standesamt"))
        elif nah and br_nn and br_vn and bt_nn:
            kand.append((h["ID"], 75, f"Bräutigam und Braut-Familienname gleich, Braut-Vorname abweichend ({h['Braut_VN']}), {d} Tage Abstand"))
        elif nah and bt_nn and bt_vn and br_vn:
            kand.append((h["ID"], 75, f"Braut und Bräutigam-Vorname gleich, Bräutigam-Familienname abweichend ({h['Br_NN']}), {d} Tage Abstand"))
        elif nah and ((br_nn and br_vn) or (bt_nn and bt_vn)):
            kand.append((h["ID"], 55, f"nur ein Partner gleich ({h['Br_VN']} {h['Br_NN']} ⚭ {h['Braut_VN']} {h['Braut_NN']}), {d} Tage Abstand"))
    ziel = ez[0] if ez else (kand[0][0] if len(kand) == 1 and kand[0][1] >= 70 and auto("STA-Heirat=Heirat", hs["ID"], kand[0][0], kand[0][2]) else None)
    if ziel:
        hs["_dup"] = ziel; sta_partner[ziel] = hs
        uf.u(f"H:{hs['ID']}:B", f"H:{ziel}:B"); uf.u(f"H:{hs['ID']}:F", f"H:{ziel}:F")
    elif kand:
        vorschlag("STA-Heirat=Heirat", hs["ID"], kand)
heiraten_alle = heiraten + [h for h in heiraten_sta if not h.get("_dup")]
# 0b. Standesamtlicher Sterbefall = kirchlicher Sterbefall
kb_s_idx = defaultdict(list)
for s in tode:
    j = jahr(s["Datum_Tod"]) or jahr(s["Datum_Begraebnis"])
    if j and j >= 1874:
        kb_s_idx[j].append(s)
tod_partner = {}   # Sterbefall-ID -> Partner-ID (beide Richtungen)
tod_kb_genutzt = set()
for ss in tode_sta:
    ez = erzwungen("STA-Tod=Tod", ss["ID"])
    j = jahr(ss["Datum_Tod"])
    kand = []
    for s in (kb_s_idx.get(j, []) + kb_s_idx.get(j + 1, []) if j else []):
        d1, d2 = tage(ss["Datum_Tod"], s["Datum_Tod"]), tage(ss["Datum_Tod"], s["Datum_Begraebnis"])
        if not ((d1 is not None and abs(d1) <= 3) or (d2 is not None and 0 <= d2 <= 8)):
            continue
        if s["ID"] in tod_kb_genutzt:
            continue
        g1, g2 = info[f"S:{s['ID']}:D"]["g"], info[f"S:{ss['ID']}:D"]["g"]
        if g1 in ("m", "w") and g2 in ("m", "w") and g1 != g2:
            continue
        vn_ok = vn_aehnlich(s["VN"], ss["VN"])
        A, B = namensteile(s["NN"]), namensteile(ss["NN"])
        nn_ok = bool(A & B) or any(a[:3] == b[:3] and len(a) >= 3 for a in A for b in B)
        genau = (d1 == 0) or (d2 is not None and 0 <= d2 <= 4)
        if not ((vn_ok and nn_ok) or (genau and nn_ok and not sauber(s["VN"]))):
            continue
        kand.append((s["ID"], 90, f"gleicher Name, Tod/Begräbnis {d1 if d1 is not None else d2} Tage Abstand"))
    ziel = ez[0] if ez else (kand[0][0] if len(kand) == 1 and auto("STA-Tod=Tod", ss["ID"], kand[0][0], kand[0][2]) else None)
    if ziel:
        uf.u(f"S:{ss['ID']}:D", f"S:{ziel}:D"); tod_partner[ss["ID"]] = ziel; tod_partner[ziel] = ss["ID"]; tod_kb_genutzt.add(ziel)
    elif len(kand) > 1:
        vorschlag("STA-Tod=Tod", ss["ID"], kand)
# 0c. Übrige Standesamts-Sterbefälle ohne Kirchenbuch-Partner: abweichende Schreibweise (Beste/Bette,
#     Inkmann/Jackmann) nur als Vorschlag, nie automatisch. Gleiche Zeitbedingung, Geschlecht passend,
#     Vorname ähnlich und/oder Familienname zu >= 60 % gleich geschrieben.
for ss in tode_sta:
    if ss["ID"] in tod_partner or erzwungen("STA-Tod=Tod", ss["ID"]) or any(v["Quelle"] == ss["ID"] for v in VORSCHLAG):
        continue
    j = jahr(ss["Datum_Tod"])
    kand = []
    for s in (kb_s_idx.get(j, []) + kb_s_idx.get(j + 1, []) if j else []):
        if s["ID"] in tod_kb_genutzt:
            continue
        d1, d2 = tage(ss["Datum_Tod"], s["Datum_Tod"]), tage(ss["Datum_Tod"], s["Datum_Begraebnis"])
        if not ((d1 is not None and abs(d1) <= 3) or (d2 is not None and 0 <= d2 <= 8)):
            continue
        g1, g2 = info[f"S:{s['ID']}:D"]["g"], info[f"S:{ss['ID']}:D"]["g"]
        if g1 in ("m", "w") and g2 in ("m", "w") and g1 != g2:
            continue
        vn_ok = vn_aehnlich(s["VN"], ss["VN"])
        nn_q = max((difflib.SequenceMatcher(None, a, b).ratio() for a in namensteile(s["NN"]) for b in namensteile(ss["NN"])), default=0)
        if not (vn_ok or nn_q >= 0.6):
            continue
        pkt = 70 if vn_ok and nn_q >= 0.6 else 60 if vn_ok else 50
        abst = f"Tod {d1} Tage" if d1 is not None and abs(d1) <= 3 else f"Begräbnis {d2} Tage danach"
        kand.append((s["ID"], pkt, f"Schreibweise abweichend: Standesamt {ss['VN']} {ss['NN']} ({ss['Alter'] or 'Alter ?'}), "
                                   f"Kirchenbuch {s['VN']} {s['NN']} ({s['Alter'] or 'Alter ?'}); {abst}"))
    if kand:
        vorschlag("STA-Tod=Tod", ss["ID"], kand)

# ------------------------------------------------------------ 1. Familien: Taufeltern <-> Heirat
fam_uf = UF()     # Familien-Knoten: "H:<id>" oder "TC:<taufe-id>"
heirat_idx = defaultdict(list)
for h in heiraten_alle:
    heirat_idx[fam(h["Br_NN"])].append(h)
tc_key = {}
for t in taufen:
    if not (f"T:{t['ID']}:V" in info and f"T:{t['ID']}:M" in info):
        continue
    fv, vv = fam(t["Vater_Nachname"]), vn1(t["Vater_Vorname"])
    fm, vm = fam(t["Mutter_Nachname"]), vn1(t["Mutter_Vorname"])
    if not (fv and vv and vm):
        continue
    tc = f"TC:{t['ID']}"; fam_uf.f(tc); tc_key[tc] = (vv, fv, vm, fm, jahr(t["Datum_ISO"]))
    ty = jahr(t["Datum_ISO"])
    kand = []
    for h in heirat_idx.get(fv, []):
        hy = jahr(h["Datum_ISO"])
        if not vn_passt(h["Br_VN"], t["Vater_Vorname"]) or not vn_passt(h["Braut_VN"], t["Mutter_Vorname"]):
            continue
        if fm and fam(h["Braut_NN"]) and fam(h["Braut_NN"]) != fm:
            A_, B_ = namensteile(h["Braut_NN"]), namensteile(t["Mutter_Nachname"])
            if not (A_ & B_ or any(x[:3] == y[:3] and len(x) >= 3 for x in A_ for y in B_) or nn_aehnlich(h["Braut_NN"], t["Mutter_Nachname"])):
                continue
        if ty and hy and not (hy - 1 <= ty <= hy + 30):
            continue
        kand.append(h)
    ez = erzwungen("Taufe->Heirat", t["ID"])
    if ez:
        fam_uf.u(tc, "H:" + ez[0])
    elif len(kand) == 1 and not fm:
        vorschlag("Taufe->Heirat", t["ID"], [(kand[0]["ID"], 60, "Elternpaar = Brautpaar, aber Mutter in Taufe ohne Familienname")])
    elif len(kand) == 1:
        if auto("Taufe->Heirat", t["ID"], kand[0]["ID"], "Elternpaar = Brautpaar, Heirat vor Taufe (≤30 J.)"):
            fam_uf.u(tc, "H:" + kand[0]["ID"])
    elif len(kand) > 1:
        vorschlag("Taufe->Heirat", t["ID"], [(h["ID"], 50, f"Brautpaar {h['Br_VN']} {h['Br_NN']} ⚭ {h['Braut_VN']} {h['Braut_NN']} {h['Datum_ISO']}") for h in kand])

# Taufen ohne Heirat: gleiches Elternpaar (Vor- und Familiennamen beider Eltern) innerhalb 25 Jahren
gruppen = defaultdict(list)
tid = {f"TC:{t['ID']}": t for t in taufen}

# ähnlich geschriebene Väter-Familiennamen (Pühs/Püks) zu einer Gruppe
_vnamen = defaultdict(set)
for tc, (vv, fv, vm, fm, ty) in tc_key.items():
    _vnamen[fv].add(sauber(tid[tc]["Vater_Nachname"]))
_fvuf = UF()
_nach_buchst = defaultdict(list)
for fv, namen in _vnamen.items():
    _nach_buchst[(sorted(namen)[0][:1].lower() if namen else "")].append((fv, sorted(namen)[0]))
for b_, lst_ in _nach_buchst.items():
    for i_, (fa, na) in enumerate(lst_):
        for fb, nb in lst_[i_ + 1:]:
            if nn_aehnlich(na, nb):
                _fvuf.u(fa, fb)
for tc, (vv, fv, vm, fm, ty) in tc_key.items():
    if fm:
        gruppen[_fvuf.f(fv)].append((ty or 0, tc))
for k, lst in gruppen.items():
    lst.sort()
    for i, (ty1, a) in enumerate(lst):
        for ty2, b in lst[i + 1:]:
            if ty2 - ty1 > 25:
                break
            ta, tb = tid[a], tid[b]
            if vn_passt(ta["Vater_Vorname"], tb["Vater_Vorname"]) and vn_passt(ta["Mutter_Vorname"], tb["Mutter_Vorname"]) \
                    and (fam(ta["Vater_Nachname"]) == fam(tb["Vater_Nachname"]) or nn_aehnlich(ta["Vater_Nachname"], tb["Vater_Nachname"])) \
                    and (fam(ta["Mutter_Nachname"]) == fam(tb["Mutter_Nachname"]) or nn_aehnlich(ta["Mutter_Nachname"], tb["Mutter_Nachname"])):
                # nicht zwei verschiedene Heiraten vereinen
                ra, rb = fam_uf.f(a), fam_uf.f(b)
                if ra.startswith("H:") and rb.startswith("H:") and ra != rb:
                    continue
                if rb.startswith("H:"):
                    fam_uf.u(a, b)
                else:
                    fam_uf.u(b, a)

# Manuell (Person=Person für Vater UND Mutter zweier Taufen): gleiches Elternpaar -> eine Familie
_pp = {(q_, z_) for (t_, q_, z_) in ERZWUNGEN if t_ == "Person=Person"}
for (q_, z_) in sorted(_pp):
    mq, mz = re.match(r"T:(.+):V$", q_), re.match(r"T:(.+):V$", z_)
    if mq and mz and ((f"T:{mq.group(1)}:M", f"T:{mz.group(1)}:M") in _pp or (f"T:{mz.group(1)}:M", f"T:{mq.group(1)}:M") in _pp):
        a, b = f"TC:{mq.group(1)}", f"TC:{mz.group(1)}"
        if a in tc_key and b in tc_key:
            ra, rb = fam_uf.f(a), fam_uf.f(b)
            if not (ra.startswith("H:") and rb.startswith("H:") and ra != rb):
                fam_uf.u(a, b) if rb.startswith("H:") else fam_uf.u(b, a)

# Personen der Familie vereinen: alle Väter/Bräutigame bzw. Mütter/Bräute einer Familie
fam_mitgl = defaultdict(list)
for h in heiraten_sta:   # zuerst Standesamt = Kirche vereinen, sonst landen Taufen unter einer veralteten Wurzel
    if h.get("_dup"):
        fam_uf.u(f"H:{h['_dup']}", f"H:{h['ID']}")
for t in taufen:
    if f"TC:{t['ID']}" in tc_key:
        fam_mitgl[fam_uf.f(f"TC:{t['ID']}")].append(("T", t["ID"]))
for h in heiraten_alle:
    fam_mitgl[fam_uf.f(f"H:{h['ID']}")].append(("H", h["ID"]))
for root, mitgl in fam_mitgl.items():
    if len(mitgl) < 2:
        continue
    mann = [f"T:{i}:V" if typ == "T" else f"H:{i}:B" for typ, i in mitgl]
    frau = [f"T:{i}:M" if typ == "T" else f"H:{i}:F" for typ, i in mitgl]
    for a in mann[1:]: uf.u(mann[0], a)
    for a in frau[1:]: uf.u(frau[0], a)

kinder_idx = defaultdict(list)
for t in taufen:
    k = f"T:{t['ID']}:K"
    if info[k]["vn"]:
        for r in rufnamen(info[k]["vn"]) | {vn1(info[k]["vn"])}:
            kinder_idx[(fam(info[k]["nn"]), r)].append(t)
def tod_vermerk_jahr(t):
    """Sterbevermerk bei der Taufe ('Randvermerk: gestorben ... 1850', 'gleich danach gestorben') -> spätestes Todesjahr"""
    b = t.get("Bemerkung") or ""
    if not re.search(r"gestorben|†|verstorben", b, re.I):
        return None
    if re.search(r"gleich danach gestorben|nach erhaltener nottaufe gestorben|statim", b, re.I):
        return jahr(t["Datum_ISO"])
    m_ = re.search(r"(?:gestorben|†)[^;\"]{0,40}?(1[6-9]\d\d)|(1[6-9]\d\d)[^;\"]{0,10}gestorben", b)
    if m_:
        return int(m_.group(1) or m_.group(2))
    m_ = re.search(r"(?:gestorben|†)[^;\"]{0,40}?\b(\d\d)\b\s*$", b)
    return None
def kinder_kand(nn, vn):
    """Täuflinge mit gleichem Familiennamen, deren Rufnamen zum Namen passen (dedupliziert)"""
    if not fam(nn):
        return []  # Familienname leer oder unleserlich („?“): „?“ = „?“ ist keine Übereinstimmung
    seen, out = set(), []
    for r in rufnamen(vn) | {vn1(vn)}:
        for t in kinder_idx.get((fam(nn), r), []):
            if t["ID"] not in seen and ruf_vergleich(t["Kind_Vorname"], vn) != "anders":
                seen.add(t["ID"]); out.append(t)
    return out
def geb_aus_taufe(t):
    import datetime
    m = re.search(r"geb\.\s*(\d{1,2})\.(\d{1,2})\.(\d{4})", t.get("Bemerkung") or "")
    try:
        return datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None
    except ValueError:
        return None
# ------------------------------------------------------------ 3. Sterbefall <-> Person
fam_paare = []   # (root, mann-mention, frau-mention, jahr_von)
for root, mitgl in fam_mitgl.items():
    jahre = []
    for typ2, i2 in mitgl:
        quelle = info[f"T:{i2}:V" if typ2 == "T" else f"H:{i2}:B"]["q"]
        j = jahr(quelle["Datum_ISO"])
        if j: jahre.append(j)
    # jede Namensform des Paares (Taufen, Kirche, Standesamt) in den Index, Wurzel bleibt dieselbe
    gesehen_ = set()
    for typ, i in mitgl:
        mann = f"T:{i}:V" if typ == "T" else f"H:{i}:B"
        frau = f"T:{i}:M" if typ == "T" else f"H:{i}:F"
        if mann not in info or frau not in info:
            continue
        sig_ = (info[mann]["vn"], info[mann]["nn"], info[frau]["vn"], info[frau]["nn"])
        if sig_ in gesehen_:
            continue
        gesehen_.add(sig_)
        fam_paare.append((root, mann, frau, min(jahre) if jahre else None))
for t in taufen:  # Taufelternpaare ohne Familie (Einzeltaufe) auch als Paar zulassen
    tc = f"TC:{t['ID']}"
    if tc in tc_key and len(fam_mitgl.get(fam_uf.f(tc), [])) < 2:
        fam_paare.append((fam_uf.f(tc), f"T:{t['ID']}:V", f"T:{t['ID']}:M", jahr(t["Datum_ISO"])))
paar_idx = defaultdict(list)
for root, mann, frau, j in fam_paare:
    a, b = info[mann], info[frau]
    for r_ in rufnamen(a["vn"]) | {vn1(a["vn"])}:   # auch über Rufnamen (Friedrich Wilhelm -> Wilhelm)
        paar_idx[(koelner_phonetik(r_), fam(a["nn"]))].append((root, mann, frau, j))

genutzt_tod = set()
tod_erledigt = set()
def geb_datum_text(txt):
    mg = re.search(r"geb\.?\s*(?:am\s*)?(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})", txt or "")
    try:
        return datetime.date(int(mg[3]), int(mg[2]), int(mg[1])) if mg else None
    except ValueError:
        return None
DRY = False; dry_score = {}
def tod_reihenfolge():
    """1. Durchgang nur Punkte ermitteln, 2. Durchgang: feste Entscheidungen zuerst, dann beste Punktzahl zuerst
    (so bekommt z. B. ein Kindersterbefall mit vollem Namen die Taufe vor einem schwächeren Kandidaten)"""
    global DRY
    alle = tode_sta + tode
    DRY = True
    for s_ in alle:
        yield s_
    DRY = False
    yield from sorted(alle, key=lambda s_: (0 if erzwungen("Tod->Person", s_["ID"]) else 1, -dry_score.get(s_["ID"], -999), 0 if s_.get("STA") else 1))
EP_STOP = {"geb", "gen", "genannt", "gt", "gnt", "geborene", "geborne", "verw", "witwe", "horneburg", "gattin", "kinder", "text", "sive", "alias", "vulgo", "zum", "zur", "auff", "auf", "der", "den", "dem"}
def ep_woerter(nn):
    t = re.sub(r"\(.*?\)|[?.,;:]", " ", sauber(nn or ""))
    return [stamm(x).lower() for x in re.split(r"[\s\-]+", t) if len(x) >= 3 and x[:1].isupper() and x.lower() not in EP_STOP and stamm(x)]
def ep_nn_ok(nn_quelle, nn_tod):
    """Geburtsname der Ehefrau: nennen beide Seiten einen Namen, muss irgendein Namensteil passen (sonst evtl. andere Ehe)."""
    A, B = ep_woerter(nn_quelle), ep_woerter(nn_tod)
    if not A or not B:
        return True
    for x in A:
        for y in B:
            if koelner_phonetik(x)[:4] == koelner_phonetik(y)[:4] or difflib.SequenceMatcher(None, x, y).ratio() >= 0.75 \
                    or (min(len(x), len(y)) >= 4 and (x in y or y in x)):
                return True
    return False
BERUF_STOP = {"horneburg", "unverehelicht", "ledig", "witwer", "witwe", "verheiratet", "katholisch", "jahre", "ehemann", "ehefrau",
              "sohn", "tochter", "wohnhaft", "zuletzt", "früher", "frueher", "invalide", "senior", "junior", "herrn", "meckinghoven",
              "bergmann", "tagelöhner", "tageloehner", "arbeiter", "fabrikarbeiter", "knecht", "dienstmagd", "dienstknecht"}  # zu häufig als Beleg
def beruf_woerter(t):
    t = sauber(t or "").lower().replace("th", "t")
    return {w for w in re.findall(r"[a-zäöüß]{5,}", t) if w not in BERUF_STOP}
def berufe_der_person(ment):
    """Stand/Beruf aus den eigenen Heiratseinträgen der Person (Bräutigam/Braut)"""
    r = uf.f(ment); out = set()
    for k_ in info:
        if k_.startswith("H:") and k_[-2:] in (":B", ":F") and uf.f(k_) == r:
            q_ = info[k_]["q"]; out |= beruf_woerter(q_.get("Br_Herkunft_Stand" if k_.endswith(":B") else "Braut_Herkunft_Stand", ""))
    return out
def beruf_gleich(stand_tod, berufe):
    for w in beruf_woerter(stand_tod):
        for b_ in berufe:
            if w == b_ or (len(w) >= 6 and difflib.SequenceMatcher(None, w, b_).ratio() >= 0.85):
                return b_
    return ""
def alter_abstand(ment, dy, alt):
    """Heiratseintrag mit Alters-/Geburtsangabe: Abstand (Jahre) des Geburtsjahrs zum Alter im Sterbeeintrag, sonst None"""
    if alt is None or alt < 14 or not ment.startswith("H:"):
        return None
    q_ = info[ment]["q"]
    f_ = q_.get("Br_Herkunft_Stand" if ment.endswith(":B") else "Braut_Herkunft_Stand", "") or ""
    gb_ = re.search(r"geb\.?\s*(?:am\s*)?\d{1,2}\.\s*\S+\s*(\d{4})", f_)
    if gb_:
        return abs(int(gb_.group(1)) - (dy - alt))
    a_ = alter_jahre(f_); hy_ = jahr(q_.get("Datum_ISO"))
    if a_ is None or a_ < 14 or not hy_:
        return None
    return abs((hy_ - a_) - (dy - alt))
def alter_widerspruch(ment, dy, alt):
    """mehr als 15 Jahre Abweichung: andere Generation (z. B. gleichnamiger Sohn)"""
    d_ = alter_abstand(ment, dy, alt)
    return d_ is not None and d_ > 15
def alter_hinweis(ment, dy, alt, tol=5):
    d_ = alter_abstand(ment, dy, alt)
    return f"; Alter weicht vom Heiratseintrag ab ({d_:.0f} J.)" if d_ is not None and d_ > tol else ""
def ep_nn_unsicher_ok(nn_quelle, nn_tod):
    """unsicher gelesener Geburtsname: gleicher Anfangsbuchstabe oder Schreibung zu >=50 % gleich genügt"""
    A, B = ep_woerter(nn_quelle), ep_woerter(nn_tod)
    return any(x[:1] == y[:1] or difflib.SequenceMatcher(None, x, y).ratio() >= 0.5 for x in A for y in B[-1:]) if A and B else True
for s in tod_reihenfolge():
    q = f"S:{s['ID']}:D"
    if s["ID"] in tod_erledigt:
        continue
    ez = erzwungen("Tod->Person", s["ID"])
    if ez:
        if DRY: continue
        uf.u(q, ez[0]); tod_erledigt.update({s["ID"], tod_partner.get(s["ID"], "")}); continue
    vn, nn = s["VN"], s["NN"]
    if not sauber(vn):
        continue
    dy = jahr(s["Datum_Tod"]) or jahr(s["Datum_Begraebnis"]) or jahr(s["Datum_Quelle"])
    if not dy:
        continue
    alt = alter_jahre(s["Alter"])
    g = info[q]["g"]
    td = (s["Datum_Tod"] or s["Datum_Begraebnis"] or "")[:10]   # für Datumsvergleich (ISO-Text)
    kand = []
    # a) über Ehepartner
    if sauber(s["Ehepartner"]):
        evn, enn = name_aus_text(s["Ehepartner"])
        # Geburtsname in der Abschrift als unsicher markiert -> Abweichung nicht werten
        gn_unsicher = "?" in (nn if g == "w" else s["Ehepartner"]) or bool(re.search(r"Geburtsname", s.get("Unsicher", "") or ""))
        if g == "w":   # Verstorbene ist Ehefrau: Mann = Ehepartner
            for root, mann, frau, j in {x for r_ in rufnamen(evn) | {vn1(evn)} for x in paar_idx.get((koelner_phonetik(r_), fam(enn)), [])}:
                if vn_aehnlich(info[frau]["vn"], vn) and not alter_widerspruch(frau, dy, alt) and (not j or 0 <= dy - j <= 70) and not (len(td) == 10 and (info[frau]["q"].get("Datum_ISO") or "")[:10] > td):
                    ok_ = (not geburtsname(nn) and nn_aehnlich(nn, info[mann]["nn"])) or ep_nn_ok(info[frau]["nn"], nn) or (bool(geburtsname(nn)) and ep_nn_ok(info[frau]["nn"], geburtsname(nn))) or (gn_unsicher and ep_nn_unsicher_ok(info[frau]["nn"], geburtsname(nn) or nn))
                    ah_ = alter_hinweis(frau, dy, alt, 5 if s.get("STA") else 8)
                    kand.append((frau, 80 if ok_ and not ah_ else 50, f"Ehefrau von {info[mann]['vn']} {info[mann]['nn']}" + ("" if ok_ else f"; Geburtsname abweichend ({nn} / {info[frau]['nn']})") + ah_))
        else:
            for root, mann, frau, j in {x for r_ in rufnamen(vn) | {vn1(vn)} for x in paar_idx.get((koelner_phonetik(r_), fam(nn)), [])}:
                if vn_aehnlich(info[frau]["vn"], evn) and not alter_widerspruch(mann, dy, alt) and (not j or 0 <= dy - j <= 70) and not (len(td) == 10 and (info[mann]["q"].get("Datum_ISO") or "")[:10] > td):
                    ok_ = ep_nn_ok(info[frau]["nn"], enn) or (gn_unsicher and ep_nn_unsicher_ok(info[frau]["nn"], enn))
                    ah_ = alter_hinweis(mann, dy, alt, 5 if s.get("STA") else 8)
                    kand.append((mann, 80 if ok_ and not ah_ else 50, f"Ehemann von {info[frau]['vn']} {info[frau]['nn']}" + ("" if ok_ else f"; Geburtsname abweichend ({enn} / {info[frau]['nn']})") + ah_))
    # b) über Taufe (Geburtsjahr aus Alter; ohne Alter nur mit Eltern)
    if alt is not None or sauber(s["Eltern"]):
        by = dy - alt if alt is not None else None
        tol = 1.5 if (alt or 0) < 10 else 3
        if alt == 0.0 and re.search(r"infans|proles|kind\b", (s["Alter"] + " " + s.get("Stand_Beruf_Ort", "")).lower()) and not re.search(r"\d", s["Alter"]):
            by, tol = dy - 3.5, 3.6   # "infans" ohne Zahl: Kind bis ca. 7 Jahre
        gb_s = geb_datum_text(s.get("Geburtsdatum_Geburtsort", "")) or geb_datum_text(s.get("Alter", ""))
        nn_t = geburtsname(nn) if (g == "w" and geburtsname(nn)) else GEN.sub("", sauber(nn))
        for t in kinder_kand(nn_t, vn):
            ty = jahr(t["Datum_ISO"])
            if not ty or (t["Geschlecht"] in ("m", "w") and g in ("m", "w") and t["Geschlecht"] != g):
                continue
            if by is not None and abs(ty - by) > tol:
                continue
            if len(td) == 10 and len(t["Datum_ISO"]) == 10 and t["Datum_ISO"] > td:
                continue  # Tod vor Taufe unmöglich
            tv_ = tod_vermerk_jahr(t)
            if tv_ and tv_ < dy - 1:
                continue  # laut Vermerk bei der Taufe schon früher gestorben
            if by is None and not (0 <= dy - ty <= 90):
                continue
            pkt, gr = (45, [f"Taufe {ty}, Geburtsjahr lt. Alter ≈{by:.0f}"]) if by is not None else (25, [f"Taufe {ty}, kein Alter"])
            if vnall(t["Kind_Vorname"]) == vnall(vn) or ruf_vergleich(t["Kind_Vorname"], vn) == "gleich":
                pkt += 15; gr.append("alle Vornamen / Rufname gleich")
                if vnall(t["Kind_Vorname"]) == vnall(vn):
                    pkt += 5; gr.append("Vornamen exakt gleich")
            if tol > 3 and len(td) == 10 and len(t["Datum_ISO"]) == 10 and "alle Vornamen / Rufname gleich" in gr:   # 'infans': Taufe kurz vor dem Tod bevorzugen
                d_ = tage(t["Datum_ISO"], td)
                if d_ is not None and 0 <= d_ <= 365:
                    pkt += 15; gr.append(f"Taufe {d_} Tage vor dem Tod")
            if sauber(s["Eltern"]):
                if text_hat_elternname(s["Eltern"], t["Vater_Vorname"]) or text_hat_elternname(s["Eltern"], t["Mutter_Vorname"]):
                    pkt += 30; gr.append("Eltern passen")
                    if sauber(t["Mutter_Nachname"]) and fam(t["Mutter_Nachname"]) != fam(t["Vater_Nachname"]) and text_hat_familie(s["Eltern"], t["Mutter_Nachname"]):
                        pkt += 20; gr.append("Mutter-Familienname passt")
                else:
                    pkt -= 25; gr.append("Sterbeeintrag nennt andere Eltern?")
            if gb_s:
                gt = geb_aus_taufe(t); td_ = isod(t["Datum_ISO"])
                if (gt and abs((gt - gb_s).days) <= 1) or (not gt and td_ and 0 <= (td_ - gb_s).days <= 14):
                    pkt += 40; gr.append(f"Geburtsdatum {gb_s:%d.%m.%Y} passt zur Taufe")
                elif td_ and abs((td_ - gb_s).days) > 60:
                    pkt -= 40; gr.append("Geburtsdatum passt nicht")
            bw = beruf_gleich(s.get("Stand_Beruf_Ort", ""), berufe_der_person(f"T:{t['ID']}:K"))
            if bw and pkt >= 45 and "andere Eltern" not in "; ".join(gr):
                pkt += 20; gr.append(f"Beruf wie bei eigener Heirat ({bw})")
            kand.append((f"T:{t['ID']}:K", pkt, "; ".join(gr)))
    if not kand:
        continue
    # gleiche Person über mehrere Wege -> zusammenfassen
    best = {}
    for ziel, pkt, gr in kand:
        r = uf.f(ziel)
        if r not in best or best[r][1] < pkt:
            best[r] = (ziel, pkt, gr)
    kand = sorted(best.values(), key=lambda k: -k[1])
    if not DRY:   # Personen, die schon einen (anderen) Sterbefall haben, scheiden aus
        frei_ = [k for k in kand if uf.f(k[0]) not in genutzt_tod]
        if frei_ and len(frei_) < len(kand):
            kand = [(k[0], k[1], k[2] + "; andere Kandidaten haben bereits einen Sterbeeintrag") for k in frei_]
    if DRY:
        dry_score[s["ID"]] = kand[0][1]; continue
    # mehrere Taufeltern-Paare mit demselben Ehepartner-Namen, zeitlich nah: dasselbe Ehepaar (nicht zusammengeführte Familien)
    ep = [k for k in kand if k[2].startswith(("Ehefrau von", "Ehemann von")) and "abweich" not in k[2] and "weicht" not in k[2]]
    if len(ep) > 1 and len(ep) == len([k for k in kand if k[1] >= ep[0][1]]):
        js = [jahr(info[k[0]]["q"].get("Datum_ISO")) for k in ep]
        js = [j_ for j_ in js if j_]
        PARTNER_ = {"M": "V", "V": "M", "F": "B", "B": "F"}
        def taufen_in(ment):
            r = uf.f(ment)
            return {k_ for k_ in info if k_.endswith(":K") and uf.f(k_) == r}
        tf_ich, tf_partner = set(), set()
        for k in ep:
            t_, i_, r_ = k[0].split(":")
            tf_ich |= taufen_in(k[0]); tf_partner |= taufen_in(f"{t_}:{i_}:{PARTNER_[r_]}")
        nt0 = namensteile(info[ep[0][0]]["nn"])
        aehnl = lambda A, B: bool(A & B) or any(x[:3] == y[:3] and len(x) >= 3 for x in A for y in B)
        gleicher_nn = all(nn_aehnlich(info[k[0]]["nn"], info[ep[0][0]]["nn"]) for k in ep[1:]) if nt0 else False
        if js and max(js) - min(js) <= 25 and gleicher_nn and len(tf_ich) <= 1 and len(tf_partner) <= 1 and not any(uf.f(k[0]) in genutzt_tod for k in ep):
            if auto("Tod->Person", s["ID"], ep[0][0], ep[0][2] + f"; {len(ep)} Taufeltern-Einträge desselben Paares ({min(js)}–{max(js)}) zusammengeführt"):
                PARTNER = {"M": "V", "V": "M", "F": "B", "B": "F"}
                t0, i0, r0 = ep[0][0].split(":")
                for k in ep:
                    uf.u(q, k[0])
                    t_, i_, r_ = k[0].split(":")
                    fam_uf.u(("TC:" if t0 == "T" else "H:") + i0, ("TC:" if t_ == "T" else "H:") + i_)
                    uf.u(f"{t0}:{i0}:{PARTNER[r0]}", f"{t_}:{i_}:{PARTNER[r_]}")
                genutzt_tod.add(uf.f(q)); tod_erledigt.update({s["ID"], tod_partner.get(s["ID"], "")})
                continue
    # Taufe (als Kind) und Ehepartner-Eintrag widersprechen sich nicht: dieselbe Person auf zwei Wegen
    kk = [k for k in kand if k[0].endswith(":K")]
    ek = [k for k in kand if k[2].startswith(("Ehefrau von", "Ehemann von")) and "abweich" not in k[2] and "weicht" not in k[2]]
    if kk and ek and len(kk) + len(ek) == len(kand) and kk[0][1] >= 65 and (len(kk) == 1 or kk[0][1] - kk[1][1] >= 30) \
            and kk[0][0] not in {k_ for k in ek for k_ in [k[0]]}:
        tk = kk[0][0]
        fremd = False
        for k in ek:   # Ehepartner-Person darf keine andere Taufe haben
            r = uf.f(k[0])
            if any(k_.endswith(":K") and uf.f(k_) == r and k_ != tk for k_ in info):
                fremd = True
        ty_ = jahr(info[tk]["q"]["Datum_ISO"]); js_ = [jahr(info[k[0]]["q"].get("Datum_ISO")) for k in ek]
        if not fremd and ty_ and all(j_ and 15 <= j_ - ty_ <= 70 for j_ in js_) and uf.f(tk) not in genutzt_tod:
            if auto("Tod->Person", s["ID"], tk, kk[0][2] + f"; zugleich {ek[0][2]} (Heirat/Kinder {min(js_)}–{max(js_)})"):
                uf.u(q, tk)
                for k in ek: uf.u(q, k[0])
                genutzt_tod.add(uf.f(q)); tod_erledigt.update({s["ID"], tod_partner.get(s["ID"], "")})
                continue
    eindeutig = len(kand) == 1 or kand[0][1] - kand[1][1] >= 30
    vollname = lambda k: "alle Vornamen / Rufname gleich" in k[2]
    exakt = lambda k: "Vornamen exakt gleich" in k[2]
    if not eindeutig and exakt(kand[0]) and not any(exakt(k) for k in kand[1:]) and kand[0][1] - kand[1][1] >= 15:
        eindeutig = True
        kand[0] = (kand[0][0], kand[0][1], kand[0][2] + "; als einziger exakt gleiche Vornamen")
    if not eindeutig and vollname(kand[0]) and not any(vollname(k) for k in kand[1:]) and kand[0][1] - kand[1][1] >= 15:
        eindeutig = True   # Regel Jörg: nur einer mit vollem Namen/Rufnamen, andere teilen nur Johann/Maria/Anna
        kand[0] = (kand[0][0], kand[0][1], kand[0][2] + "; als einziger alle Vornamen gleich")
    einziger = len(kand) == 1 and kand[0][1] >= 60
    if (eindeutig and kand[0][1] >= 70 or einziger) and uf.f(kand[0][0]) not in genutzt_tod:
        if auto("Tod->Person", s["ID"], kand[0][0], kand[0][2]):
            uf.u(q, kand[0][0]); genutzt_tod.add(uf.f(q)); tod_erledigt.update({s["ID"], tod_partner.get(s["ID"], "")})
    else:
        vorschlag("Tod->Person", s["ID"], kand)

# ------------------------------------------------------------ 2. Kind (Taufe) <-> eigene Heirat
# Todesjahr je Personengruppe (nach Schritt 3)
todesjahr = {}
for s_ in tode + tode_sta:
    q_ = f"S:{s_['ID']}:D"
    j_ = jahr(s_["Datum_Tod"]) or jahr(s_["Datum_Begraebnis"])
    if j_:
        r_ = uf.f(q_); todesjahr[r_] = min(todesjahr.get(r_, 9999), j_)

def monat(wort):
    """Monatsname, auch abgekürzt oder lateinisch/alt geschrieben (Dec., Sept., Novemb., Octob., Febr.) -> 1..12"""
    w = wort.lower().strip(".").replace("dec", "dez").replace("oct", "okt").replace("maerz", "märz")
    if len(w) < 3:
        return None
    return next((i for i, k in enumerate("januar februar märz april mai juni juli august september oktober november dezember".split(), 1)
                 if k.startswith(w)), None)

def geb_aus_alter(hd, txt):
    """Heiratsdatum + '45 J. 10 M. 27 T.' -> Geburtsdatum (date) oder None"""
    import datetime
    g = re.search(r"geb\.\s*(\d{1,2})\.\s*(\w+)\.?\s*(\d{4})", txt or "")
    if g:
        mo = int(g[2]) if g[2].isdigit() else monat(g[2])
        try:
            if mo: return datetime.date(int(g[3]), mo, int(g[1]))
        except ValueError:
            pass
    m = re.search(r"(\d+)\s*J(?:\.|ahre?)?,?\s*(\d+)\s*M(?:\.|on\.?|onate?)?,?\s*(?:und\s*)?(\d+)\s*T", txt or "")
    if not m or len(hd or "") != 10: return None
    J, M, T = map(int, m.groups())
    y, mo, d = map(int, hd.split("-"))
    mo -= M; y -= J
    while mo < 1: mo += 12; y -= 1
    try:
        return datetime.date(y, mo, 1) + datetime.timedelta(days=d - 1 - T)
    except ValueError:
        return None
genutzt_heirat_kind = {}   # Taufe-ID -> Familienknoten der Heirat
heirat_by_id = {h_["ID"]: h_ for h_ in heiraten + heiraten_sta}
KEINE_TAUFE = []
_kj = defaultdict(list)
for t_ in taufen:
    if f"TC:{t_['ID']}" in tc_key and jahr(t_["Datum_ISO"]):
        _kj[f"TC:{t_['ID']}"].append(jahr(t_["Datum_ISO"]))
def kinderjahre(knoten):
    r = fam_uf.f(knoten)
    return [j_ for tc_, js_ in _kj.items() if fam_uf.f(tc_) == r for j_ in js_]
for h in heiraten_alle:
    hy = jahr(h["Datum_ISO"])
    hp = sta_partner.get(h["ID"], {})
    for rolle, vn, nn, eltern, g in (("B", h["Br_VN"], h["Br_NN"], h["Br_Eltern"] or hp.get("Br_Eltern", ""), "m"),
                                     ("F", h["Braut_VN"], h["Braut_NN"], h["Braut_Eltern"] or hp.get("Braut_Eltern", ""), "w")):
        q = f"H:{h['ID']}:{rolle}"
        ez = erzwungen("Heirat->Taufe", f"{h['ID']}:{rolle}")
        if ez:
            uf.u(q, f"T:{ez[0]}:K"); continue
        if not hy or not sauber(vn):
            continue
        kand = []
        # volle Vornamen dieser Person, wie sie bei den Taufen ihrer Kinder genannt wird
        r_fam = fam_uf.f(f"H:{h['ID']}")
        fam_vn = {vnall(t_[("Vater_Vorname" if rolle == "B" else "Mutter_Vorname")]) for t_ in taufen
                  if f"TC:{t_['ID']}" in tc_key and fam_uf.f(f"TC:{t_['ID']}") == r_fam} - {"", vnall(vn)}
        gb_h = geb_aus_alter(h["Datum_ISO"], h["Br_Herkunft_Stand"] if rolle == "B" else h["Braut_Herkunft_Stand"])
        if not gb_h and hp:
            gb_h = geb_aus_alter(hp["Datum_ISO"], hp["Br_Herkunft_Stand"] if rolle == "B" else hp["Braut_Herkunft_Stand"])
        alt_h = alter_jahre(h["Br_Herkunft_Stand"] if rolle == "B" else h["Braut_Herkunft_Stand"])
        if alt_h is None and hp:
            alt_h = alter_jahre(hp["Br_Herkunft_Stand"] if rolle == "B" else hp["Braut_Herkunft_Stand"])
        kj_h = kinderjahre(f"H:{h['ID']}")
        for t in kinder_kand(nn, vn):
            ty = jahr(t["Datum_ISO"])
            if not ty or not (hy - 60 <= ty <= hy - 15) or (t["Geschlecht"] in ("m", "w") and t["Geschlecht"] != g):
                continue
            if alt_h and alt_h >= 14 and abs(hy - alt_h - ty) > 4:
                continue  # Heiratsalter widerspricht dem Taufjahr
            if kj_h and max(kj_h) - ty > (50 if g == "w" else 75):
                continue  # Kinder dieser Ehe in zu hohem Alter
            if todesjahr.get(uf.f(f"T:{t['ID']}:K"), 9999) < hy or (tod_vermerk_jahr(t) or 9999) < hy:
                continue  # schon vor der Heirat gestorben
            pkt, gr = 40, ["Vorname+Familienname, Alter passt"]
            rv = ruf_vergleich(t["Kind_Vorname"], vn)
            if vnall(t["Kind_Vorname"]) == vnall(vn):
                pkt += 20; gr.append("alle Vornamen gleich")
            elif rv == "gleich":
                pkt += 20; gr.append("Rufname gleich (ohne Johann/Maria/Anna)")
            elif vnall(t["Kind_Vorname"]) in fam_vn:
                pkt += 20; gr.append("alle Vornamen gleich wie bei den Taufen der eigenen Kinder")
            if eltern and text_hat_elternname(eltern, t["Vater_Vorname"]):
                pkt += 30; gr.append("Vater-Vorname in Heirat genannt")
            if eltern and text_hat_elternname(eltern, t["Mutter_Vorname"]):
                pkt += 20; gr.append("Mutter-Vorname in Heirat genannt")
                if sauber(t["Mutter_Nachname"]) and fam(t["Mutter_Nachname"]) != fam(t["Vater_Nachname"]) and text_hat_familie(eltern, t["Mutter_Nachname"]):
                    pkt += 20; gr.append("Mutter-Familienname in Heirat genannt")
            if eltern and not text_hat_elternname(eltern, t["Vater_Vorname"]) and vn1(t["Vater_Vorname"]) and re.search(r"[A-Z]", eltern):
                pkt -= 30; gr.append("Heirat nennt andere Eltern")
            gb_t = geb_aus_taufe(t)
            if gb_h and gb_t:
                if abs((gb_h - gb_t).days) <= 5:   # Altersangabe J/M/T wird oft um wenige Tage verrechnet
                    pkt += 40; gr.append(f"Geburtsdatum aus Heiratsalter = {gb_t:%d.%m.%Y}")
                elif abs((gb_h - gb_t).days) > 60:
                    pkt -= 30; gr.append("Geburtsdatum aus Heiratsalter passt nicht")
            kand.append((t["ID"], pkt, "; ".join(gr)))
        if not kand:
            continue
        kand.sort(key=lambda k: -k[1])
        bester = kand[0]
        eindeutig = len(kand) == 1 or kand[0][1] - kand[1][1] >= 30
        voll = lambda k: "alle Vornamen gleich" in k[2] or "Rufname gleich" in k[2]
        if not eindeutig and voll(kand[0]) and not any(voll(k) and "andere Eltern" not in k[2] for k in kand[1:]) and kand[0][1] - kand[1][1] >= 20:
            eindeutig = True  # Regel Jörg 14.11.: nur einer mit vollem Namen, andere nur Teilnamen
            bester = kand[0] = (kand[0][0], kand[0][1], kand[0][2] + "; als einziger alle Vornamen gleich (andere nur Teilname)")
        ty_b = jahr(next(t for t in taufen if t["ID"] == bester[0])["Datum_ISO"])
        einziger = len(kand) == 1 and bester[1] >= 60 and 16 <= hy - ty_b <= 45
        if einziger and bester[1] < 70:
            bester = (bester[0], bester[1], bester[2] + "; einziger Kandidat, Heiratsalter " + str(hy - ty_b))
        ws = (h.get("Witwenstand") or "").lower()
        verwitwet = ("witwer" in ws or "br schon verheiratet gewesen (ja)" in ws) if rolle == "B" else bool(re.search(r"witwe\b|wittib|vidua|braut schon verheiratet gewesen \(ja\)", ws))
        frei = bester[0] not in genutzt_heirat_kind or verwitwet or fam_uf.f(genutzt_heirat_kind[bester[0]]) == fam_uf.f(f"H:{h['ID']}")
        if not frei:
            # Taufe schon an Ehe M1 vergeben: Wiederheirat oder zweiter Mann gleichen Namens?
            n1 = genutzt_heirat_kind[bester[0]]; id1 = n1[2:]
            h1 = heirat_by_id.get(id1)
            hy1 = jahr(h1["Datum_ISO"]) if h1 else None
            ehep1 = f"H:{id1}:{'F' if rolle == 'B' else 'B'}"
            k1 = kinderjahre(n1); k2 = kinderjahre(f"H:{h['ID']}")
            if hy1 and hy1 < hy and todesjahr.get(uf.f(ehep1), 9999) <= hy:
                frei = True
                bester = (bester[0], bester[1], bester[2] + f"; Wiederheirat: Ehepartner der Ehe {hy1} vor {hy} gestorben")
                kand[0] = bester
            elif hy1 and ((hy1 < hy and any(j_ > hy for j_ in k1)) or (hy < hy1 and any(j_ > hy1 for j_ in k2))):
                # beide Ehen gleichzeitig mit Kindern -> zwei verschiedene Personen: Kandidat ausscheiden
                rest = [k for k in kand if k[0] != bester[0]]
                vorschlag_hinweis = f"Taufe {bester[0]} gehört zur gleichzeitigen Ehe {hy1} ({id1}) – anderer Mann/Frau gleichen Namens"
                if rest:
                    vorschlag("Heirat->Taufe", f"{h['ID']}:{rolle}", [(k[0], k[1], k[2] + "; " + vorschlag_hinweis) for k in rest])
                else:
                    KEINE_TAUFE.append({"Heirat": h["ID"], "Rolle": rolle, "Grund": vorschlag_hinweis})
                continue   # zweite Ehe nach Verwitwung
        if eindeutig and bester[1] >= 70 and frei:
            if auto("Heirat->Taufe", f"{h['ID']}:{rolle}", bester[0], bester[2]):
                uf.u(q, f"T:{bester[0]}:K"); genutzt_heirat_kind[bester[0]] = f"H:{h['ID']}"
        else:
            vorschlag("Heirat->Taufe", f"{h['ID']}:{rolle}", kand)

# Nachlauf: Vorschläge, deren Taufe schon an einer anderen Ehe hängt
todesjahr = {}
for s_ in tode + tode_sta:
    j_ = jahr(s_["Datum_Tod"]) or jahr(s_["Datum_Begraebnis"])
    if j_:
        r_ = uf.f(f"S:{s_['ID']}:D"); todesjahr[r_] = min(todesjahr.get(r_, 9999), j_)
_vs = defaultdict(list)
for r_ in VORSCHLAG:
    if r_["Typ"] == "Heirat->Taufe" and not r_["Entscheidung"]:
        _vs[r_["Quelle"]].append(r_)
_weg = set()
for src, rows in _vs.items():
    hid, rolle = src.split(":"); h2 = heirat_by_id.get(hid); hy2 = jahr(h2["Datum_ISO"]) if h2 else None
    if not hy2:
        continue
    for r_ in rows:
        z = r_["Ziel"]
        if z not in genutzt_heirat_kind or fam_uf.f(genutzt_heirat_kind[z]) == fam_uf.f(f"H:{hid}"):
            continue
        n1 = genutzt_heirat_kind[z]; id1 = n1[2:]; h1 = heirat_by_id.get(id1); hy1 = jahr(h1["Datum_ISO"]) if h1 else None
        if not hy1:
            continue
        ehep1 = f"H:{id1}:{'F' if rolle == 'B' else 'B'}"; ehep2 = f"H:{hid}:{'F' if rolle == 'B' else 'B'}"
        k1, k2 = kinderjahre(n1), kinderjahre(f"H:{hid}")
        frueh, spaet, kf, ef, js = (hy1, hy2, k1, ehep1, id1) if hy1 < hy2 else (hy2, hy1, k2, ehep2, hid)
        if todesjahr.get(uf.f(ef), 9999) <= spaet:
            r_["Grund"] += f"; Wiederheirat möglich (Ehepartner der Ehe {frueh} vor {spaet} gestorben)"
            r_["_wieder"] = True
        elif any(j_ > spaet + 1 for j_ in kf):
            r_["Grund"] += f"; GLEICHZEITIG: Ehe {frueh} hat noch Kinder nach {spaet} -> andere Person gleichen Namens"
            _weg.add(id(r_))
    rest = [r_ for r_ in rows if id(r_) not in _weg]
    if not rest:
        KEINE_TAUFE.append({"Heirat": hid, "Rolle": rolle, "Grund": "; ".join(r_["Grund"].split("; ")[-1] for r_ in rows)})
        continue
    rest.sort(key=lambda r_: -r_["Punkte"])
    gap = rest[0]["Punkte"] - (rest[1]["Punkte"] if len(rest) > 1 else 0)
    if rest[0]["Punkte"] >= 70 and gap >= 30 and (rest[0].get("_wieder") or rest[0]["Ziel"] not in genutzt_heirat_kind):
        if auto("Heirat->Taufe", src, rest[0]["Ziel"], rest[0]["Grund"] + "; nach Ausschluss gleichnamiger Personen eindeutig"):
            uf.u(f"H:{hid}:{rolle}", f"T:{rest[0]['Ziel']}:K")
            _weg.update(id(r_) for r_ in rows)
VORSCHLAG[:] = [r_ for r_ in VORSCHLAG if id(r_) not in _weg]
for r_ in VORSCHLAG: r_.pop("_wieder", None)

# Nachlauf Sterbefälle: einziger Taufkandidat, dessen eigene Heirat (inzwischen verknüpft) denselben Beruf nennt
_mit_tod = {uf.f(k_) for k_ in info if k_.startswith("S:")}
_tv = defaultdict(list)
for r_ in VORSCHLAG:
    if r_["Typ"] == "Tod->Person" and not r_["Entscheidung"]:
        _tv[r_["Quelle"]].append(r_)
_weg = set()
_sd = {s_["ID"]: s_ for s_ in tode + tode_sta}
for src, rows in _tv.items():
    q = f"S:{src}:D"
    frei_ = [r_ for r_ in rows if uf.f(r_["Ziel"]) not in _mit_tod or uf.f(r_["Ziel"]) == uf.f(q)]
    if uf.f(q) in {uf.f(r_["Ziel"]) for r_ in rows} or len({uf.f(r_["Ziel"]) for r_ in frei_}) != 1:
        continue
    r0 = max(frei_, key=lambda r_: r_["Punkte"])
    if not r0["Ziel"].endswith(":K") or r0["Punkte"] < 45 or "andere Eltern" in r0["Grund"] or "passt nicht" in r0["Grund"]:
        continue
    # alle Erwähnungen, die mit diesem Sterbefall schon zusammenhängen (z. B. KB-Eintrag + Standesamt)
    stand = " ".join(info[k_]["q"].get("Stand_Beruf_Ort", "") for k_ in info if k_.startswith("S:") and uf.f(k_) == uf.f(q))
    bw = beruf_gleich(stand, berufe_der_person(r0["Ziel"]))
    if bw and auto("Tod->Person", src, r0["Ziel"], r0["Grund"] + f"; einziger Kandidat ohne Sterbeeintrag; Beruf wie bei eigener Heirat ({bw})"):
        uf.u(q, r0["Ziel"]); _mit_tod.add(uf.f(q)); _weg.update(id(r_) for r_ in rows)
VORSCHLAG[:] = [r_ for r_ in VORSCHLAG if id(r_) not in _weg]

# ------------------------------------------------------------ Auswärtige Einträge (auswaertige_eintraege.csv)
# Ergänzende Quellen (z. B. Eickeler Kirchenbucheinträge), von uns im Original gelesen. Sie verbinden nur
# Teilbäume im Familiennetz und zählen in keiner Statistik (mit Jörg abgestimmt 12/2026). Erst hier, nach allen
# automatischen Regeln, eingelesen: verknüpft werden sie nur über Person=Person-Entscheidungen (J) in
# verknuepfungen_manuell.csv, nie automatisch. Erwähnungen A:<ID>:<Rolle>, Taufe K/V/M,
# Heirat B/F, Eltern des Bräutigams BV/BM, Eltern der Braut FV/FM.
# Personen nur aus auswärtigen Einträgen bekommen PIDs A00001 …, Familien nur aus ihnen FIDs FA0001 …
AUSW = L("auswaertige_eintraege.csv") if os.path.exists(P("auswaertige_eintraege.csv")) else []
AUSW_EINHEITEN = []   # (Eintrag, Mann-Erwähnung, Frau-Erwähnung, Kind-Erwähnung, Heirat ja/nein)
def m_a(z, rolle, vn, nn, g):
    if sauber(vn) or sauber(nn):
        return m(f"A:{z['ID']}:{rolle}", vn, nn, g, z)
    return ""
for z in AUSW:
    if z["Art"] == "Taufe":
        k_ = m_a(z, "K", z["VN"], z["NN"] or z["Vater_NN"] or z["Mutter_NN"], z["Geschlecht"])
        AUSW_EINHEITEN.append((z, m_a(z, "V", z["Vater_VN"], z["Vater_NN"], "m"), m_a(z, "M", z["Mutter_VN"], z["Mutter_NN"], "w"), k_, False))
    elif z["Art"] == "Heirat":
        b_, f_ = m_a(z, "B", z["VN"], z["NN"], "m"), m_a(z, "F", z["Partner_VN"], z["Partner_NN"], "w")
        AUSW_EINHEITEN.append((z, b_, f_, "", True))
        AUSW_EINHEITEN.append((z, m_a(z, "BV", z["Vater_VN"], z["Vater_NN"], "m"), m_a(z, "BM", z["Mutter_VN"], z["Mutter_NN"], "w"), b_, False))
        AUSW_EINHEITEN.append((z, m_a(z, "FV", z["Partner_Vater_VN"], z["Partner_Vater_NN"], "m"),
                               m_a(z, "FM", z["Partner_Mutter_VN"], z["Partner_Mutter_NN"], "w"), f_, False))
    elif z["Art"] == "Sterbeurkunde":
        # Beleg zur Identifizierung außerhalb des Erfassungszeitraums.
        m_a(z, "D", z["VN"], z["NN"], z["Geschlecht"])
# Innerhalb der auswärtigen Einträge Eindeutiges automatisch zusammenführen (wie bei den Horneburger Taufen):
# gleiches Elternpaar (beide Vornamen ähnlich, z. B. Friederike/Friederica, beide Familiennamen gleich) = dieselben
# Eltern, also eine Familie.
# So entstehen die Eickeler Familien aus unseren Lesungen; von Hand entschieden werden nur die Verbindungen
# nach Horneburg und die Fälle „getaufte Person = später Verheiratete“ (verknuepfungen_manuell.csv).
_elt = [(mm, fm) for (z, mm, fm, km, h) in AUSW_EINHEITEN if mm and fm]
for i, (m1, f1) in enumerate(_elt):
    for m2, f2 in _elt[i + 1:]:
        if vn_aehnlich(info[m1]["vn"], info[m2]["vn"]) and vn_aehnlich(info[f1]["vn"], info[f2]["vn"]) \
                and fam(info[m1]["nn"]) == fam(info[m2]["nn"]) and fam(info[f1]["nn"]) == fam(info[f2]["nn"]):
            uf.u(m1, m2); uf.u(f1, f2)
for (t_, q_, z_) in sorted(ERZWUNGEN):
    if t_ == "Person=Person" and (q_.startswith("A:") or z_.startswith("A:")) and q_ in info and z_ in info:
        uf.u(q_, z_)

# ------------------------------------------------------------ Personen bilden
gruppen_p = defaultdict(list)
for k in info:
    gruppen_p[uf.f(k)].append(k)
# WikiTree-IDs aus bestätigten Treffern (über Taufe des Kindes)
wt = {}
if os.path.exists(P("personen.csv")) and os.path.exists(P("wikitree_treffer.csv")):
    alt_pers = {p["PID"]: p for p in L("personen.csv")}
    for z in L("wikitree_treffer.csv"):
        if z.get("Entscheidung", "").upper() == "J" and z["PID"] in alt_pers:
            for v in alt_pers[z["PID"]]["Vorkommen"].split(","):
                if v.endswith("-Kind"):
                    wt[v[:-5]] = z["WikiTree_ID"]
# WikiTree-IDs von Hand über eine beliebige Erwähnung (z. B. Braut ohne Taufe): wikitree_ids_manuell.csv
wt_manuell = {}
if os.path.exists(P("wikitree_ids_manuell.csv")):
    for z in L("wikitree_ids_manuell.csv"):
        wt_manuell[z["Erwaehnung"]] = z["WikiTree_ID"]

def sortkey(k):
    q = info[k]["q"]
    return q.get("Datum_ISO") or q.get("Datum_Tod") or q.get("Datum_Begraebnis") or "9999"
# Feste Schlüssel (mit Jörg abgestimmt 12/2026): Ein Register hält für jeden Schlüssel (Personen: Erwähnung,
# Familien: Heirat/Taufe/auswärtiger Eintrag) die ID seiner Gruppe fest. Eine Gruppe behält die ID, die die meisten
# ihrer Schlüssel schon tragen. Werden zwei Gruppen zusammengeführt, bleibt die ID mit mehr Schlüsseln (bei
# Gleichstand die kleinere), die andere steht mit Nachfolger im Verlauf. Wird eine Gruppe getrennt, behält der Teil
# mit mehr Schlüsseln die ID. Neue Gruppen bekommen die nächste freie Nummer (in der Reihenfolge `ordnung`).
# Eine ID wird nie neu vergeben.
def feste_ids(gruppen, praefixe, ordnung, stellen, register, verlauf_datei, schluessel_spalte, id_spalte):
    reg = {z[schluessel_spalte]: z[id_spalte] for z in L(register)} if os.path.exists(P(register)) else {}
    verlauf = L(verlauf_datei) if os.path.exists(P(verlauf_datei)) else []
    pf_von = lambda x: re.match(r"[A-Z]*", x).group()
    zaehl = []   # (Anzahl Schlüssel mit dieser ID, ID, Gruppe)
    for i, g in enumerate(gruppen):
        c = defaultdict(int)
        for k in g:
            if k in reg and pf_von(reg[k]) == praefixe[i]:
                c[reg[k]] += 1
        zaehl += [(n_, x, i) for x, n_ in c.items()]
    ids, vergeben = {}, set()
    for n_, x, i in sorted(zaehl, key=lambda z: (-z[0], z[1], z[2])):
        if i not in ids and x not in vergeben:
            ids[i] = x; vergeben.add(x)
    benutzt = set(reg.values()) | {z[id_spalte] for z in verlauf} | {z["Nachfolger"] for z in verlauf}
    naechste = {pf: max([int(x[len(pf):]) for x in benutzt if x and pf_von(x) == pf] or [0]) + 1 for pf in stellen}
    for i in sorted((i for i in range(len(gruppen)) if i not in ids), key=lambda i: ordnung[i]):
        pf = praefixe[i]
        ids[i] = f"{pf}{naechste[pf]:0{stellen[pf]}d}"; naechste[pf] += 1
    neu = {k: ids[i] for i, g in enumerate(gruppen) for k in g}
    # IDs, die verschwinden: Nachfolger ist die ID, bei der die meisten ihrer Schlüssel jetzt stehen
    alt = defaultdict(lambda: defaultdict(int))
    for k, x in reg.items():
        if k in neu:
            alt[x][neu[k]] += 1
    bekannt = {z[id_spalte] for z in verlauf}
    heute = datetime.date.today().isoformat()
    for x in sorted(set(reg.values()) - set(neu.values()) - bekannt):
        nf = max(alt[x].items(), key=lambda z: (z[1], z[0]))[0] if alt[x] else ""
        verlauf.append({id_spalte: x, "Nachfolger": nf, "Datum": heute,
                        "Grund": "zusammengeführt" if nf else "kein Eintrag mehr"})
    with open(P(register), "w", encoding="utf-8-sig", newline="") as f_:
        w_ = csv.writer(f_, delimiter=";"); w_.writerow([schluessel_spalte, id_spalte])
        w_.writerows(sorted(neu.items(), key=lambda z: (z[1], z[0])))
    if verlauf:
        with open(P(verlauf_datei), "w", encoding="utf-8-sig", newline="") as f_:
            w_ = csv.DictWriter(f_, [id_spalte, "Nachfolger", "Datum", "Grund"], delimiter=";")
            w_.writeheader(); w_.writerows(verlauf)
    return [ids[i] for i in range(len(gruppen))]

# Personen: Horneburger Personen I…, Personen nur aus auswärtigen Einträgen A… (eigene Zählung);
# Register pid_register.csv (Erwähnung -> PID), Verlauf pid_verlauf.csv
ist_aus = lambda k: k.startswith("A:")
gruppen = list(gruppen_p.values())
_pf = ["A" if all(map(ist_aus, g)) else "I" for g in gruppen]
_ord = [((min(sortkey(k) for k in g if not ist_aus(k)), "") if pf == "I" else (min(sortkey(k) for k in g), min(g)))
        for g, pf in zip(gruppen, _pf)]
_ids = feste_ids(gruppen, _pf, _ord, {"I": 5, "A": 5}, "pid_register.csv", "pid_verlauf.csv", "Erwaehnung", "PID")
pid = {k: _ids[i] for i, g in enumerate(gruppen) for k in g}

# Familien: jede fam_uf-Wurzel mit Mann/Frau-Personen
familien = {}
def fam_von_knoten(knoten, mann_m, frau_m):
    r = fam_uf.f(knoten)
    f = familien.setdefault(r, {"mann": pid.get(mann_m, ""), "frau": pid.get(frau_m, ""), "heirat": [], "taufen": []})
    return f
for t in taufen:
    tc = f"TC:{t['ID']}"
    if tc in tc_key:
        f = fam_von_knoten(tc, f"T:{t['ID']}:V", f"T:{t['ID']}:M")
    else:
        # nur ein Elternteil bekannt -> eigene Familie je Taufe
        v, mu = f"T:{t['ID']}:V", f"T:{t['ID']}:M"
        if v not in info and mu not in info:
            continue
        f = familien.setdefault(f"EINZEL:{t['ID']}", {"mann": pid.get(v, ""), "frau": pid.get(mu, ""), "heirat": [], "taufen": []})
    f["taufen"].append(t)
for h in heiraten + heiraten_sta:
    f = fam_von_knoten(f"H:{h['ID']}", f"H:{h['ID']}:B", f"H:{h['ID']}:F")
    f["heirat"].append(h)
fid = {}
for n, (r, f) in enumerate(sorted(familien.items(), key=lambda kv: min([jahr(h["Datum_ISO"]) or 9999 for h in kv[1]["heirat"]] +
                                                                    [jahr(t["Datum_ISO"]) or 9999 for t in kv[1]["taufen"]])), 1):
    fid[r] = f"F{n:05d}"; f["id"] = fid[r]
for f in familien.values():
    f.update({"auswaertig": False, "aus_heirat": [], "aus_kinder": set()})

# Familien aus auswärtigen Einträgen: gleiches Elternpaar (dieselben Personen) = eine Familie; hat eine Horneburger
# Familie dasselbe Paar, kommt das Kind bzw. die Heirat dorthin. Sonst neue Familie FA… (zählt in keiner Statistik).
fam_paar = {}
for f in familien.values():
    if f["mann"] and f["frau"]:
        fam_paar.setdefault((f["mann"], f["frau"]), f)
aus_fam = {}
# Erst die Einträge mit beiden Eltern, dann die mit nur einem Elternteil (z. B. Brautvater ohne Vornamen und
# ohne Mutter, Eickel 1896): gehört das Kind schon zu einer auswärtigen Familie mit genau diesem Elternteil,
# kommt der Eintrag dorthin statt in eine eigene Familie (sonst „mehrere Elternfamilien“).
_einheiten = sorted(AUSW_EINHEITEN, key=lambda e: not (pid.get(e[1]) and pid.get(e[2])))
for z, mm, fm, km, ist_heirat in _einheiten:
    mann, frau = pid.get(mm, ""), pid.get(fm, "")
    if not mann and not frau:
        continue
    f = fam_paar.get((mann, frau)) if mann and frau else None
    if f is None and km and not (mann and frau):
        f = next((g for g in aus_fam.values() if pid[km] in g["aus_kinder"]
                  and (g["mann"] == mann if mann else g["frau"] == frau)), None)
        if f is not None:
            f["aus"].append(z)
    if f is None:
        schl = (mann, frau) if mann and frau else ("EINZEL", z["ID"], mann, frau)
        f = aus_fam.setdefault(schl, {"mann": mann, "frau": frau, "heirat": [], "taufen": [], "auswaertig": True,
                                      "aus_heirat": [], "aus_kinder": set(), "aus": []})
        f["aus"].append(z)
    f.setdefault("anker", []).append("A:" + (mm or fm))   # Schlüssel für die feste FID
    if ist_heirat:
        f["aus_heirat"].append(z)
    if km:
        f["aus_kinder"].add(pid[km])
for n, (schl, f) in enumerate(sorted(aus_fam.items(), key=lambda kv: (min(z["Datum_ISO"] for z in kv[1]["aus"]), str(kv[0]))), 1):
    f["id"] = f"FA{n:04d}"
    familien[f"AUS:{n}"] = f

# Person-Daten zusammenstellen
personen = {}
for k, p in pid.items():
    d = personen.setdefault(p, {"PID": p, "vn": [], "nn": [], "g": set(), "taufe": [], "heirat": [], "tod": [], "eltern_fam": set(),
                                "ehe_fam": set(), "wt": set(), "aus": []})
    q = info[k]["q"]; typ, eid, rolle = k.split(":")
    if typ != "A" or p.startswith("A"):   # Namen Horneburger Personen nur aus Horneburger Quellen
        d["vn"].append(info[k]["vn"]); d["nn"].append(info[k]["nn"])
    if k in wt_manuell: d["wt"].add(wt_manuell[k])
    if info[k]["g"] in ("m", "w"): d["g"].add(info[k]["g"])
    if typ == "A":   # auswärtiger Eintrag: nur Verbindung, nicht als Taufe/Heirat der Person zählen
        if q not in d["aus"]: d["aus"].append(q)
    elif rolle == "K":
        d["taufe"].append(q)
        if eid in wt: d["wt"].add(wt[eid])
    elif rolle == "D":
        d["tod"].append(q)
    elif rolle in ("B", "F"):
        d["heirat"].append(q)
for r, f in familien.items():
    for t in f["taufen"]:
        personen[pid[f"T:{t['ID']}:K"]]["eltern_fam"].add(f["id"])
    for k_ in f["aus_kinder"]:
        personen[k_]["eltern_fam"].add(f["id"])
    for x in ("mann", "frau"):
        if f[x]:
            personen[f[x]]["ehe_fam"].add(f["id"])

# ------------------------------------------------------------ 4. Tod -> Familie (Verstorbene ohne Taufe)
# Ein Sterbefall ohne Taufe im OFB wird der Familie seiner Eltern zugeordnet, wenn der Sterbeeintrag
# (Kirchenbuch und Standesamt zusammen) den Vater mit Vor- und Familiennamen und die Mutter mit ihrem
# Geburtsnamen nennt, das Geburtsjahr (aus dem Alter) in die Zeit der Familie fällt und genau eine Familie
# passt. Nur der Vater genannt, kein Alter oder ein ungebundenes Taufkind mit ähnlichem Vornamen in der
# Familie (dann eher Tod->Person) -> Vorschlag. Ziel = ID einer Heirat oder Taufe der Familie (bleibt stabil).
for f in familien.values():
    f["tod_kinder"] = set()
    f["man_kinder"] = set()
fam_von_id = {}
for f in familien.values():
    for h in f["heirat"]: fam_von_id[h["ID"]] = f
    for t in f["taufen"]: fam_von_id[t["ID"]] = f

def fam_ziel(f):
    return f["heirat"][0]["ID"] if f["heirat"] else sorted(f["taufen"], key=lambda t: t["Datum_ISO"])[0]["ID"]

def fam_jahre(f):
    return [j for j in [jahr(h["Datum_ISO"]) for h in f["heirat"]] + [jahr(t["Datum_ISO"]) for t in f["taufen"]] if j]

def tod_datum(d):
    ds = [isod(s_["Datum_Tod"] or s_["Datum_Begraebnis"]) for s_ in d["tod"]]
    return min((x for x in ds if x), default=None)

fam_nach_nn = defaultdict(list)
for f in familien.values():
    if f["mann"] and f["frau"] and not f["auswaertig"]:   # auswärtige Familien bekommen keine Horneburger Sterbefälle
        for c in {fam(n) for n in personen[f["mann"]]["nn"] if fam(n)}:
            fam_nach_nn[c].append(f)
tod_familie_n = 0
for p, d in sorted(personen.items()):
    if d["taufe"] or d["eltern_fam"] or not d["tod"]:
        continue
    text = " / ".join(s_["Eltern"] for s_ in d["tod"] if (s_.get("Eltern") or "").strip())
    if not text:
        continue
    quelle = sorted((s_["ID"] for s_ in d["tod"]), key=lambda i: (not i.startswith("HOR_"), i))[0]
    tod = tod_datum(d)
    alter = next((a for s_ in d["tod"] for a in [alter_jahre(s_.get("Alter"))] if a is not None), None)
    geb = tod.year + (tod.timetuple().tm_yday / 365.25) - alter if tod and alter is not None else None
    codes = {fam(n) for n in d["nn"] if fam(n)} | {fam(x) for x in re.split(r"[\s,&;()/]+", sauber(text)) if x[:1].isupper() and fam(x)}
    kand, gesehen = [], set()
    for c in codes:
        for f in fam_nach_nn.get(c, []):
            if f["id"] in gesehen:
                continue
            gesehen.add(f["id"])
            mann, frau = personen[f["mann"]], personen[f["frau"]]
            v_vn = any(text_hat_elternname(text, v) for v in mann["vn"] if v)
            v_nn = any(text_hat_familie(text, n) for n in mann["nn"] if n)
            mann_codes = {fam(n) for n in mann["nn"] if fam(n)}
            m_nn = any(text_hat_familie(text, n) for n in frau["nn"] if n and fam(n) not in mann_codes)
            m_vn = any(text_hat_elternname(text, v) for v in frau["vn"] if v)
            if not (v_nn and (v_vn or (m_nn and m_vn))):
                continue
            js = fam_jahre(f)
            if geb is not None and js:
                lo = min(js) - (1 if f["heirat"] else 15)
                hi = max(js) + 15
                if not lo <= geb <= hi:
                    continue
                for elt in (frau, mann):
                    te = tod_datum(elt) if elt["tod"] else None
                    if te and te.year + te.timetuple().tm_yday / 365.25 < geb - (1 if elt is mann else 0.05):
                        break
                else:
                    elt = None
                if elt is not None:
                    continue
            stark = v_vn and m_nn and m_vn
            # ungebundenes Taufkind mit ähnlichem Vornamen und Geburtsjahr -> eher derselbe Mensch (Tod->Person)
            # oder Taufe ±4 Monate um die errechnete Geburt (Name anders geschrieben, z. B. Ludowica/Louise 1896)
            def taufjahr(t_):
                x = isod(t_["Datum_ISO"])
                return x.year + x.timetuple().tm_yday / 365.25 if x else None
            gleich = [t_ for t_ in f["taufen"] if not personen[pid[f"T:{t_['ID']}:K"]]["tod"] and taufjahr(t_) is not None
                      and ((any(vn_passt(v, t_["Kind_Vorname"]) for v in d["vn"] if v) and (geb is None or abs(taufjahr(t_) - geb) <= 2))
                           or (geb is not None and abs(taufjahr(t_) - geb) <= 0.34))]
            # derselbe Todesfall schon in der Familie (Kirchenbuch und Standesamt nicht verknüpft)
            if tod:
                gleich += [s_ for k_ in f["tod_kinder"] | {pid[f"T:{t_['ID']}:K"] for t_ in f["taufen"]}
                           for td in [tod_datum(personen[k_])] if td and abs((td - tod).days) <= 3 for s_ in personen[k_]["tod"][:1]]
            grund = ("Vater mit Vor- und Familienname, Mutter mit Vor- und Geburtsname" if stark else
                     "Vater mit Vor- und Familienname" if v_vn and not m_nn else "Vater und Mutter, Mutter ohne Vorname"
                     if v_vn else "Familienname des Vaters, Mutter mit Vor- und Geburtsname")
            grund += f" im Sterbeeintrag; Familie {fam_ziel(f)} ({min(js) if js else '?'}–{max(js) if js else '?'})"
            if geb is None:
                grund += "; kein Alter"
            if gleich:
                grund += "; evtl. = Taufe " + ", ".join(t["ID"] for t in gleich)
            kand.append((f, 80 if stark and not gleich and geb is not None else 50, grund))
    ez = erzwungen("Tod->Familie", quelle)
    ziel_f = None
    if ez:
        ziel_f = fam_von_id.get(ez[0])
    elif len(kand) == 1 and kand[0][1] >= 80:
        if auto("Tod->Familie", quelle, fam_ziel(kand[0][0]), kand[0][2]):
            ziel_f = kand[0][0]
    elif kand:   # nur eine Kandidatenfamilie oder starke Kandidaten (mit Jörg abgestimmt, sonst zu viele schwache Vorschläge)
        stark_k = [k_ for k_ in kand if k_[2].startswith("Vater mit Vor- und Familienname, Mutter mit Vor- und Geburtsname")]
        if len(kand) == 1 or stark_k:
            vorschlag("Tod->Familie", quelle, [(fam_ziel(f), pk, g) for f, pk, g in (stark_k or kand)])
    if ziel_f:
        d["eltern_fam"].add(ziel_f["id"])
        ziel_f["tod_kinder"].add(p)
        tod_familie_n += 1
print(f"Tod->Familie: {tod_familie_n} Verstorbene ohne Taufe einer Familie zugeordnet")

# ------------------------------------------------------------ 4b. Kind -> Familie (manuell, ohne Horneburger Taufe)
# Ordnet eine Person ohne Horneburger Taufe (Erwähnung, z. B. H:<Heirat-ID>:B) einer Elternfamilie zu.
# Ziel = ID einer Heirat oder Taufe der Elternfamilie (wie bei Tod->Familie).
kind_familie_n = 0
for (t_, q_, z_) in sorted(ERZWUNGEN):
    if t_ != "Kind->Familie":
        continue
    p = pid.get(q_)
    ziel_f = fam_von_id.get(z_)
    if p and ziel_f:
        personen[p]["eltern_fam"].add(ziel_f["id"])
        ziel_f["man_kinder"].add(p)
        kind_familie_n += 1
if kind_familie_n:
    print(f"Kind->Familie: {kind_familie_n} Personen ohne Taufe einer Elternfamilie zugeordnet")

# ------------------------------------------------------------ 4c. Geschwister (manuell, gemeinsame Eltern ohne eigenen Eintrag)
# Verbindet zwei Personen als Geschwister (Quelle/Ziel als Erwähnung, z. B. H:<ID>:F).
# Hat eine schon eine Elternfamilie, kommt die andere dazu; sonst entsteht eine auswärtige Elternfamilie (FA…, zählt in keiner Statistik).
geschw_n = 0
fam_nach_fid = {f["id"]: f for f in familien.values()}
for (t_, q_, z_) in sorted(ERZWUNGEN):
    if t_ != "Geschwister":
        continue
    pa, pb = pid.get(q_), pid.get(z_)
    if not (pa and pb) or pa == pb:
        continue
    ef = sorted(personen[pa]["eltern_fam"] | personen[pb]["eltern_fam"])
    if ef:
        ziel_f = fam_nach_fid[ef[0]]
    else:
        fid_g = f"FA_G{geschw_n + 1:04d}"
        ziel_f = {"id": fid_g, "anker": [f"G:{q_}|{z_}"], "mann": "", "frau": "", "heirat": [], "taufen": [], "auswaertig": True,
                  "aus_heirat": [], "aus_kinder": set(), "aus": [], "tod_kinder": set(), "man_kinder": set()}
        familien[f"GESCHW:{geschw_n + 1}"] = ziel_f
        fam_nach_fid[fid_g] = ziel_f
    for px in (pa, pb):
        if ziel_f["id"] not in personen[px]["eltern_fam"]:
            personen[px]["eltern_fam"].add(ziel_f["id"])
            ziel_f["man_kinder"].add(px)
    geschw_n += 1
if geschw_n:
    print(f"Geschwister: {geschw_n} Geschwister-Verbindung(en) eingetragen")

# Auswärtige nur als Verbindung: Gruppen (über Familien verbunden) ohne Horneburger Person fallen weg,
# z. B. solange die Person=Person-Entscheidungen zu einem auswärtigen Eintrag noch offen sind
_auf = UF()
for f in familien.values():
    glieder = [x for x in (f["mann"], f["frau"]) if x] + [pid[f"T:{t['ID']}:K"] for t in f["taufen"]] + sorted(f["tod_kinder"] | f["man_kinder"] | f["aus_kinder"])
    _auf.f("FAM:" + f["id"])
    for x in glieder:
        _auf.u(x, "FAM:" + f["id"])
_mit_hor = {_auf.f(p) for p in personen if not p.startswith("A")}
for p in [p for p in personen if p.startswith("A") and _auf.f(p) not in _mit_hor]:
    del personen[p]
for r in [r for r, f in familien.items() if f["auswaertig"] and _auf.f("FAM:" + f["id"]) not in _mit_hor]:
    del familien[r]
# Feste FIDs (wie die PIDs, mit Jörg abgestimmt 12/2026): Schlüssel einer Familie sind ihre Heiraten (H:<ID>),
# Taufen (T:<ID>), auswärtigen Einträge (A:<Erwähnung des Elternteils>) und Geschwister-Entscheidungen (G:…).
# Register fid_register.csv, Verlauf fid_verlauf.csv. Neue Familien in der Reihenfolge der vorläufigen IDs.
_fl = sorted(familien.values(), key=lambda f: f["id"])
_fg = [[f"H:{h['ID']}" for h in f["heirat"]] + [f"T:{t['ID']}" for t in f["taufen"]] + f.get("anker", []) for f in _fl]
_fids = feste_ids(_fg, ["FA" if f["auswaertig"] else "F" for f in _fl], [f["id"] for f in _fl], {"F": 5, "FA": 4},
                  "fid_register.csv", "fid_verlauf.csv", "Schluessel", "FID")
_neu = {f["id"]: x for f, x in zip(_fl, _fids)}
for f in familien.values():
    f["id"] = _neu.get(f["id"], f["id"])
for d in personen.values():
    d["eltern_fam"] = {_neu.get(x, x) for x in d["eltern_fam"]}
    d["ehe_fam"] = {_neu.get(x, x) for x in d["ehe_fam"]}
print(f"Auswärtige: {sum(p.startswith('A') for p in personen)} Personen, {sum(f['auswaertig'] for f in familien.values())} Familien als Verbindung im Netz")

GEBURTSZUSATZ = re.compile(r"(?:^|\s+)(?:geb\.?|geborene|geborne|nata)\s+(?=\S)", re.I)

def haeufigster_familienname(d):
    namen = [n for n in d["nn"] if n]
    ausdruecklich = set()
    if d["g"] == {"w"}:
        # „Kleinalstedde geb. Rombeck“ zählt als eine Nennung von Rombeck.
        teile = [GEBURTSZUSATZ.split(n, maxsplit=1) for n in namen]
        ehenamen = {t[0] for t in teile if len(t) == 2}
        ausdruecklich = {t[1] for t in teile if len(t) == 2 and any(c.isalpha() for c in t[1])}
        # Bei „geb. …“ ohne weiteren Beleg bleibt die bisherige Angabe erhalten.
        namen = [t[-1] for t in teile if t[-1] in ausdruecklich
                 or (len(t) == 1 and t[0] not in ehenamen)] or namen
    anzahl = Counter(namen)
    return max(anzahl, key=lambda n: (anzahl[n], n in ausdruecklich, len(n)), default="")

# Beide Namensformen müssen durch Erwähnungen derselben Person belegt sein.
for typ, quelle, ziel in sorted(ERZWUNGEN):
    if typ == "Namenswahl":
        d = personen[pid[quelle]]
        namen = (info[quelle]["nn"], info[ziel]["nn"])
        if pid[quelle] != pid[ziel] or not all(namen) or d.setdefault("namenswahl", namen) != namen:
            raise ValueError(f"Widersprüchliche Namenswahl bei {quelle} und {ziel}")

def bester_name(d):
    # Taufname bevorzugen, sonst längster
    vn = d["taufe"][0]["Kind_Vorname"] if d["taufe"] else max(d["vn"], key=len)
    nn = d["namenswahl"][0] if "namenswahl" in d else haeufigster_familienname(d)
    return sauber(vn), sauber(GEN.sub("", nn)) or sauber(nn), nn
konflikte = []
for p, d in personen.items():
    if len(d["g"]) > 1: konflikte.append((p, "Geschlecht widersprüchlich"))
    if len(d["taufe"]) > 1: konflikte.append((p, f"{len(d['taufe'])} Taufen"))
    if len(d["tod"]) > 1:
        ds = sorted(x for x in (isod(s_["Datum_Tod"] or s_["Datum_Begraebnis"]) for s_ in d["tod"]) if x)
        if not ds or (ds[-1] - ds[0]).days > 10:
            konflikte.append((p, f"{len(d['tod'])} Sterbefälle"))
    if len(d["eltern_fam"]) > 1: konflikte.append((p, "mehrere Elternfamilien"))

# ------------------------------------------------------------ Ausgabe CSV
def schreiben(datei, rows, felder):
    with open(P(datei), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=felder, delimiter=";", extrasaction="ignore"); w.writeheader(); w.writerows(rows)

prow = []
for p, d in sorted(personen.items()):
    vn, nn, nn_voll = bester_name(d)
    t = d["taufe"][0] if d["taufe"] else None
    s = d["tod"][0] if d["tod"] else None
    prow.append({"PID": p, "Vorname": vn, "Familienname": nn_voll, "Geschlecht": "/".join(sorted(d["g"])),
                 "Taufe": t["Datum_ISO"] if t else "", "Taufe_ID": t["ID"] if t else "",
                 "Heiraten": ", ".join(f"{h['Datum_ISO']} ({h['ID']})" for h in d["heirat"]),
                 "Tod": (s["Datum_Tod"] or s["Datum_Begraebnis"]) if s else "", "Tod_ID": ", ".join(x["ID"] for x in d["tod"]),
                 "Eltern_Familie": ", ".join(sorted(d["eltern_fam"])), "Ehe_Familien": ", ".join(sorted(d["ehe_fam"])),
                 "WikiTree_ID": ", ".join(sorted(d["wt"])), "Konflikt": "; ".join(k for pp, k in konflikte if pp == p),
                 "Auswaertig": "J" if p.startswith("A") else "",
                 "Auswaertige_Eintraege": ", ".join(z["ID"] for z in d["aus"])})
schreiben("ofb_personen.csv", prow, list(prow[0].keys()))
pname = {r["PID"]: f"{r['Vorname']} {r['Familienname']}".strip() for r in prow}
frow = []
for r, f in sorted(familien.items(), key=lambda kv: kv[1]["id"]):
    kinder = sorted({pid[f"T:{t['ID']}:K"] for t in f["taufen"]} | f["tod_kinder"] | f["man_kinder"] | f["aus_kinder"])
    frow.append({"FID": f["id"], "Mann": f["mann"], "Mann_Name": pname.get(f["mann"], ""), "Frau": f["frau"],
                 "Frau_Name": pname.get(f["frau"], ""),
                 "Heirat": ", ".join(f"{h['Datum_ISO']} ({h['ID']})" for h in f["heirat"] + f["aus_heirat"]),
                 "Kinder": ", ".join(kinder), "Anzahl_Kinder": len(kinder), "Auswaertig": "J" if f["auswaertig"] else ""})
schreiben("ofb_familien.csv", frow, list(frow[0].keys()))
for (t_, q_, z_) in sorted(VERBOTEN):   # abgelehnte Auto-Verknüpfungen erhalten
    AUTO.append({"Entscheidung": "N", "Typ": t_, "Quelle": q_, "Ziel": z_, "Grund": "abgelehnt"})
schreiben("verknuepfungen_auto.csv", AUTO, ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund"])
_da = {(r_["Typ"], r_["Quelle"], r_["Ziel"]) for r_ in VORSCHLAG}
_man = lade_entscheidungen("verknuepfungen_manuell.csv", "J")
for (t_, q_, z_) in sorted(ERZWUNGEN - _man):
    if (t_, q_, z_) not in _da:   # bestätigte Vorschläge erhalten
        VORSCHLAG.append({"Entscheidung": "J", "Typ": t_, "Quelle": q_, "Ziel": z_, "Punkte": "", "Grund": "bestätigt"})
schreiben("verknuepfung_vorschlaege.csv", VORSCHLAG, ["Entscheidung", "Typ", "Quelle", "Ziel", "Punkte", "Grund"])
schreiben("heirat_ohne_taufe.csv", KEINE_TAUFE, ["Heirat", "Rolle", "Grund"])
schreiben("ofb_konflikte.csv", [{"PID": p, "Name": pname.get(p, ""), "Problem": k} for p, k in konflikte], ["PID", "Name", "Problem"])

# ------------------------------------------------------------ GEDCOM
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
def gd(iso):
    m_ = re.match(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", iso or "")
    if not m_: return ""
    j, mo, t = m_.groups()
    if t and "?" not in (iso or ""): return f"{int(t)} {MON[int(mo)-1]} {j}"
    if mo: return f"ABT {MON[int(mo)-1]} {j}"
    return f"ABT {j}"
def cl(x): return re.sub(r"[\r\n]+", " ", x or "").strip()
QUELLEN = {}
def sour(q, typ):
    sig = q["Signatur"]
    if sig not in QUELLEN:
        QUELLEN[sig] = f"S{len(QUELLEN)+1}"
    return [f"2 SOUR @{QUELLEN[sig]}@", f"3 PAGE {sig}, Bild {sta.bildnr(q.get('Matricula_Bild') or q.get('Bild'))}, {'' if q.get('STA') else 'S. '}{q['KB_Seite']}: {cl(q['Datum_Quelle'])[:120]}",
            f"3 NOTE {q['Link']} (ID {q['ID']})"]
QUELLEN_A = {}
def sour_a(z):
    """Quelle eines auswärtigen Eintrags (auswaertige_eintraege.csv)"""
    sk = (z["Ort"], z["Pfarrei"], z["Signatur"], z["Link"].split("?")[0])
    if sk not in QUELLEN_A:
        QUELLEN_A[sk] = f"SA{len(QUELLEN_A)+1}"
    if z["Art"] == "Sterbeurkunde":
        return [f"1 SOUR @{QUELLEN_A[sk]}@", f"2 PAGE Nr. {z['Nr']}",
                f"2 NOTE {cl(z['Bemerkung'])} (ID {z['ID']})"]
    return [f"2 SOUR @{QUELLEN_A[sk]}@", f"3 PAGE {z['Signatur']}, Bild {z['Bild']}, Nr. {z['Nr']}: {cl(z['Datum_Quelle'])[:120]}",
            f"3 NOTE {z['Link']} (ID {z['ID']})"]
# Begründungen aus verknuepfungen_manuell.csv den Personen zuordnen
BEGR = defaultdict(list)
for r_ in (L("verknuepfungen_manuell.csv") if os.path.exists(P("verknuepfungen_manuell.csv")) else []):
    b_ = (r_.get("Begruendung") or "").strip()
    if not b_ or (r_.get("Entscheidung") or "").strip().upper() not in ("J", "N"): continue  # offene Vorschläge (?) nicht ins GEDCOM
    kandid = []
    q_ = r_["Quelle"]
    kandid.append(q_ if q_.count(":") == 2 else (f"H:{q_}" if ":" in q_ else f"S:{q_}:D" if f"S:{q_}:D" in pid else f"T:{q_}:K"))
    z_ = r_["Ziel"]
    if z_ != "*":
        kandid.append(z_ if z_.count(":") == 2 else f"T:{z_}:K" if r_["Typ"] == "Heirat->Taufe" else f"H:{z_}:B")
    for k_ in kandid:
        if k_ in pid and b_ not in BEGR[pid[k_]]:
            BEGR[pid[k_]].append(b_)
G = ["0 HEAD", "1 SOUR OFB_HORNEBURG", "2 NAME OFB Horneburg (Kirchenbuch-Erfassung)", "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", "1 LANG German"]
for p, d in sorted(personen.items()):
    vn, nn, nn_voll = bester_name(d)
    G += [f"0 @{p}@ INDI", f"1 NAME {vn} /{nn}/"]
    if nn_voll and nn_voll != nn: G.append(f"2 NICK {nn_voll}")
    if "namenswahl" in d:
        G.append(f"1 NAME {vn} /{d['namenswahl'][1]}/")
    if len(d["g"]) == 1: G.append("1 SEX " + ("M" if "m" in d["g"] else "F"))
    for t in d["taufe"]:
        G += ["1 CHR", f"2 DATE {gd(t['Datum_ISO'])}", "2 PLAC Horneburg, Recklinghausen, Westfalen, Deutschland"]
        paten = ", ".join(x for x in (t["Pate1"], t["Pate2"], t["Pate3"]) if x)
        if paten: G.append(f"2 NOTE Paten: {cl(paten)}")
        G += sour(t, "T")
        if t["Unsicher"]: G.append(f"1 NOTE Taufeintrag unsicher: {cl(t['Unsicher'])}")
    for s in d["tod"]:
        if s["Datum_Tod"]: G += ["1 DEAT", f"2 DATE {gd(s['Datum_Tod'])}"] + ([f"2 CAUS {cl(s['Todesursache'])}"] if s["Todesursache"] else []) + [f"2 AGE {cl(s['Alter'])}"] * bool(s["Alter"]) + sour(s, "S")
        if s["Datum_Begraebnis"]: G += ["1 BURI", f"2 DATE {gd(s['Datum_Begraebnis'])}", "2 PLAC Horneburg, Recklinghausen, Westfalen, Deutschland"] + sour(s, "S")
        if s["Stand_Beruf_Ort"]: G.append(f"1 NOTE Sterbeeintrag{' Standesamt' if s.get('STA') else ''}: {cl(s['Stand_Beruf_Ort'])}")
        if s.get("STA") and (s.get("Geburtsdatum_Geburtsort") or s.get("Eltern")):
            G.append(f"1 NOTE Standesamt: {cl(s.get('Geburtsdatum_Geburtsort'))}; Eltern: {cl(s.get('Eltern')) or '-'}; Ehe: {cl(s.get('Ehepartner')) or '-'}")
    if p.startswith("A"):
        G += ["1 _AUSW J", "1 NOTE Auswärtige Person (nur aus Kirchenbüchern anderer Pfarreien), zählt in keiner Statistik"]
    for z in d["aus"]:
        if z["Art"] == "Taufe" and pid.get(f"A:{z['ID']}:K") == p:   # eigene auswärtige Taufe
            G += ["1 CHR", f"2 DATE {gd(z['Datum_ISO'])}", f"2 PLAC {z['Ort']}, Westfalen, Deutschland"] + sour_a(z)
        elif z["Art"] == "Sterbeurkunde":
            G += sour_a(z)
    for w_ in sorted(d["wt"]): G.append(f"1 NOTE WikiTree: https://www.wikitree.com/wiki/{w_}")
    for b_ in BEGR.get(p, []):
        t_ = "Identifizierung: " + cl(re.sub(r"\s*\[\[([^\]]+)\]\]", r" (\1)", b_))
        teile = [t_[i:i + 200] for i in range(0, len(t_), 200)]
        G.append("1 NOTE " + teile[0]); G += ["2 CONC " + x for x in teile[1:]]
    for f_ in sorted(d["eltern_fam"]): G.append(f"1 FAMC @{f_}@")
    for f_ in sorted(d["ehe_fam"]): G.append(f"1 FAMS @{f_}@")
for r, f in sorted(familien.items(), key=lambda kv: kv[1]["id"]):
    G.append(f"0 @{f['id']}@ FAM")
    if f["mann"]: G.append(f"1 HUSB @{f['mann']}@")
    if f["frau"]: G.append(f"1 WIFE @{f['frau']}@")
    for h in f["heirat"]:
        if h.get("STA"):
            G += ["1 MARR", "2 TYPE Standesamt", f"2 DATE {gd(h['Datum_ISO'])}", "2 PLAC Waltrop, Recklinghausen, Westfalen, Deutschland"]
        else:
            G += ["1 MARR", f"2 DATE {gd(h['Datum_ISO'])}", "2 PLAC Horneburg, Recklinghausen, Westfalen, Deutschland"]
        z = ", ".join(x for x in (h["Zeuge1"], h["Zeuge2"], h["Zeuge3"]) if x)
        if z: G.append(f"2 NOTE Zeugen: {cl(z)}")
        if h["Bemerkung"]: G.append(f"2 NOTE {cl(h['Bemerkung'])[:240]}")
        G += sour(h, "H")
    for z in f["aus_heirat"]:
        G += ["1 MARR", f"2 DATE {gd(z['Datum_ISO'])}", f"2 PLAC {z['Ort']}, Westfalen, Deutschland"]
        if z["Paten_Zeugen"]: G.append(f"2 NOTE Zeugen: {cl(z['Paten_Zeugen'])}")
        G += sour_a(z)
    if f["auswaertig"]:
        G += ["1 _AUSW J", "1 NOTE Familie aus ergänzenden Quellen, zählt in keiner Statistik"]
    for k in sorted({pid[f"T:{t['ID']}:K"] for t in f["taufen"]} | f["tod_kinder"] | f["man_kinder"] | f["aus_kinder"]):
        G.append(f"1 CHIL @{k}@")
for sig, sid in QUELLEN.items():
    if sig.startswith("STA_"):
        tit, url = sta.quellen_titel(sig)
        G += [f"0 @{sid}@ SOUR", f"1 TITL {tit}", f"1 PUBL {url}", "1 NOTE Lizenz CC BY-SA 4.0"]
        continue
    G += [f"0 @{sid}@ SOUR", f"1 TITL Kath. Kirchenbuch Horneburg, St. Maria Magdalena, {sig}",
          f"1 PUBL https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/{sig}/"]
for (ort, pfarrei, sig, url), sid in QUELLEN_A.items():
    if sig == "Sterbeurkunde":
        G += [f"0 @{sid}@ SOUR", f"1 TITL Standesamt {ort}, {sig}"]
    else:
        G += [f"0 @{sid}@ SOUR", f"1 TITL Kath. Kirchenbuch {ort}, {pfarrei}, {sig}", f"1 PUBL {url}"]
G.append("0 TRLR")
with open(P("horneburg_ofb.ged"), "w", encoding="utf-8", newline="\r\n") as f:
    f.write("\n".join(G) + "\n")

print(f"Erwähnungen {len(info)} -> Personen {len(personen)}, Familien {len(familien)}")
print("Auto:", Counter(a['Typ'] for a in AUTO), "Vorschläge:", Counter(v['Typ'] for v in VORSCHLAG))
print("Personen mit Taufe+Tod:", sum(1 for d in personen.values() if d['taufe'] and d['tod']),
      "| Taufe+Heirat:", sum(1 for d in personen.values() if d['taufe'] and d['heirat']),
      "| Konflikte:", len(konflikte))

# Doppelpersonen über gleichen Namen und Beruf (Vorschläge für Jörg) neu suchen
beruf_dubletten.main()
# getrennte Teilbäume mit gleichem Familiennamen (Vorschläge für Jörg) neu suchen
netz_luecken.main()
