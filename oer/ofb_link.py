#!/usr/bin/env python3
"""OFB Oer – verknüpft Taufen und Heiraten zu Personen und Familien (Grundlage des Familiennetzes).

Namensvergleich wie in ahsen/ofb_link.py. Drei Dinge sind in Oer anders:
  * Für 1782–1808 und 1812–1814 fehlen Taufen und Heiraten. Kinder desselben Elternpaars bilden deshalb auch ohne
    Heirat eine Familie, und Brautleute ohne gefundene Taufe hängen an den Eltern, die der Heiratseintrag nennt.
  * Die Heiraten nennen das Alter meist mit Monaten und Tagen, daraus folgt der errechnete Geburtstag.
  * Bis etwa 1770 heißt die Mutter meist nur nach dem Mann. Solche Taufen werden nie automatisch zugeordnet.

Verknüpfungstypen (Quelle -> Ziel):
  Heirat->Taufe    <Heirat>:B/F -> eigene Taufe
  Taufe->Heirat    Taufe eines Kindes -> Heirat der Eltern
  Eltern->Heirat   <Heirat>:B/F -> Heirat der dort genannten Eltern
  Geschwister      <Taufe> oder <Heirat>:B/F -> Eintrag eines Geschwisters (gleiche Eltern, keine Heirat gefunden)
  Heirat->Heirat   <Heirat>:B/F -> frühere Ehe derselben Person (<Heirat>:B/F), am Eintrag vermerkt

Eindeutiges steht in verknuepfungen_auto.csv, der Rest in verknuepfung_vorschlaege.csv. Entscheidungen in
verknuepfungen_manuell.csv (J / N / VERBOTEN) gehen immer vor und bleiben erhalten.

Ausgaben in oer/: verknuepfungen_auto.csv, verknuepfung_vorschlaege.csv, ofb_personen.csv, ofb_familien.csv,
pid_register.csv, fid_register.csv (feste IDs OER00001 und OERF00001, siehe horneburg/feste_ids.py)
"""
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher
from pathlib import Path

OER = Path(__file__).resolve().parent
sys.path.insert(0, str(OER.parent / "ahsen"))
import ofb_link as basis  # noqa: E402  (ahsen/ofb_link.py)
from ofb_link import (feste_ids, geburt_aus_bemerkung, lies_csv, nn_aehnlich, nur_zusatz, ofb, parse_iso,  # noqa: E402
                      schreib_csv, vn_vergleich, Namen)

basis.ORT = "Oer"
JAHR = 365.25
NAMEN = Namen()
SICHER = 70   # beide Familiennamen und mindestens ein Rufname stimmen, der andere Vorname ist im längeren enthalten

KURZ = [(r"\bM\.", "Maria"), (r"\bA\.", "Anna"), (r"\bElis\.", "Elisabeth"), (r"\bBern\.", "Bernard")]
FUELLWORT = re.compile(r"^(?:dasige|hiesige|ehema?ls|ehmal|verlebte|noch|lebende|beide|die|der|den|des|verstorbene|"
                       r"Eheleuten?|und|unverehelichte|Kötter(?:in|n)?|Höfner(?:in|n)?|Wittib|Wittwe|Witwe|Vater|Mutter|Hürling)\s+", re.I)
SCHLUSS = re.compile(r",|\s(?:in|im|aus|bei|auf|von|vom|zu|zum|jetzt|war|wohnhaft|ex)\s.*$|\s(?:in|aus)$")


def vn_lang(vn):
    vn = re.sub(r"[?…]", "", vn or "")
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
    """Schlüssel des Geburtsnamens. Der eigene Name des Mannes zählt nicht (Frau nach dem Mann genannt), sein
    Beiname schon: Theodor Herenpoth gnt Ridbrock ⚭ Anna Maria Ridbrock."""
    eigen = schluessel(basis.GEN_SPLIT.split(nn_klar(vater))[0])
    mk = schluessel(mutter)
    if len(mk) > 1:
        return {k for k in mk if k not in eigen and " " not in k} or (mk - eigen)
    return mk - eigen


