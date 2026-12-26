#!/usr/bin/env python3
"""OFB Datteln – verknüpft Taufen, Heiraten und (sobald erfasst) Sterbefälle zu Personen und Familien.

Grundlage ist oer/ofb_link.py (mit Namensvergleich aus ahsen/ofb_link.py), angepasst an die Dattelner Kirchenbücher:
  * Für noch nicht erfasste Jahrgänge bilden Kinder desselben Elternpaars auch ohne Heirat eine Familie,
    und Brautleute ohne gefundene Taufe hängen an den Eltern, die der Heiratseintrag nennt.
  * In KB020 stehen die Altersangaben meist in der Bemerkung („Alter Br. 34 J. 1 M., Braut 18 J. 8 M. 26 T.“
    oder „Alter Br. 26, Braut 22“) sowie vereinzelt rote Geburtszusätze („* 29.11.1802“).
  * Sterbefälle und Dublettenlisten sind optional und werden automatisch einbezogen, sobald sie vorliegen.

Ausgaben in datteln/: verknuepfungen_auto.csv, verknuepfung_vorschlaege.csv, ofb_personen.csv, ofb_familien.csv,
pid_register.csv, fid_register.csv (feste IDs DAT00001 und DATF00001, siehe horneburg/feste_ids.py).
"""
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher
from pathlib import Path

DATTELN = Path(__file__).resolve().parent
sys.path.insert(0, str(DATTELN.parent / "ahsen"))
sys.path.insert(1, str(DATTELN.parent / "oer"))
import tod_link  # noqa: E402
import ofb_link as basis  # noqa: E402  (ahsen/ofb_link.py)
from ofb_link import (feste_ids, geburt_aus_bemerkung, lies_csv, nn_aehnlich, nur_zusatz, ofb, parse_iso,  # noqa: E402
                      schreib_csv, vn_vergleich, Namen)

basis.ORT = "Datteln"
JAHR = 365.25
NAMEN = Namen()
SICHER = 70   # beide Familiennamen und mindestens ein Rufname stimmen, der andere Vorname ist im längeren enthalten

KURZ = [
    (r"\bM\.", "Maria"), (r"\bA\.", "Anna"), (r"\bElis\.", "Elisabeth"), (r"\bBern\.", "Bernard"),
    (r"\bWm\b\.?", "Wilhelm"), (r"\bWilh\.", "Wilhelm"), (r"\bCath\w*[:.]", "Catharina"),
    (r"\bHerm\.", "Hermann"), (r"\bHenr\.", "Henrich"), (r"\bHeinr\.", "Heinrich"),
    (r"\bJoh\.", "Johann"), (r"\bJos\.", "Joseph"), (r"\bTheod\.", "Theodor"),
]
BERUFE = (
    r"Ackersmann|Ackerswirth?s?|Landwirth?s?|Kötter(?:in|n)?|Höfner(?:in|n)?|Tagelöhner|Taglöhner|Leine?weber|Weber|"
    r"Schuster|Schuhmacher|Zimmermann|Colon|Kolon|Müller|Schmied|Schmid|Schreiner|Bäcker|Schenkwirth?|Wirth?|Bergmann|"
    r"Tischler|Schneider|Stellmacher|Radmacher|Maurer|Schäfer|Brinksitzer|Zeller|Kaufmann|Krämer|Bürger|"
    r"Sattler|Böttcher|Färber|Gerber|Bauer|Knecht|Wollspinner|Papiermacher|Strumpfweber|Holzschuhmacher|"
    r"Bierbrauer|Brenner|Drechsler|Gärtner|Schiffer|Fuhrmann|Küster|Lehrer|Händler|Bote|Wächter|Polizeidiener"
)
FUELLWORT = re.compile(
    rf"^(?:dasige|hiesige|ehema?ls|ehmal|verlebte|noch|lebende|beide|die|der|den|des|verstorbene|sel\.|selige|"
    rf"Eheleuten?|und|unverehelichte|Wittib|Witt?we|Vater|Mutter|Hürling|Sohn|Tochter|{BERUFE})\s+",
    re.I,
)
BERUF_ENDE = re.compile(rf"\s+(?:{BERUFE})\b.*$", re.I)
# Abkürzungen in KB025: 'Wilhelm Höv. (Hövener), Maurer u. Gertrud Viehoff', 'Henrich Sieb. (Siebel), Ack. u. Elisabeth …'
ABGEKUERZT = [
    (r"\b\w+\.\s*\(([A-ZÄÖÜ][^\W\d_]+)\)", r"\1"), (r"\bu\.(?:\s+der)?(?=\s)", "und"), (r"\bAck(?:ers?m?|ersl)?\.", "Ackersmann"),
    (r"\bTagl(?:öhn?)?\.", "Taglöhner"), (r"\bLeinew(?:eb)?\.|\bLeinweb\.|\bLeinw\.", "Leinweber"), (r"\bWeb\.", "Weber"),
    (r"\bSchust\.", "Schuster"), (r"\bZimm(?:er?m?)?\.", "Zimmermann"), (r"\bKaufm\.", "Kaufmann"), (r"\bMaur\.", "Maurer"),
    (r"\bSchrein\.", "Schreiner"), (r"\b(?:Drechsl|Faßb|Gußarb)\.\??", "Drechsler"),
]
HAEUFIGE_VORNAMEN = set()   # in den Dattelner Taufen mindestens dreimal belegt, gefüllt in main()
FRAUENNAMEN = set()         # Vornamen, die bei Müttern häufiger stehen als bei Vätern, gefüllt in main()
SCHLUSS = re.compile(r",|\s(?:in|im|aus|bei|auf|von|vom|zu|zum|jetzt|war|wohnhaft|ex)\s.*$|\s(?:in|aus)$")


def vn_lang(vn):
    vn = re.sub(r"[?…]", "", vn or "").replace("ÿ", "y")
    for muster, lang in KURZ:
        vn = re.sub(muster, lang, vn)
    return vn


def vn_v(a, b):
    return vn_vergleich(vn_lang(a), vn_lang(b))


