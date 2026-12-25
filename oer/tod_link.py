#!/usr/bin/env python3
"""OFB Oer – ordnet Sterbefälle den Personen aus Taufen und Heiraten zu. Wird von oer/ofb_link.py aufgerufen.

Verknüpfungstyp Tod->Person: <Sterbefall> -> Nennung der Person, bevorzugt die eigene Heirat (<Heirat>:B/F), sonst die
Taufe (<Taufe>), sonst die Nennung als Vater oder Mutter (<Taufe>:V/M, <Heirat>:B:V).

Automatisch nur, wenn Vorname und Familienname passen, nichts widerspricht, kein anderer ähnlich gut passt und
  * am Taufeintrag derselbe Todestag vermerkt ist, oder
  * der aus dem Alter errechnete Geburtstag auf wenige Tage stimmt, oder
  * das Alter ungefähr passt und dazu die Eltern stimmen, oder
  * Vor- und Familienname des Ehepartners stimmen, oder
  * der Geburtstag auf den Tag und der Vorname stimmen und der Familienname nur anders geschrieben ist, oder
  * bei Witwen Familienname des Mannes und Geburtsname stimmen und das Alter passt.
Wer nach dem Todestag noch heiratet oder Kinder bekommt, scheidet aus.
"""
import re
from collections import defaultdict
from datetime import date, timedelta
from difflib import SequenceMatcher

JAHR = 365.25
MONATE = {m: i for i, ms in enumerate(("jan", "feb", "mar mär mer", "apr", "mai maj may", "jun", "jul", "aug", "sep 7br",
                                       "oct okt 8br", "nov 9br", "dec dez xbr 10br"), 1) for m in ms.split()}
OHNE_NAMEN = re.compile(r"\b(?:kind|proles|infans|filius|filia|kindt)\b", re.I)
GEB = re.compile(r"\s+(?:geb\.?|geborne|geborene|gebohrne|nata)\s+", re.I)
BERUF = r"(?:Taglöhner|Leinen?weber|Leinweber|Höfner|Köt?ter|Schneider|Schuster|Schreiner|Tischler|Zimmermann|Maurer|Schmidt|Ackerer|Ackersmann|Schäfer|Wirth|Handelsmann|Colon)\b"
BEINAME = r"(?:gnt|gt\.?|genannt|sive|alias|cond:|condict:?|modo|gen:)"


def alter_lesen(text):
    """(Jahre, Monate, Tage, Genauigkeit in Tagen) oder None."""
    t = (text or "").replace("½", ".5").replace("¼", ".25")
    if re.search(r"gleich nach der Geburt|todt?geb|todtgeb|\d+ Stunde|kaum geb|vix lucem|vix natus|in nativitate|unius diei", t, re.I):
        return 0, 0, 0, 0
    zahl = lambda m: float(m[1]) if m else None   # noqa: E731
    j = zahl(re.search(r"(\d+(?:\.\d+)?)[.?]?\s*(?:circiter\s+|brevi\s+|ferme\s+)?(?:J\b|Jahr|ann)", t, re.I) or re.search(r"\bAnni\s+(\d+)", t))
    j = j if j is not None else zahl(re.search(r"\bannos?\s+(\d+)", t))
    mo = zahl(re.search(r"(\d+)[.?]?\s*(?:M\b|Mon|mens)", t, re.I) or re.search(r"\bMenses\s+(\d+)", t))
    ta = zahl(re.search(r"(\d+)[.?]?\s*(?:T\b|Tag|dier)", t, re.I) or re.search(r"\bDies\s+(\d+)", t))
    if j is None and mo is None and ta is None:
        return None
    genau = 0 if ta is not None else 35 if mo is not None else 400
    if "?" in t or re.search(r"circ|ferme|brevi|fere", t) or (j and j % 1):
        genau = 400
    j, mo, ta = j or 0, mo or 0, ta or 0
    return int(j), int(mo + (j % 1) * 12), int(ta), genau