def nur_andere_schreibung(a, b):
    """Geismann/Geesmann, Höver/Höwer, Berens/Berns: gleicher Name in anderer Schreibung."""
    return any(SequenceMatcher(None, x.replace("w", "v"), y.replace("w", "v")).ratio() >= 0.8
               for x in a for y in b if min(len(x), len(y)) >= 4)


def bezugsperson(text):
    """('Theodor', 'Denninghaus') aus 'Theodor Denninghaus (Taglöhner) ...'. None, wenn nicht sicher zu trennen."""
    t = " ".join(re.sub(r"\(.*?\)", " ", text or "").split())
    while (n := FUELLWORT.sub("", t)) != t:
        t = n
    t = SCHLUSS.split(t)[0].strip()
    worte = t.split()
    i = 0
    while i < len(worte) - 1 and (ofb.ist_vorname(worte[i]) or re.search(r"[.:]$", worte[i])):
        i += 1
    if not i or not worte[i][:1].isupper():
        return None
    vn, nn = " ".join(worte[:i]), " ".join(worte[i:])
    return (vn, nn) if schluessel(nn) else None


def eltern_lesen(text):
    """(Vater, Mutter) aus Br_Eltern/Braut_Eltern, je (VN, NN) oder None."""
    t = re.sub(r"^((?:\S+\s+){0,3}Eheleute)\s+und\s", r"\1 ", (text or "").strip())
    if re.match(r"(?:die\s+)?(?:unverehelichte\s+)?Mutter\b", t, re.I):
        return None, bezugsperson(t)
    teile = re.split(r"\s+(?:und|et|&)\s+(?=[^a-zäöü]|anna\b|angela\b)", re.sub(r"\(.*?\)", " ", t), maxsplit=1)
    return bezugsperson(teile[0]), bezugsperson(teile[1]) if len(teile) > 1 else None