def unklar(a, b):
    return nur_zusatz(vn_lang(a), vn_lang(b))


def nn_klar(nn):
    """Familienname für den Vergleich: Klammern weg, sive/cond: wie genannt."""
    nn = re.sub(r"\(.*?\)", " ", nn or "")
    nn = re.sub(r"\b(?:sive|cond:|condict\w*|vulgo dict\w*)\s", " alias ", nn)
    nn = re.sub(r"[;,]", " alias ", nn)
    if "…" in nn or re.fullmatch(r"\s*N\.?\s*", nn):
        return ""
    return " ".join(nn.split())


def schluessel(nn, braut=False):
    if braut:   # 'Poth, Wittwe des Henrich Lantermann': der Name der Braut zählt, nicht der des verstorbenen Mannes
        nn = re.sub(r",?\s*(?:Witt?we|Wwe|vidua)\b.*$", "", nn or "", flags=re.I)
    return basis.nn_schluessel(NAMEN, nn_klar(nn), braut)


def mutter_schluessel(mutter, vater):
    """Schlüssel des Geburtsnamens. Der eigene Name des Mannes zählt nicht (Frau nach dem Mann genannt)."""
    eigen = schluessel(basis.GEN_SPLIT.split(nn_klar(vater))[0])
    mk = schluessel(mutter)
    if len(mk) > 1:
        return {k for k in mk if k not in eigen and " " not in k} or (mk - eigen)
    return mk - eigen


def nur_andere_schreibung(a, b):
    """Geismann/Geesmann, Höver/Höwer, Berens/Berns, Sinder/Sindern: gleicher Name in anderer Schreibung."""
    return any(SequenceMatcher(None, x.replace("w", "v"), y.replace("w", "v")).ratio() >= 0.8
               for x in a for y in b if min(len(x), len(y)) >= 4)


def ist_vorname(wort):
    return ofb.ist_vorname(vn_lang(wort)) or wort.strip(".,;:?").lower() in HAEUFIGE_VORNAMEN


def bezugsperson(text):
    """('Theodor', 'Denninghaus') aus 'Ackersmann Theodor Denninghaus in Meckinghoven'. None, wenn nicht sicher."""
    t = " ".join(re.sub(r"\(.*?\)", " ", text or "").split())
    t = re.sub(r"[†+]", " ", t).strip()
    while (n := FUELLWORT.sub("", t)) != t:
        t = n
    t = SCHLUSS.split(t)[0].strip()
    if len((ohne := BERUF_ENDE.sub("", t).strip()).split()) > 1:   # 'Henrich Kötter': hier ist Kötter der Familienname
        t = ohne
    worte = t.split()
    i = 0
    while i < len(worte) - 1 and (ist_vorname(worte[i]) or re.search(r"[.:]$", worte[i])):
        i += 1
    if not i or not worte[i][:1].isupper():
        return None
    vn, nn = " ".join(worte[:i]), " ".join(worte[i:])
    return (vn, nn) if schluessel(nn) else None


def eltern_lesen(text):
    """(Vater, Mutter) aus Br_Eltern/Braut_Eltern, je (VN, NN) oder None."""
    t = (text or "").strip()
    for muster, lang in ABGEKUERZT:
        t = re.sub(muster, lang, t)
    t = re.sub(r"^((?:\S+\s+){0,3}Eheleute)\s+und\s", r"\1 ", t)
    if re.match(r"(?:die\s+)?(?:unverehelichte\s+)?Mutter\b", t, re.I):
        return None, bezugsperson(t)
    t_clean = re.sub(r"\(.*?\)", " ", t)
    teile = re.split(r",?\s+(?:und|et|&)\s+(?=[^a-zäöü]|anna\b|angela\b|elis\w*\b|maria\b|cath\w*\b|gert\w*\b)",
                     t_clean, maxsplit=1)
    if len(teile) == 1 and "," in t_clean:
        # z. B. 'Henrich Grimm Landwirth in Rapen, Elisabeth Lichtenfeld'
        kandidat = t_clean.split(",", 1)
        if bezugsperson(kandidat[1]):
            teile = kandidat
    v, m = bezugsperson(teile[0]), bezugsperson(teile[1]) if len(teile) > 1 else None
    if v and not m and all(w.strip(".,;:?").lower() in FRAUENNAMEN for w in v[0].split()):
        return None, v   # nur die Mutter genannt, z. B. 'Anna Maria Honacker, Magd in Bockum'
    return v, m