def geburt_errechnet(tod, alter):
    j, mo, ta, genau = alter
    monat = tod.year * 12 + tod.month - 1 - j * 12 - mo
    return date(monat // 12, monat % 12 + 1, 1) + timedelta(days=tod.day - 1 - ta), genau


def todestag_am_rand(bemerkung, taufjahr):
    """Todestag aus dem Vermerk am Taufeintrag ('gestorben d. 30t October 1851.', 'obiit 14ta Martii 1839')."""
    m = re.search(r"(?:obiit|obyt|gestorben|†)\s*(?:d\.|den|am)?\s*(\d{1,2})\S*\s+([^\W\d]+|\d{1,2}br\w*)[.:]?\s*(\d{4})", bemerkung or "", re.I)
    if not m or not (monat := next((n for k, n in MONATE.items() if m[2].lower().startswith(k)), None)):
        return None
    try:
        return date(int(m[3]), monat, int(m[1])) if int(m[3]) >= taufjahr else None
    except ValueError:
        return None


def name_lesen(text, ist_vorname):
    """('Henrich', 'Ridder gnt Koop') aus 'Eheleute Höfner Henrich Ridder gnt Koop Taglöhner in Oer'."""
    t = " ".join(re.sub(r"\(.*?\)", " ", text or "").replace("?", "").split())
    t = re.split(r",|\s(?:in|im|aus|bei|beÿ|auf|von|zu|zum|ex)\s", t + " ")[0]
    w = t.split()
    ist = lambda x: ist_vorname(x) or bool(re.search(r"[.:]$", x) and not re.match(r"geb|gnt|gen|cond|gt", x, re.I))   # noqa: E731
    while w and not ist(w[0]):
        w.pop(0)
    i = 0
    while i < len(w) and ist(w[i]) and i < 5:
        i += 1
    if 1 < i < len(w) and re.match(BERUF, w[i]) or i and i == len(w) and i > 1 and not re.search(r"[.:]$", w[-1]):   # Vorname als Familienname, 'Johann Otto'
        i -= 1
    nn = re.match(rf"\S+(?:\s+(?:{BEINAME}|geb\.)\s+\S+)*", " ".join(w[i:]), re.I)
    return " ".join(w[:i]), nn[0] if nn and nn[0][:1].isupper() else ""


def eltern_lesen(text, ist_vorname):
    """(Vater, Mutter), je (VN, NN) oder None. 'Henricus und Gertrud Fleutman': der Vater heißt wie die Mutter."""
    t = (text or "").strip()
    if not t:
        return None, None
    nur_mutter = re.search(r"^(?:die\s+)?(?:\S+\s+)?(?:Mutter|Wittwe)\b", t, re.I)
    teile = re.split(r"\s+(?:und|et|&)\s+(?:der\s+)?", re.sub(r"\(.*?\)", " ", t), maxsplit=1)
    personen = [name_lesen(x, ist_vorname) for x in teile]
    personen = [p if p[0] else None for p in personen]
    if len(personen) == 1:
        p = personen[0]
        if p and p[1] and not nur_mutter:
            return p, None
        return (None, p) if p and p[1] else (None, None)
    v, m = personen
    if v and m and not v[1]:
        v = (v[0], m[1])
    return v, m


def wort_aehnlich(a, namen):
    """Höchste Ähnlichkeit zweier Familiennamen als Zeichenfolge (0 bis 1)."""
    woerter = lambda n: [w.lower() for w in re.findall(r"[^\W\d_]{3,}", n or "") if not re.match(rf"{BEINAME}$|gen$|cond", w, re.I)]   # noqa: E731
    return max((SequenceMatcher(None, x, y).ratio() for x in woerter(a) for n in namen for y in woerter(n)), default=0)


def zuordnen(sterbefaelle, personen, w, ja, verboten):
    """personen: Wurzel -> dict(g, vn=[…], k=Schlüssel eigener Name, geb=(Tag, Genauigkeit, aus Taufe ohne Geburtstag?),
    eltern=(vvn, vk, mvn, mk), ehen=[(Partner-VN, Partner-Schlüssel, Heiratstag)], kinder=[Tage], ziel, rand).
    w: Werkzeuge aus oer/ofb_link.py. Gibt (auto, vorschläge, {Sterbefall: Wurzel}, Taufhinweise) zurück."""
    schluessel, vn_v, aehnlich, ist_vorname = w["schluessel"], w["vn_v"], w["aehnlich"], w["ist_vorname"]
    index = defaultdict(set)
    for x, p in personen.items():
        p["ek"] = set().union(*(e[1] for e in p["ehen"])) if p["g"] == "w" and p["ehen"] else set()
        for k in p["k"] | p["ek"]:
            index[k].add(x)
    vn_best = lambda a, liste: min((vn_v(a, b) for b in liste), key="gleich teil zusatz anders".split().index, default="anders")   # noqa: E731
    name_ok = lambda a, b: bool(a & b) or aehnlich(a, b)   # noqa: E731
    ergebnis = {}
    am_tag = defaultdict(set)
    for x, p in personen.items():
        if p["taufe"] and p["geb"]:
            am_tag[p["geb"][0]].add(x)
    for s in sterbefaelle:
        tod = s["_d"]
        if not tod or ("Tod->Person", s["ID"]) in ja:
            continue
        ohne = bool(OHNE_NAMEN.search(s["VN"])) or not s["VN"].strip()
        teile = GEB.split(s["NN"], maxsplit=1)
        links, geborene = schluessel(teile[0]), schluessel(teile[1]) if len(teile) > 1 else set()
        alter = alter_lesen(s["Alter"])
        geb, genau = geburt_errechnet(tod, alter) if alter else (None, None)
        v, m = eltern_lesen(s["Eltern"], ist_vorname)
        pn = name_lesen(s["Ehepartner"], ist_vorname) if s["Ehepartner"] else ("", "")
        pt = GEB.split(pn[1], maxsplit=1)
        pk = set().union(*(schluessel(x) for x in pt)) if pn[1] else set()
        stand = s["Stand_Beruf_Ort"] + " " + s["Alter"]
        ledig = bool(re.search(r"unverehel|\bledig|caelib|coelib|\bKind\b|\binfans|virgo|juvenis", stand, re.I))
        verh = bool(re.search(r"Ehefrau|Ehemann|Witt?w|conjugat|viduor|vidua|uxor", stand + s["NN"], re.I)) or bool(pn[1])
        kand = []
        for x in set().union(*(index[k] for k in links | geborene)) if links | geborene else ():
            p = personen[x]
            if p["g"] and s["Geschl"] in ("m", "w") and p["g"] != s["Geschl"] or verboten("Tod->Person", s["ID"], p["ziel"]):
                continue
            pg = p["geb"]
            if pg and (tod < pg[0] - timedelta(days=0 if pg[1] == 0 else 400) or (tod - pg[0]).days > 105 * JAHR):
                continue
            if any(e[2] and e[2] > tod for e in p["ehen"]):
                continue
            if any(k > tod + timedelta(days=1 if p["g"] == "w" else 300) for k in p["kinder"]):
                continue
            if ledig and p["ehen"]:
                continue
            vn = "ohne" if ohne else vn_best(s["VN"], p["vn"])
            if vn == "anders":
                continue
            # Familienname: bei Frauen auch der Name des Mannes
            if geborene:
                nn_e, nn_m = name_ok(geborene, p["k"]), bool(links & p["ek"])
                if not nn_e:
                    continue
                if p["ehen"] and not nn_m:
                    continue
            else:
                nn_e, nn_m = bool(links & p["k"]), bool(links & p["ek"])
                mann = pk | (schluessel(m2[1]) if (m2 := re.search(r"Ehefrau\s+([A-ZÄÖÜ]\S+(?:\s+gnt\s+\S+)?)", s["Stand_Beruf_Ort"])) else set())
                if nn_e and not nn_m and p["g"] == "w" and p["ehen"] and verh and not mann & p["ek"]:
                    continue   # Ehefrau heißt im Sterbebuch nach dem Mann, ab etwa 1866 steht der Geburtsname mit dem Mann daneben
            hinweis, streit = [], False
            zeit = 0
            if geb and pg:
                ab = abs((pg[0] - geb).days)
                tagegenau = genau == 0 and pg[1] == 0
                if tagegenau and ab <= (21 if pg[2] else 5):
                    zeit = 50
                    hinweis.append(f"errechneter Geburtstag {geb} passt ({ab} Tage Abstand)")
                elif max(genau, pg[1]) <= 35 and (ab <= 45 or 360 <= ab <= 371):
                    zeit = 35 if ab <= 45 else 25
                    hinweis.append(f"Alter passt auf {ab} Tage")
                elif max(genau, pg[1]) > 35 and ab <= 430:
                    zeit = 25
                    hinweis.append(f"Alter passt ungefähr, geboren {pg[0]}, genannt {s['Alter']}")
                elif ab <= (800 if alter[0] >= 20 else 150):
                    zeit = 15
                    hinweis.append(f"Alter weicht um {ab} Tage ab")
                elif ab <= 5 * JAHR and alter[0] >= 40:
                    zeit = 5
                    hinweis.append(f"Alter weicht um {ab / JAHR:.1f} Jahre ab")
                else:
                    if alter[0] < 20:
                        continue
                    streit = True
                    hinweis.append(f"Alter weicht um {ab / JAHR:.0f} Jahre ab")
            elif geb:
                jung = min([e[2] for e in p["ehen"] if e[2]] + p["kinder"], default=None)
                if jung and not 16 <= (jung - geb).days / JAHR <= 60:
                    if (jung - geb).days / JAHR < 13:
                        continue
                    streit = True
                    hinweis.append(f"wäre bei Heirat oder erstem Kind {(jung - geb).days / JAHR:.0f} Jahre alt")
                if p["g"] == "w" and p["kinder"] and (max(p["kinder"]) - geb).days / JAHR > 51:
                    streit = True
                    hinweis.append("wäre beim letzten Kind über 51 Jahre alt")
            v_ok = m_ok = False
            e = p["eltern"]
            if v and e and e[0]:
                v_ok = vn_v(v[0], e[0]) in ("gleich", "teil", "zusatz") and (not v[1] or name_ok(schluessel(v[1]), e[1] | e[3]))
                streit |= not v_ok
                hinweis.append("Vater passt" if v_ok else f"Vater hier {' '.join(v)}, dort {e[0]}")
            if m and e and e[2]:
                vm = vn_v(m[0], e[2])
                mk = schluessel(m[1])
                m_ok = vm in ("gleich", "teil", "zusatz") and (not mk or not e[3] or name_ok(mk, e[3] | e[1]))
                if not m_ok and vm == "anders":
                    streit = True
                hinweis.append("Mutter passt" if m_ok else f"Mutter hier {' '.join(m)}, dort {e[4]}")
            sp = 0
            if pn[0] and pn[1] and p["ehen"]:
                for pvn, pks, _ in p["ehen"]:
                    vo = vn_v(pn[0], pvn)
                    sp = max(sp, (40 if vo in ("gleich", "teil") and pk & pks else 25) if vo != "anders" and name_ok(pk, pks) else 0)
                if sp:
                    hinweis.append("Ehepartner passt" + ("" if sp == 40 else " (Name weicht ab)"))
                else:
                    streit = True
                    hinweis.append("anderer Ehepartner")
            zwei_namen = bool(nn_m if geborene else nn_e and p["ehen"] and p["g"] == "w" and mann & p["ek"])
            if zwei_namen:
                hinweis.append("Name des Mannes und Geburtsname passen")
            rand = p["rand"] and abs((p["rand"] - tod).days) <= 3
            if rand:
                hinweis.insert(0, f"am Taufeintrag ist der Todestag {p['rand']} vermerkt")
            elif p["rand"] and abs((p["rand"] - tod).days) > 3:
                streit = True
                hinweis.append(f"am Taufeintrag ist ein anderer Todestag vermerkt ({p['rand']})")
            vermerkt = any(i in s["Bemerkung"] for i in p["ids"])
            punkte = (zeit + {"gleich": 20, "teil": 12, "zusatz": 5, "ohne": 0}[vn] + 20 * v_ok + 20 * m_ok + sp + 20 * zwei_namen
                      + 60 * bool(rand) + 10 * vermerkt - 30 * streit)
            gut = vn in ("gleich", "teil")
            # Kind ohne Namen: Taufeintrag ebenfalls ohne Namen, gleicher Tag, gleicher Vater
            namenlos = ohne and zeit == 50 and v_ok and all(OHNE_NAMEN.search(n) for n in p["vn"])
            sicher = not streit and (vn != "ohne" or namenlos) and (
                bool(rand) or namenlos
                or zeit == 50 and (v_ok or m_ok or sp or zwei_namen or gut)
                or zeit >= 25 and (v_ok and (m_ok or gut) or m_ok and gut)
                or sp == 40 and gut and (nn_e or nn_m) and (not geborene or zwei_namen)
                or zwei_namen and gut and zeit >= 15)
            if sp == 25 and zeit < 50 and not rand and not (zeit >= 15 and gut and zwei_namen and pk & w["schluessel"](pn[1])
                                                          and not any(vn_v(pn[0], e[0]) == "zusatz" for e in p["ehen"])):
                sicher = False
            if verh and not p["ehen"] and not p["kinder"] and not rand and zeit < 50:
                sicher = False
            beleg = zeit >= 25 or sp or zwei_namen or v_ok and m_ok or rand
            kand.append(dict(x=x, punkte=punkte, sicher=sicher, beleg=bool(beleg), zeit=zeit, text="; ".join(hinweis), fam=bool(sp or zwei_namen)))
        if not kand and geb and genau == 0 and not ohne and not (pn[1] and s["Geschl"] == "w"):
            # Familienname anders geschrieben (Lautermann/Lantermann, Hilbrand/Hillebrand), aber auf den Tag geboren
            for x in {x for n in range(-4, 5) for x in am_tag[geb + timedelta(days=n)]}:
                p = personen[x]
                if (p["g"] and s["Geschl"] in ("m", "w") and p["g"] != s["Geschl"] or p["ehen"] or p["rand"] and abs((p["rand"] - tod).days) > 3
                        or vn_best(s["VN"], p["vn"]) not in ("gleich", "teil") or verboten("Tod->Person", s["ID"], p["ziel"])):
                    continue
                gleich = wort_aehnlich(teile[-1], p["nn"])
                v_ok = bool(v and p["eltern"] and p["eltern"][0] and vn_v(v[0], p["eltern"][0]) != "anders")
                v_streit = bool(v and p["eltern"] and p["eltern"][0] and not v_ok)
                if gleich < 0.55 or v_streit:
                    continue
                kand.append(dict(x=x, punkte=50 + 20 * v_ok + round(20 * gleich), sicher=gleich >= (0.72 if alter[0] < 15 else 0.85) or v_ok and gleich >= 0.6, beleg=True,
                                 zeit=50, fam=False, text=f"errechneter Geburtstag {geb} passt ({abs((p['geb'][0] - geb).days)} Tage Abstand); "
                                 + ("Vater passt; " if v_ok else "") + f"Familienname in der Taufe {' / '.join(dict.fromkeys(p['nn']))}"))
        kand.sort(key=lambda c: (-c["punkte"], personen[c["x"]]["ziel"]))
        ergebnis[s["ID"]] = kand
    # Heirat ohne gefundene Taufe und Taufe ohne Heirat können dieselbe Person sein und schließen sich nicht aus
    auto, vorschlag, tod_von, taufhinweis = [], [], {}, []
    texte = {s["ID"]: f"{s['VN']} {s['NN']}, gest. {s['Datum_Tod'] or s['Datum_Begraebnis']}" for s in sterbefaelle}
    wahl = {}
    for sid, kand in ergebnis.items():
        if not kand:
            continue
        ergaenzt = lambda a, b: bool(personen[a]["ehen"] or personen[a]["kinder"]) and not personen[a]["taufe"] and personen[b]["taufe"] \
            and not personen[b]["ehen"] and not personen[b]["kinder"]   # noqa: E731
        beste = max((c for c in kand[:4] if c["sicher"]), key=lambda c: (c["fam"], c["punkte"]), default=None)
        if beste:
            rest = [c for c in kand if c is not beste and c["punkte"] > beste["punkte"] - 15]
            partner = [c for c in rest if ergaenzt(beste["x"], c["x"])]
            if all(c in partner for c in rest):
                wahl[sid] = beste
                for c in partner:
                    if c["zeit"] == 50 and len(partner) == 1:
                        taufhinweis.append((beste["x"], c["x"], sid, c["text"]))
    je_person = defaultdict(list)
    for sid, c in wahl.items():
        je_person[c["x"]].append(sid)
    for x, sids in je_person.items():   # zwei Todesfälle für eine Person: nur der deutlich bessere bleibt
        sids.sort(key=lambda i: -wahl[i]["punkte"])
        if len(sids) > 1:
            for i in sids[0 if wahl[sids[0]]["punkte"] - wahl[sids[1]]["punkte"] < 25 else 1:]:
                c = wahl.pop(i)
                vorschlag.append(["", "Tod->Person", i, personen[x]["ziel"], c["punkte"], f"{texte[i]}; {c['text']}; mehrere Sterbefälle passen zu dieser Person"])
    for sid, c in wahl.items():
        tod_von[sid] = c["x"]
        auto.append(["", "Tod->Person", sid, personen[c["x"]]["ziel"], f"{texte[sid]}; {c['text'] or 'Name passt'}"])
    vergeben = set(tod_von.values())
    gemeldet = {z[2] for z in vorschlag}
    for sid, kand in ergebnis.items():
        if sid in tod_von or sid in gemeldet:
            continue
        kand = [c for c in kand if c["beleg"] and c["punkte"] >= 35 and c["x"] not in vergeben]
        for c in kand[:3]:
            vorschlag.append(["", "Tod->Person", sid, personen[c["x"]]["ziel"], c["punkte"],
                              f"{texte[sid]}; {c['text']}" + (f"; {len(kand)} mögliche Personen" if len(kand) > 1 else "")])
    return auto, vorschlag, tod_von, taufhinweis