def geburt_errechnet(heirat, text):
    """(Geburtstag, Genauigkeit in Tagen) aus '24 Jahre 6 Monate 9 Tage alt'. Mit '?' im Alter nur auf ein Jahr."""
    m = re.search(r"(\d+)\s*(\?)?\s*Jahre?\s*(\?)?(?:\s*(\d+)\s*(\?)?\s*Monate?\s*(\?)?)?(?:\s*(\d+)\s*(\?)?\s*Tage?)?", text or "")
    if not m:
        return None, None
    j, mo, t = (int(m.group(i) or 0) for i in (1, 4, 7))
    monat = heirat.year * 12 + heirat.month - 1 - j * 12 - mo
    g = date(monat // 12, monat % 12 + 1, 1) + timedelta(days=heirat.day - 1 - t)
    if m.group(2) or m.group(3) or m.group(5) or m.group(6):
        return g, 400
    return g, 400 if not m.group(4) and not m.group(7) else 35 if not m.group(7) else 0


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
    """Punkte wie in ahsen/ofb_link.py: gleicher Name von Vater und Mutter (Geburtsname). 0 = passt nicht.
    Einer der beiden Familiennamen darf anders geschrieben sein, wenn die Rufnamen beider Eltern übereinstimmen."""
    v, m = vn_v(a["vvn"], b["vvn"]), vn_v(a["mvn"], b["mvn"])
    if not (a["vk"] & b["vk"] and a["mk"] & b["mk"]):
        if "zusatz" in (v, m) or not (a["vk"] & b["vk"] or a["mk"] & b["mk"]):
            return 0
        if not (nur_andere_schreibung(a["vk"], b["vk"]) and nur_andere_schreibung(a["mk"], b["mk"])):
            return 0
    if "anders" in (v, m):
        return 0
    return 60 + sum({"gleich": 15, "teil": 10, "zusatz": 0}[x] for x in (v, m))


def main():
    doppelt = {z["ID"]: z["Haupteintrag"] for n in ("taufen", "heiraten") for z in lies_csv(OER / f"{n}_oer_dubletten.csv")}
    taufen = [t for t in lies_csv(OER / "taufen_oer.csv") if t["ID"] not in doppelt]
    heiraten = [h for h in lies_csv(OER / "heiraten_oer.csv") if h["ID"] not in doppelt]
    tauf, heir = {t["ID"]: t for t in taufen}, {h["ID"]: h for h in heiraten}
    manuell = OER / "verknuepfungen_manuell.csv"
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
    partner = {}
    for h in heiraten:
        h["_d"] = parse_iso(h["Datum_ISO"])
        for r, f, g in (("B", "Br", "m"), ("F", "Braut", "w")):
            geb, genau = geburt_errechnet(h["_d"], h[f + "_Herkunft_Stand"]) if h["_d"] else (None, None)
            v, m = eltern_lesen(h[f + "_Eltern"])
            partner[f"{h['ID']}:{r}"] = dict(h=h, vn=h[f + "_VN"], nn=h[f + "_NN"], k=schluessel(h[f + "_NN"], r == "F"), g=g,
                                             geb=geb, genau=genau, v=v, m=m, witwe=("Br " if r == "B" else "Braut ") in h["Witwenstand"])

    # ------------------------------------------------------------ frühere Ehen, am Eintrag vermerkt
    fruehere = []
    for h in heiraten:
        for satz in h["Bemerkung"].split(";"):
            if "frühere Ehe" not in satz:
                continue
            for ziel in re.findall(r"OER_\w+-\d{3}-\d\d", satz):
                r = ("F" if "der Braut" in satz and "des Bräutigams" not in satz else
                     "B" if "des Bräutigams" in satz or "Br " in h["Witwenstand"] else "F")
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
    # Dieselbe Taufe bei zwei Heiraten nur, wenn es dieselbe Person sein kann (vermerkte frühere Ehe oder Witwenstand)
    je_taufe = defaultdict(list)
    for q in eigene:
        je_taufe[eigene[q]].append(q)
    for tid, qs in je_taufe.items():
        qs.sort(key=lambda q: partner[q]["h"]["Datum_ISO"])
        for a, b in zip(qs, qs[1:]):
            if person.f("H:" + a) != person.f("H:" + b) and not partner[b]["witwe"]:
                weg = min((a, b), key=lambda q: gewaehlt.get(q, (999,))[0])
                if weg in gewaehlt and weg in eigene:
                    k = gewaehlt[weg]
                    del eigene[weg]
                    vorschlag.append(["", "Heirat->Taufe", weg, tid, k[0], k[4] + "; Taufe passt auch zu einer anderen Heirat ohne Hinweis auf Witwenstand"])
    # Dieselbe Person mit zwei verschiedenen Taufen: keine der beiden ist sicher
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
    # Ein Satz je Kind: aus der Taufe und aus den Elternangaben der Heirat. Schlüssel T:<Taufe> bzw. E:<Heirat>:B/F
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
        # passt eine Heirat vielleicht, bleiben die Geschwister trotzdem unter sich verbunden
        if a["mk"]:
            offen.append(s)

    # Geschwister ohne gefundene Heirat der Eltern: nur wenn in der Gruppe alle paarweise zueinander passen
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
        # Einheitliche Teilgruppen: wer zu allen bisherigen Kindern passt, kommt dazu, sonst beginnt eine neue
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
    # Eltern aus der Taufe und aus dem Heiratseintrag derselben Person sind dasselbe Paar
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
        # Eine einzelne Taufe ohne weitere Verbindung ist keine Familie. Eltern aus dem Heiratseintrag allein auch nicht,
        # außer die beiden Kinder sind verschiedene Personen.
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

    fids = feste_ids([e + k for e, k in fam], ["OERF"] * len(fam), list(range(len(fam))), {"OERF": 5}, OER / "fid_register.csv",
                     OER / "fid_verlauf.csv", "Schluessel", "FID")
    gruppen = defaultdict(list)
    for x in person.p:
        gruppen[person.f(x)].append(x)
    wurzeln = sorted(gruppen)

    def tag(x):
        art, eid, rolle = re.match(r"([TH]):([^:]+):(.+)$", x).groups()
        d = tauf[eid]["Datum_ISO"] if art == "T" else heir[eid]["Datum_ISO"]
        return (d or "9999", "K B F V M".split().index(rolle[0]), x)
    pids = dict(zip(wurzeln, feste_ids([sorted(gruppen[w]) for w in wurzeln], ["OER"] * len(wurzeln),
                                       [min(map(tag, gruppen[w])) for w in wurzeln], {"OER": 5},
                                       OER / "pid_register.csv", OER / "pid_verlauf.csv", "Erwaehnung", "PID")))
    pid = lambda x: pids[person.f(x)]   # noqa: E731

    def nennung(x):
        """(Vorname, Familienname) einer Erwähnung."""
        art, eid, *rolle = x.split(":")
        if art == "T":
            t = tauf[eid]
            return {"K": (t["Kind_Vorname"], t["Vater_Nachname"] or t["Mutter_Nachname"]), "V": (t["Vater_Vorname"], t["Vater_Nachname"]),
                    "M": (t["Mutter_Vorname"], t["Mutter_Nachname"])}[rolle[0]]
        p = partner[f"{eid}:{rolle[0]}"]
        return (p["vn"], p["nn"]) if len(rolle) == 1 else p[{"V": "v", "M": "m"}[rolle[1]]]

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
        # Anzeigename: Taufe, sonst Heirat, sonst häufigste Nennung
        namen = [tuple(n) for x in (k or [x for x in reihe if re.fullmatch(r"H:[^:]+:[BF]", x)] or reihe) for n in [nennung(x)]]
        name = Counter(namen).most_common(1)[0][0]
        weitere = [n for n in dict.fromkeys(" ".join(nennung(x)).strip() for x in reihe) if n and n != " ".join(name).strip()]
        rolle = {x.rsplit(":", 1)[1] for x in reihe}
        t = tauf[k[0][2:-2]] if k else None
        g = "m" if rolle & {"B", "V"} else "w" if rolle & {"F", "M"} else t["Geschlecht"] if t else ""
        if rolle & {"B", "V"} and rolle & {"F", "M"}:
            print("  ! Mann und Frau in einer Person:", reihe[:4])
        eigene_t[pids[w]] = t["ID"] if t else ""
        zeilen_p.append([pids[w], *name, g if g in ("m", "w") else "", t["ID"] if t else "", t["Datum_ISO"] if t else "",
                         t["_geb"].isoformat() if t and t["_geb"] else "", ",".join(ehen), eltern.get(pids[w], ""), " | ".join(weitere)])
    for z in zeilen_f:
        z[5:5] = [eigene_t[z[3]], eigene_t[z[4]]]
    # Zwei Einträge derselben Person (zwei Ehen, Taufe und Heirat) sind keine Geschwister
    selbst = lambda x: person.f(f"H:{x}" if x[-2] == ":" else f"T:{x}:K")   # noqa: E731
    auto, vorschlag = ([z for z in liste if z[1] != "Geschwister" or selbst(z[2]) != selbst(z[3])] for liste in (auto, vorschlag))
    schreib_csv(OER / "ofb_personen.csv", ["PID", "Vorname", "Familienname", "Geschlecht", "Taufe_ID", "Taufe", "Geburt", "Heirat_IDs",
                                          "Eltern_FID", "Weitere_Namen"], zeilen_p)
    schreib_csv(OER / "ofb_familien.csv", ["FID", "Heirat_ID", "Heirat", "Mann_PID", "Frau_PID", "Mann_Taufe_ID", "Frau_Taufe_ID",
                                          "Kinder_Anzahl", "Kinder_PIDs", "Kinder_Taufe_IDs"], zeilen_f)
    schreib_csv(OER / "verknuepfungen_auto.csv", ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund"], sorted(auto, key=lambda z: z[1:4]))
    schreib_csv(OER / "verknuepfung_vorschlaege.csv", ["Entscheidung", "Typ", "Quelle", "Ziel", "Punkte", "Grund"],
                sorted(vorschlag, key=lambda z: (z[1], z[2], -z[4], z[3])))
    print(f"Oer: {len(heiraten)} Heiraten, {len(taufen)} Taufen -> {len(zeilen_p)} Personen, {len(zeilen_f)} Familien "
          f"({sum(1 for z in zeilen_f if not z[1])} ohne Heiratseintrag, {sum(1 for z in zeilen_f if z[7])} mit Kindern)")
    for name, liste in (("automatisch", auto), ("Vorschläge", vorschlag)):
        print(f"  {name}:", ", ".join(f"{t} {n}" for t, n in sorted(Counter(z[1] for z in liste).items())))


if __name__ == "__main__":
    main()