def _alter_zu_geburt(heirat, text):
    """Parst Altersangaben wie '34 J. 1 M.', '31 J 1 M 7 Tage', '24 Jahre 6 Monate 9 Tage', '26'."""
    if not text:
        return None, None
    m = re.search(
        r"(\d+)\s*(\?)?\s*(?:Jahre?|J\.?)(?=\s|$|[.,;])(\s*\?)?"
        r"(?:\s*(\d+)\s*(\?)?\s*(?:Monate?|Mon\.?|M\.?)(?=\s|$|[.,;])(\s*\?)?)?"
        r"(?:\s*(\d+)\s*(\?)?\s*(?:Tage?|T\.?)(?=\s|$|[.,;]))?",
        text,
    )
    if m:
        j, mo, t = (int(m.group(i) or 0) for i in (1, 4, 7))
        if not 12 <= j <= 95:
            return None, None
        monat = heirat.year * 12 + heirat.month - 1 - j * 12 - mo
        g = date(monat // 12, monat % 12 + 1, 1) + timedelta(days=heirat.day - 1 - t)
        if m.group(2) or m.group(3) or m.group(5) or m.group(6):
            return g, 400
        return g, 400 if not m.group(4) and not m.group(7) else 35 if not m.group(7) else 0
    m = re.match(r"\s*(\d{2})\s*(\?)?(?:\s*$|[.,;])", text)
    if m:
        j = int(m.group(1))
        if 12 <= j <= 95:
            monat = heirat.year * 12 + heirat.month - 1 - j * 12
            return date(monat // 12, monat % 12 + 1, 1) + timedelta(days=heirat.day - 1), 400
    return None, None


def geburt_errechnet(heirat, herkunft_stand, bemerkung, rolle):
    """(Geburtstag, Genauigkeit in Tagen) aus Herkunft/Stand oder Bemerkung (KB020: 'Alter Br. ..., Braut ...')."""
    # Direkter Geburtszusatz in Bemerkung, z. B. 'roter Zusatz bei Braut: * 29.11.1802'
    wer = r"(?:Bräutigam|Br\.?)" if rolle == "B" else r"Braut"
    m_geb = re.search(rf"{wer}[^;]*?\*\s*(\d{{1,2}})\.(\d{{1,2}})\.(\d{{4}})", bemerkung or "")
    if m_geb:
        try:
            return date(int(m_geb.group(3)), int(m_geb.group(2)), int(m_geb.group(1))), 0
        except ValueError:
            pass
    g, gen = _alter_zu_geburt(heirat, herkunft_stand)
    if g:
        return g, gen
    # Alter-Block in Bemerkung: 'Alter Br. 34 J. 1 M., Braut 18 J. 8 M. 26 T.'
    m_alt = re.search(r"Alter\s+([^;]+)", bemerkung or "")
    if m_alt:
        block = m_alt.group(1)
        if rolle == "B":
            m_b = re.search(r"(?:Bräutigam|Br\.?)\s*([^,;]+)", block)
            if m_b:
                return _alter_zu_geburt(heirat, m_b.group(1))
        else:
            m_f = re.search(r"Braut\s*([^,;]+)", block)
            if m_f:
                return _alter_zu_geburt(heirat, m_f.group(1))
    return None, None


class Gruppen:
    def __init__(self):
        self.p = {}

    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def elternpaar_passt(a, b):
    """Punkte wie in ahsen/ofb_link.py: gleicher Name von Vater und Mutter (Geburtsname). 0 = passt nicht."""
    v, m = vn_v(a["vvn"], b["vvn"]), vn_v(a["mvn"], b["mvn"])
    if not (a["vk"] & b["vk"] and a["mk"] & b["mk"]):
        if "zusatz" in (v, m) or not (a["vk"] & b["vk"] or a["mk"] & b["mk"]):
            return 0
        if not (nur_andere_schreibung(a["vk"], b["vk"]) and nur_andere_schreibung(a["mk"], b["mk"])):
            return 0
    if "anders" in (v, m):
        return 0
    return 60 + sum({"gleich": 15, "teil": 10, "zusatz": 0}[x] for x in (v, m))


def lies_optional(pfad):
    return lies_csv(pfad) if pfad.exists() else []


def main():
    doppelt = {z["ID"]: z["Haupteintrag"] for n in ("taufen", "heiraten")
               for z in lies_optional(DATTELN / f"{n}_datteln_dubletten.csv")}
    taufen = [t for t in lies_csv(DATTELN / "taufen_datteln.csv") if t["ID"] not in doppelt]
    heiraten = [h for h in lies_csv(DATTELN / "heiraten_datteln.csv") if h["ID"] not in doppelt]
    tauf, heir = {t["ID"]: t for t in taufen}, {h["ID"]: h for h in heiraten}
    manuell = DATTELN / "verknuepfungen_manuell.csv"
    if not manuell.exists():
        schreib_csv(manuell, ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund", "Person", "Begruendung"], [])
    ja, nein = {}, set()
    for z in lies_csv(manuell):
        if z["Entscheidung"] == "J":
            ja[z["Typ"], z["Quelle"]] = z["Ziel"]
        elif z["Entscheidung"] in ("N", "VERBOTEN"):
            nein.add((z["Typ"], z["Quelle"], z["Ziel"]))
    verboten = lambda typ, q, z: (typ, q, z) in nein or (typ, q, "*") in nein   # noqa: E731
    auto, vorschlag = [], []

    # ------------------------------------------------------------ Einträge vorbereiten
    weg = {z["ID"] for z in lies_optional(DATTELN / "sterbefaelle_datteln_dubletten.csv")}
    sterbefaelle = [s for s in lies_optional(DATTELN / "sterbefaelle_datteln.csv") if s["ID"] not in weg]
    tote = {s["ID"]: s for s in sterbefaelle}
    for s in sterbefaelle:
        s["_d"] = parse_iso(s["Datum_Tod"]) or parse_iso(s["Datum_Begraebnis"])
    index = defaultdict(list)
    for t in taufen:
        d = parse_iso(t["Datum_ISO"])
        t["_geb"] = geburt_aus_bemerkung(t["Bemerkung"], d) if d else None
        t["_d"] = t["_geb"] or d
        kind = re.search(r"Kind im Buch „([^“?]+)“", t["Bemerkung"])
        t["_vk"], t["_mk"] = schluessel(t["Vater_Nachname"]), mutter_schluessel(t["Mutter_Nachname"], t["Vater_Nachname"])
        t["_kk"] = (t["_vk"] or t["_mk"]) | (schluessel(kind[1]) if kind else set())
        for k in t["_kk"]:
            index[k].append(t)
    belegt = Counter(w.strip(".,;:?").lower() for t in taufen for f in ("Kind_Vorname", "Vater_Vorname", "Mutter_Vorname")
                     for w in t[f].split())
    nachnamen = Counter(w.strip(".,;:?").lower() for t in taufen for f in ("Vater_Nachname", "Mutter_Nachname") for w in t[f].split())
    HAEUFIGE_VORNAMEN.update(w for w, n in belegt.items() if n >= 3 and len(w) > 2 and n > nachnamen[w])
    muetter, vaeter = (Counter(w.strip(".,;:?").lower() for t in taufen for w in t[f].split()) for f in ("Mutter_Vorname", "Vater_Vorname"))
    FRAUENNAMEN.update(w for w, n in muetter.items() if n >= 3 and n > vaeter[w])
    partner = {}
    for h in heiraten:
        h["_d"] = parse_iso(h["Datum_ISO"])
        ws = h.get("Witwenstand", "")
        for r, f, g in (("B", "Br", "m"), ("F", "Braut", "w")):
            geb, genau = geburt_errechnet(h["_d"], h[f + "_Herkunft_Stand"], h["Bemerkung"], r) if h["_d"] else (None, None)
            v, m = eltern_lesen(h[f + "_Eltern"])
            ist_witwe = bool(re.search(r"Br(?:äutigam|\.?)\s+Witt?wer", ws, re.I)) if r == "B" else bool(re.search(r"Braut\s+Witt?we", ws, re.I))
            partner[f"{h['ID']}:{r}"] = dict(h=h, vn=h[f + "_VN"], nn=h[f + "_NN"], k=schluessel(h[f + "_NN"], r == "F"), g=g,
                                             geb=geb, genau=genau, v=v, m=m, witwe=ist_witwe)

    # ------------------------------------------------------------ frühere Ehen, am Eintrag vermerkt
    fruehere = []
    for h in heiraten:
        for satz in h["Bemerkung"].split(";"):
            if "frühere Ehe" not in satz:
                continue
            for ziel in re.findall(r"DAT_\w+-\d{3}-\d\d", satz):
                r = ("F" if "der Braut" in satz and "des Bräutigams" not in satz else
                     "B" if "des Bräutigams" in satz or partner[h["ID"] + ":B"]["witwe"] else "F")
                q, z = f"{h['ID']}:{r}", f"{ziel}:{r}"
                if z not in partner or verboten("Heirat->Heirat", q, z):
                    continue
                grund = " ".join(satz.split())
                if re.search(r"vielleicht|wohl frühere|\baber\b", satz) and ja.get(("Heirat->Heirat", q)) != z:
                    vorschlag.append(["", "Heirat->Heirat", q, z, 60, grund])
                    continue
                fruehere.append((q, z))
                auto.append(["", "Heirat->Heirat", q, z, grund])
    person = Gruppen()
    for q, z in fruehere:
        person.u("H:" + q, "H:" + z)

    # ------------------------------------------------------------ Heirat -> eigene Taufe
    eigene = {}   # <Heirat>:B/F -> Taufe
    gewaehlt = {}
    for q, p in partner.items():
        if ("Heirat->Taufe", q) in ja:
            eigene[q] = ja["Heirat->Taufe", q]
            continue
        if not p["h"]["_d"] or not p["k"]:
            continue
        kand = []
        for t in {t["ID"]: t for k in p["k"] for t in index[k]}.values():
            if not t["_d"] or t["Geschlecht"] not in ("", p["g"]) or verboten("Heirat->Taufe", q, t["ID"]):
                continue
            alter = (p["h"]["_d"] - t["_d"]).days / JAHR
            vn = vn_v(p["vn"], t["Kind_Vorname"])
            if vn == "anders" or not 15 <= alter <= 80:
                continue
            if p["geb"]:
                ab = abs((t["_d"] - p["geb"]).days)
                if ab > (1150 if p["genau"] > 35 else 400):
                    continue
                if p["genau"] == 0 and ab <= (5 if t["_geb"] else 21):
                    zeit, text = 50, f"errechneter Geburtstag {p['geb']} passt ({ab} Tage Abstand)"
                elif p["genau"] <= 35 and ab <= 45:
                    zeit, text = 35, f"Alter passt auf {ab} Tage"
                elif p["genau"] > 35 and ab <= 430:
                    zeit, text = 25, f"Alter bei der Heirat {alter:.1f} Jahre, genannt {(p['h']['_d'] - p['geb']).days / JAHR:.0f}"
                elif p["genau"] <= 35 and 360 <= ab <= 370:
                    zeit, text = 25, "Alter bei der Heirat um genau ein Jahr verzählt"
                else:
                    zeit, text = 10, f"Alter weicht um {ab} Tage ab"
            elif alter <= 50:
                zeit, text = 10, f"Alter bei der Heirat {alter:.1f} Jahre"
            else:
                continue
            v_ok = m_ok = streit = False
            hinweis = []
            if p["v"] and t["Vater_Vorname"]:
                v_ok = vn_v(p["v"][0], t["Vater_Vorname"]) != "anders"
                streit |= not v_ok
                hinweis.append("Vater passt" if v_ok else f"Vater heißt in der Taufe {t['Vater_Vorname']}")
            if p["m"] and (t["_mk"] or t["Mutter_Vorname"]):
                vn_m = vn_v(p["m"][0], t["Mutter_Vorname"])
                mk = schluessel(p["m"][1])
                if mk & t["_mk"] or nur_andere_schreibung(mk, t["_mk"]):
                    m_ok = vn_m != "anders"
                elif t["_mk"] and not nn_aehnlich(t["Mutter_Nachname"], re.findall(r"[^\W\d_]+", p["m"][1])):
                    streit = True
                hinweis.append("Mutter passt" if m_ok else f"Mutter heißt in der Taufe {t['Mutter_Vorname']} {t['Mutter_Nachname']}")
            punkte = zeit + {"gleich": 20, "teil": 12, "zusatz": 5}[vn] + 20 * v_ok + 20 * m_ok - 25 * streit
            sicher = not streit and ((zeit == 50 and (v_ok or m_ok)) or (zeit >= 25 and v_ok and m_ok))
            kand.append((punkte, sicher, zeit, t["ID"], "; ".join([f"{t['Kind_Vorname']} ({t['Datum_ISO']})", text, *hinweis])))
        kand.sort(key=lambda x: (-x[0], x[3]))
        if not kand:
            if p["geb"] and p["genau"] == 0 and p["v"]:   # Geburtstag und Eltern passen, der Familienname weicht ab
                for t in taufen:
                    if (not t["_geb"] or abs((t["_geb"] - p["geb"]).days) > 3 or t["Geschlecht"] not in ("", p["g"])
                            or vn_v(p["vn"], t["Kind_Vorname"]) == "anders" or vn_v(p["v"][0], t["Vater_Vorname"]) == "anders"
                            or verboten("Heirat->Taufe", q, t["ID"])):
                        continue
                    mk = schluessel(p["m"][1]) if p["m"] else set()
                    m_ok = bool(mk & t["_mk"] or nur_andere_schreibung(mk, t["_mk"])) and vn_v(p["m"][0], t["Mutter_Vorname"]) != "anders"
                    kand.append((80 if m_ok else 45, m_ok, 50, t["ID"], f"{t['Kind_Vorname']} ({t['Datum_ISO']}); errechneter Geburtstag {p['geb']} "
                                 f"passt; Vorname des Vaters passt, Mutter {'passt' if m_ok else 'nicht'}; Familienname weicht ab, in der Taufe "
                                 f"{t['Vater_Vorname']} {t['Vater_Nachname']} und {t['Mutter_Vorname']} {t['Mutter_Nachname']}"))
                kand.sort(key=lambda x: (-x[0], x[3]))
        if not kand:
            continue
        beste = kand[0]
        if beste[1] and (len(kand) == 1 or beste[0] - kand[1][0] >= 20):
            eigene[q] = beste[3]
            gewaehlt[q] = beste
        else:
            vorschlag += [["", "Heirat->Taufe", q, k[3], k[0], k[4]] for k in kand[:3] if k[0] >= 45]
    # Dieselbe Taufe bei zwei Heiraten nur, wenn es dieselbe Person sein kann
    je_taufe = defaultdict(list)
    for q in eigene:
        je_taufe[eigene[q]].append(q)
    for tid, qs in je_taufe.items():
        qs.sort(key=lambda q: partner[q]["h"]["Datum_ISO"])
        for a, b in zip(qs, qs[1:]):
            if person.f("H:" + a) != person.f("H:" + b) and not partner[b]["witwe"]:
                weg_q = min((a, b), key=lambda q: gewaehlt.get(q, (999,))[0])
                if weg_q in gewaehlt and weg_q in eigene:
                    k = gewaehlt[weg_q]
                    del eigene[weg_q]
                    vorschlag.append(["", "Heirat->Taufe", weg_q, tid, k[0], k[4] + "; Taufe passt auch zu einer anderen Heirat ohne Hinweis auf Witwenstand"])
    for a, b in fruehere:
        if a in eigene and b in eigene and eigene[a] != eigene[b]:
            for q in (a, b):
                if q in gewaehlt:
                    vorschlag.append(["", "Heirat->Taufe", q, eigene.pop(q), gewaehlt[q][0], gewaehlt[q][4] + "; bei der anderen Ehe derselben Person passt eine andere Taufe"])
    for q, tid in eigene.items():
        person.u("H:" + q, f"T:{tid}:K")
        if q in gewaehlt:
            auto.append(["", "Heirat->Taufe", q, tid, gewaehlt[q][4]])

    # ------------------------------------------------------------ Elternpaare
    saetze = {}
    for t in taufen:
        if t["_vk"] and t["_d"]:
            saetze["T:" + t["ID"]] = dict(vk=t["_vk"], mk=t["_mk"], vvn=t["Vater_Vorname"], mvn=t["Mutter_Vorname"], d=t["_d"],
                                          vnn=t["Vater_Nachname"], mnn=t["Mutter_Nachname"])
    for q, p in partner.items():
        if p["v"] and p["m"] and p["geb"]:
            saetze["E:" + q] = dict(vk=schluessel(p["v"][1]), mk=mutter_schluessel(p["m"][1], p["v"][1]), vvn=p["v"][0], mvn=p["m"][0],
                                    d=p["geb"], vnn=p["v"][1], mnn=p["m"][1])
    paare = {}
    je_mann, je_frau = defaultdict(list), defaultdict(list)
    for h in heiraten:
        if h["_d"]:
            b, f = partner[h["ID"] + ":B"], partner[h["ID"] + ":F"]
            paare[h["ID"]] = dict(vk=b["k"], mk=f["k"], vvn=b["vn"], mvn=f["vn"], d=h["_d"], text=f"{b['vn']} {b['nn']} ⚭ {f['vn']} {f['nn']} {h['Datum_ISO']}")
            geb = f["geb"] or (tauf[eigene[h["ID"] + ":F"]]["_d"] if h["ID"] + ":F" in eigene else None)
            paare[h["ID"]]["geb_f"] = geb
            for k in b["k"]:
                je_mann[k].append(h["ID"])
            for k in f["k"]:
                je_frau[k].append(h["ID"])
    familie = Gruppen()
    offen = []
    typ_von = lambda s: "Taufe->Heirat" if s[0] == "T" else "Eltern->Heirat"   # noqa: E731
    for s, a in sorted(saetze.items()):
        typ = typ_von(s)
        if (typ, s[2:]) in ja:
            familie.u(s, "H:" + ja[typ, s[2:]])
            continue
        kand = []
        for hid in sorted({i for k in a["vk"] for i in je_mann[k]} | {i for k in a["mk"] for i in je_frau[k]}):
            if verboten(typ, s[2:], hid) or (s[0] == "E" and s[2:-2] == hid):
                continue
            b = paare[hid]
            jahre = (a["d"] - b["d"]).days / JAHR
            if not -2 <= jahre <= 30:
                continue
            hinweis = []
            punkte = elternpaar_passt(a, b)
            if not punkte:
                if not a["vk"] & b["vk"]:
                    continue
                v, m = vn_v(a["vvn"], b["vvn"]), vn_v(a["mvn"], b["mvn"])
                if a["mk"] and not nn_aehnlich(a["mnn"], re.findall(r"[^\W\d_]+", h_nn := heir[hid]["Braut_NN"])):
                    continue
                if "anders" in (v, m) or "zusatz" in (v, m):
                    continue
                punkte = 55
                hinweis.append(f"Mutter hier {a['mnn']}, Braut {h_nn}" if a["mk"] else "Mutter in der Taufe ohne Geburtsnamen")
            if unklar(a["vvn"], b["vvn"]) or unklar(a["mvn"], b["mvn"]):
                hinweis.append(f"Vornamen weichen ab, hier {a['vvn']} / {a['mvn']}")
            if jahre < 0:
                hinweis.append("vor der Heirat geboren")
            if b["geb_f"] and not 14 <= (a["d"] - b["geb_f"]).days / JAHR <= 50:
                hinweis.append(f"Mutter wäre {(a['d'] - b['geb_f']).days / JAHR:.0f} Jahre alt")
            kand.append((punkte - 15 * len(hinweis), hinweis, hid, jahre))
        kand.sort(key=lambda x: (-x[0], abs(x[3]), x[2]))
        if len(kand) == 1 and not kand[0][1] and kand[0][0] >= SICHER:
            hid = kand[0][2]
            familie.u(s, "H:" + hid)
            auto.append(["", typ, s[2:], hid, f"Eltern = Brautpaar ({paare[hid]['text']}), {kand[0][3]:.1f} Jahre nach der Heirat"])
            continue
        for punkte, hinweis, hid, _ in kand[:3]:
            if len(kand) > 1:
                hinweis = hinweis + [f"{len(kand)} mögliche Heiraten"]
            vorschlag.append(["", typ, s[2:], hid, punkte, f"Brautpaar {paare[hid]['text']}" + (f" ({', '.join(hinweis)})" if hinweis else "")])
        if a["mk"]:
            offen.append(s)

    # Geschwister ohne gefundene Heirat der Eltern
    def geschwister(x, y):
        a, b = saetze[x], saetze[y]
        p = elternpaar_passt(a, b)
        if p < SICHER or unklar(a["vvn"], b["vvn"]) or unklar(a["mvn"], b["mvn"]) or abs((a["d"] - b["d"]).days) > 25 * JAHR:
            return False
        return not (verboten("Geschwister", x[2:], y[2:]) or verboten("Geschwister", y[2:], x[2:]))
    nach_name = defaultdict(list)
    for s in offen:
        for f in ("vk", "mk"):
            for k in saetze[s][f]:
                nach_name[f, k].append(s)
    nachbarn = defaultdict(set)
    for liste in nach_name.values():
        for i, x in enumerate(liste):
            for y in liste[i + 1:]:
                if geschwister(x, y):
                    nachbarn[x].add(y)
                    nachbarn[y].add(x)
    fertig = set()
    for s in sorted(nachbarn, key=lambda x: (saetze[x]["d"], x)):
        if s in fertig:
            continue
        gruppe, rest = {s}, [s]
        while rest:
            for y in nachbarn[rest.pop()] - gruppe:
                gruppe.add(y)
                rest.append(y)
        fertig |= gruppe
        teile = []
        for x in sorted(gruppe, key=lambda x: (saetze[x]["d"], x)):
            teil = next((t for t in teile if all(y in nachbarn[x] for y in t)), None)
            if teil:
                teil.append(x)
            else:
                teile.append([x])
        for teil in teile:
            a = saetze[teil[0]]
            eltern_txt = f"{a['vvn']} {a['vnn']} und {a['mvn']} {a['mnn']}"
            for x in teil[1:]:
                familie.u(x, teil[0])
                auto.append(["", "Geschwister", x[2:], teil[0][2:], f"gleiche Eltern ({eltern_txt}), keine Heirat gefunden"])
            if teil is not teile[0]:
                ziel = next(y for t in teile for y in t if t is not teil and any(y in nachbarn[x] for x in teil))
                b = saetze[ziel]
                vorschlag.append(["", "Geschwister", teil[0][2:], ziel[2:], 60, f"Eltern ähnlich, hier {eltern_txt}, dort {b['vvn']} {b['vnn']} und {b['mvn']} {b['mnn']}"])
    for (typ, q), z in ja.items():
        if typ == "Geschwister":
            familie.u(*(("E:" if x[-2] == ":" else "T:") + x for x in (q, z)))
    for q, tid in eigene.items():
        if "E:" + q in saetze and "T:" + tid in saetze:
            a, b = familie.f("E:" + q), familie.f("T:" + tid)
            ha, hb = ({x for x in list(familie.p) if x[0] == "H" and familie.f(x) == y} for y in (a, b))
            if not (ha and hb and ha != hb):
                familie.u(a, b)
    for a, b in fruehere:
        if "E:" + a in saetze and "E:" + b in saetze:
            fa, fb = familie.f("E:" + a), familie.f("E:" + b)
            ha, hb = ({x for x in list(familie.p) if x[0] == "H" and familie.f(x) == y} for y in (fa, fb))
            if not (ha and hb and ha != hb):
                familie.u(fa, fb)

    # ------------------------------------------------------------ Familien und Personen bilden
    mitglieder = defaultdict(list)
    for h in heiraten:
        mitglieder[familie.f("H:" + h["ID"])].append("H:" + h["ID"])
    for s in saetze:
        mitglieder[familie.f(s)].append(s)
    fam = []
    for liste in mitglieder.values():
        ehen = [x for x in liste if x[0] == "H"]
        kinder = [x for x in liste if x[0] != "H"]
        einzel = {(lambda k: person.f(k) if k in person.p else k)("H:" + x[2:] if x[0] == "E" else x + ":K") for x in kinder}
        if not ehen and len(einzel) < 2 and not any(x[0] == "T" and x[2:] in je_taufe for x in kinder):
            continue
        if len(ehen) > 1:
            print("  ! zwei Heiraten in einer Familie:", ehen)
        fam.append((sorted(ehen), sorted(kinder, key=lambda x: (saetze[x]["d"], x))))
    fam.sort(key=lambda f: min([heir[x[2:]]["Datum_ISO"] or "9999" for x in f[0]] + [saetze[x]["d"].isoformat() for x in f[1]]))
    for ehen, kinder in fam:
        for r, e in (("V", "B"), ("M", "F")):
            knoten = [f"H:{x[2:]}:{e}" for x in ehen] + [(f"T:{x[2:]}:{r}" if x[0] == "T" else f"H:{x[2:]}:{r}") for x in kinder]
            for k in knoten[1:]:
                person.u(knoten[0], k)
            person.f(knoten[0])
        for x in kinder:
            person.f(f"T:{x[2:]}:K" if x[0] == "T" else f"H:{x[2:]}")

    def nennung(x):
        """(Vorname, Familienname) einer Erwähnung."""
        art, eid, *rolle = x.split(":")
        if art == "S":
            return tote[eid]["VN"], tote[eid]["NN"]
        if art == "T":
            t = tauf[eid]
            return {"K": (t["Kind_Vorname"], t["Vater_Nachname"] or t["Mutter_Nachname"]), "V": (t["Vater_Vorname"], t["Vater_Nachname"]),
                    "M": (t["Mutter_Vorname"], t["Mutter_Nachname"])}[rolle[0]]
        p = partner[f"{eid}:{rolle[0]}"]
        return (p["vn"], p["nn"]) if len(rolle) == 1 else p[{"V": "v", "M": "m"}[rolle[1]]]

    # ------------------------------------------------------------ Sterbefälle (optional)
    tod_von = {}
    if sterbefaelle:
        im_netz = set(person.p)
        for t in taufen:
            person.f(f"T:{t['ID']}:K")
        erw = defaultdict(list)
        for x in person.p:
            erw[person.f(x)].append(x)
        leute = {}
        for x, reihe in erw.items():
            t = next((tauf[y[2:-2]] for y in sorted(reihe) if y[0] == "T" and y.endswith(":K")), None)
            ehen = sorted((y[2:] for y in reihe if re.fullmatch(r"H:[^:]+:[BF]", y)), key=lambda q: partner[q]["h"]["Datum_ISO"])
            rolle = {y.rsplit(":", 1)[1] for y in reihe}
            genannt = [n for y in reihe if (n := nennung(y))]
            k = set().union(*(t["_kk"] if y.endswith(":K") else schluessel(nennung(y)[1], True) for y in reihe))
            geb = (t["_d"], 0, not t["_geb"]) if t and t["_d"] else None
            if not geb:
                geb = min(((partner[q]["geb"], partner[q]["genau"], False) for q in ehen if partner[q]["geb"]), key=lambda g: g[1], default=None)
            eltern_ = (t["Vater_Vorname"], t["_vk"], t["Mutter_Vorname"], t["_mk"], f"{t['Mutter_Vorname']} {t['Mutter_Nachname']}") if t else None
            for q in ehen:
                pv, pm = partner[q]["v"], partner[q]["m"]
                if not eltern_ and (pv or pm):
                    eltern_ = (pv[0] if pv else "", schluessel(pv[1]) if pv else set(), pm[0] if pm else "", schluessel(pm[1]) if pm else set(),
                               " ".join(pm or ()))
            ziel = ehen[0] if ehen else t["ID"] if t else min(reihe)[2:]
            leute[x] = dict(g="m" if rolle & {"B", "V"} else "w" if rolle & {"F", "M"} else t["Geschlecht"] if t else "",
                            vn=[n[0] for n in genannt], k=k, nn=[t["Vater_Nachname"], t["Mutter_Nachname"]] if t else [n[1] for n in genannt], geb=geb, eltern=eltern_, ehen=[], kinder=[], ziel=ziel, taufe=bool(t),
                            rand=tod_link.todestag_am_rand(t["Bemerkung"], t["_d"].year) if t and t["_d"] else None,
                            ids=([t["ID"]] if t else []) + [q[:-2] for q in ehen])
        for ehen, kinder in fam:
            h = heir[ehen[0][2:]] if ehen else None
            x = kinder[0] if kinder else None
            a, b = ((f"H:{h['ID']}:{e}" if h else f"T:{x[2:]}:{r}" if x[0] == "T" else f"H:{x[2:]}:{r}") for r, e in (("V", "B"), ("M", "F")))
            for i, j in ((a, b), (b, a)):
                vn, nn = nennung(j)
                leute[person.f(i)]["ehen"].append((vn, schluessel(nn, True), h["_d"] if h else None))
                leute[person.f(i)]["kinder"] += [saetze[y]["d"] for y in kinder]
        haeufig = Counter(w.strip(".,;:?").lower() for t in taufen for f in ("Kind_Vorname", "Vater_Vorname", "Mutter_Vorname") for w in t[f].split())
        vorname = lambda w: ofb.ist_vorname(w) or haeufig[w.strip(".,;:?").lower()] >= 3   # noqa: E731
        werkzeug = dict(schluessel=schluessel, vn_v=vn_v, aehnlich=nur_andere_schreibung, ist_vorname=vorname)
        neu, neu_v, tod_von, taufhinweis = tod_link.zuordnen(sterbefaelle, leute, werkzeug, ja, verboten)
        auto += neu
        vorschlag += neu_v
        for (typ, q), z in ja.items():
            if typ == "Tod->Person":
                tod_von[q] = person.f(f"T:{z}:K" if z in tauf else f"{'T' if z.split(':')[0] in tauf else 'H'}:{z}")
        for x, y, sid, text in taufhinweis:
            q, tid = leute[x]["ziel"], leute[y]["ziel"]
            if q in partner and tid in tauf and not verboten("Heirat->Taufe", q, tid):
                alt = next((z for z in vorschlag if z[1:4] == ["Heirat->Taufe", q, tid]), None)
                if alt:
                    alt[4] += 30
                    alt[5] += f"; Sterbefall {sid} spricht dafür ({text})"
                else:
                    vorschlag.append(["", "Heirat->Taufe", q, tid, 75, f"{tauf[tid]['Kind_Vorname']} ({tauf[tid]['Datum_ISO']}); Sterbefall {sid} nennt für die "
                                      f"verheiratete Person ein Alter, das zu dieser Taufe passt ({text})"])
        im_netz = {person.f(x) for x in im_netz}
        person.p = {x: y for x, y in person.p.items() if person.f(x) in im_netz}
        tod_von = {s: x for s, x in tod_von.items() if x in im_netz}
        for sid, x in tod_von.items():
            person.u(f"S:{sid}:T", x)

    fids = feste_ids([e + k for e, k in fam], ["DATF"] * len(fam), list(range(len(fam))), {"DATF": 5}, DATTELN / "fid_register.csv",
                     DATTELN / "fid_verlauf.csv", "Schluessel", "FID")
    gruppen = defaultdict(list)
    for x in person.p:
        gruppen[person.f(x)].append(x)
    wurzeln = sorted(gruppen)

    def tag(x):
        art, eid, rolle = re.match(r"([THS]):([^:]+):(.+)$", x).groups()
        if art == "S":
            return "9999", 9, x
        d = tauf[eid]["Datum_ISO"] if art == "T" else heir[eid]["Datum_ISO"]
        return (d or "9999", "K B F V M".split().index(rolle[0]), x)
    pids = dict(zip(wurzeln, feste_ids([sorted(gruppen[w]) for w in wurzeln], ["DAT"] * len(wurzeln),
                                       [min(map(tag, gruppen[w])) for w in wurzeln], {"DAT": 5},
                                       DATTELN / "pid_register.csv", DATTELN / "pid_verlauf.csv", "Erwaehnung", "PID")))
    pid = lambda x: pids[person.f(x)]   # noqa: E731

    eltern, zeilen_f = {}, []
    for fid, (ehen, kinder) in zip(fids, fam):
        h = heir[ehen[0][2:]] if ehen else None
        erstes = kinder[0] if kinder else None
        anker = lambda r, e: f"H:{h['ID']}:{e}" if h else (f"T:{erstes[2:]}:{r}" if erstes[0] == "T" else f"H:{erstes[2:]}:{r}")   # noqa: E731
        mann, frau = pid(anker("V", "B")), pid(anker("M", "F"))
        kpids = list(dict.fromkeys(pid(f"T:{x[2:]}:K" if x[0] == "T" else f"H:{x[2:]}") for x in kinder))
        for k in kpids:
            if k in eltern and eltern[k] != fid:
                print(f"  ! {k} hat zwei Elternfamilien: {eltern[k]}, {fid}")
            eltern.setdefault(k, fid)
        zeilen_f.append([fid, h["ID"] if h else "", h["Datum_ISO"] if h else "", mann, frau, len(kpids), ",".join(kpids),
                         ",".join(x[2:] for x in kinder if x[0] == "T")])
    zeilen_p, eigene_t = [], {}
    for w in sorted(wurzeln, key=pids.get):
        reihe = sorted(gruppen[w], key=tag)
        k = [x for x in reihe if x[0] == "T" and x.endswith(":K")]
        if len(k) > 1:
            print("  ! mehrere Taufen einer Person:", k)
        ehen = [x[2:-2] for x in reihe if re.fullmatch(r"H:[^:]+:[BF]", x)]
        namen = [tuple(n) for x in (k or [x for x in reihe if re.fullmatch(r"H:[^:]+:[BF]", x)] or [x for x in reihe if x[0] != "S"]) for n in [nennung(x)]]
        name = Counter(namen).most_common(1)[0][0]
        weitere = [n for n in dict.fromkeys(" ".join(nennung(x)).strip() for x in reihe) if n and n != " ".join(name).strip()]
        rolle = {x.rsplit(":", 1)[1] for x in reihe}
        gestorben = [tote[x[2:-2]] for x in reihe if x[0] == "S"]
        if len(gestorben) > 1:
            print("  ! mehrere Sterbefälle einer Person:", [s["ID"] for s in gestorben])
        s = gestorben[0] if gestorben else None
        t = tauf[k[0][2:-2]] if k else None
        g = "m" if rolle & {"B", "V"} else "w" if rolle & {"F", "M"} else t["Geschlecht"] if t else ""
        if rolle & {"B", "V"} and rolle & {"F", "M"}:
            print("  ! Mann und Frau in einer Person:", reihe[:4])
        eigene_t[pids[w]] = t["ID"] if t else ""
        zeilen_p.append([pids[w], *name, g if g in ("m", "w") else "", t["ID"] if t else "", t["Datum_ISO"] if t else "",
                         t["_geb"].isoformat() if t and t["_geb"] else "", ",".join(ehen), s["ID"] if s else "",
                         (s["Datum_Tod"] or s["Datum_Begraebnis"]) if s else "", eltern.get(pids[w], ""), " | ".join(weitere)])
    for z in zeilen_f:
        z[5:5] = [eigene_t[z[3]], eigene_t[z[4]]]
    selbst = lambda x: person.f(f"H:{x}" if x[-2] == ":" else f"T:{x}:K")   # noqa: E731
    auto, vorschlag = ([z for z in liste if z[1] != "Geschwister" or selbst(z[2]) != selbst(z[3])] for liste in (auto, vorschlag))
    schreib_csv(DATTELN / "ofb_personen.csv", ["PID", "Vorname", "Familienname", "Geschlecht", "Taufe_ID", "Taufe", "Geburt", "Heirat_IDs", "Tod_ID", "Tod",
                                              "Eltern_FID", "Weitere_Namen"], zeilen_p)
    schreib_csv(DATTELN / "ofb_familien.csv", ["FID", "Heirat_ID", "Heirat", "Mann_PID", "Frau_PID", "Mann_Taufe_ID", "Frau_Taufe_ID",
                                              "Kinder_Anzahl", "Kinder_PIDs", "Kinder_Taufe_IDs"], zeilen_f)
    schreib_csv(DATTELN / "verknuepfungen_auto.csv", ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund"], sorted(auto, key=lambda z: z[1:4]))
    schreib_csv(DATTELN / "verknuepfung_vorschlaege.csv", ["Entscheidung", "Typ", "Quelle", "Ziel", "Punkte", "Grund"],
                sorted(vorschlag, key=lambda z: (z[1], z[2], -z[4], z[3])))
    print(f"Datteln: {len(heiraten)} Heiraten, {len(taufen)} Taufen -> {len(zeilen_p)} Personen, {len(zeilen_f)} Familien "
          f"({sum(1 for z in zeilen_f if not z[1])} ohne Heiratseintrag, {sum(1 for z in zeilen_f if z[7])} mit Kindern)")
    if sterbefaelle:
        print(f"  {sum(1 for s in sterbefaelle if s['ID'] in tod_von)} von {len(sterbefaelle)} Sterbefällen bei Personen im Netz")
    for name, liste in (("automatisch", auto), ("Vorschläge", vorschlag)):
        print(f"  {name}:", ", ".join(f"{t} {n}" for t, n in sorted(Counter(z[1] for z in liste).items())))


if __name__ == "__main__":
    main()
