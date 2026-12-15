#!/usr/bin/env python3
"""Berufe aus den Horneburger Kirchenbüchern und dem Standesamt.

  python3 berufe.py      -> berufe_nennungen.csv (eine Zeile je Berufsnennung, zum Prüfen)
                            und Liste der Wörter an Berufsstellen, die noch keiner Gruppe zugeordnet sind

Berufe stehen nur im Freitext. Gezählt wird ein Wort nur an einer Berufsstelle:
  Taufe       Bemerkung „Vater <Beruf>“                         -> Vater
  Heirat      Stand von Bräutigam/Braut, Elterntext             -> Bräutigam, Braut, deren Väter
  Sterbefall  eigener Stand, Elterntext, Ehepartnertext         -> Verstorbene(r), Vater, Ehepartner
An einer Berufsstelle heißt: in einem Standfeld (nicht nach „geb.“), am Anfang des Elterntexts,
nach „des“/„der“/„Eheleute“ oder nach einem Komma. So zählen Nachnamen wie Bergmann oder
Schneider nicht als Beruf, wenn sie als Geburtsname dastehen.
Die Zuordnung der Schreibweisen zu Beruf und Berufsfeld steht in website/berufe_gruppen.csv.

Jede Nennung wird über das OFB einer Person zugeordnet (ofb_personen.csv, ofb_familien.csv),
damit eine Person je Jahrzehnt nur einmal zählt. Ohne OFB-Person dient der Name im Text als Schlüssel.
Berufe verstorbener Eltern oder des verstorbenen Ehemanns zählen nur, wenn das Jahr ihres Todes
bekannt ist (dann in dessen Jahrzehnt), sonst nicht, weil sie sich auf eine frühere Zeit beziehen.
KB014 (Aldekerk) ist ausgeschlossen.
"""
import csv, os, re
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__))
GRUPPEN = os.path.join(D, "..", "website", "berufe_gruppen.csv")
AUSGABE = os.path.join(D, "berufe_nennungen.csv")


def L(name):
    with open(os.path.join(D, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def gruppen():
    g = {}
    with open(GRUPPEN, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            g[r["Schreibweise"].lower()] = (r["Beruf"], r["Berufsfeld"])
    return g


G = None


def beruf(wort):
    """Schreibweise -> (Schreibweise, Beruf, Berufsfeld) oder None; Genitiv- und lateinische Endungen."""
    w = wort.strip("?.").lower()
    if len(w) < 3:
        return None
    kand = [w]
    for end, ers in (("s", ""), ("es", ""), ("n", ""), ("en", ""), ("ns", ""), ("ii", "ius"), ("i", "us"),
                     ("is", ""), ("ae", "a"), ("oris", "or"), ("odis", "os"), ("ri", "er"),
                     ("geselle", ""), ("gesellen", ""), ("lehrling", ""), ("sgeselle", ""), ("sgesellen", "")):
        if w.endswith(end) and len(w) - len(end) >= 3:
            kand.append(w[: len(w) - len(end)] + ers)
    for k in kand:
        if k in G:
            return (wort.strip("?."),) + G[k]
    return None


WORT = r"[A-Za-zÄÖÜäöüß][\wÄÖÜäöüß\.\-]*\??"
TOT = re.compile(r"†|verstorb|verst\.|gestorben|todt|tot\b|sel\.|p\.\s?m\.|defunct|olim|weiland", re.I)


def fuehrende_berufe(txt):
    """Wörter am Anfang von txt, solange sie Berufe sind (z. B. 'Ackerer Heinrich' -> Ackerer)."""
    treffer = []
    for w in re.findall(WORT, txt):
        b = beruf(w)
        if not b:
            break
        treffer.append(b)
    return treffer


def name_danach(txt, schreibweise):
    """Name, der im Text direkt auf den Beruf folgt (Ersatzschlüssel ohne OFB-Person)."""
    i = txt.find(schreibweise)
    if i < 0:
        return ""
    rest = re.split(r"\s(?:&|und|u\.)\s|,|;|\(|†", txt[i + len(schreibweise):])[0]
    teile = [t for t in re.findall(r"[A-ZÄÖÜ][\wäöüß\.\-]*", rest) if not beruf(t)][:3]
    return " ".join(teile)


def berufsstellen(txt):
    """Berufe in Eltern-/Ehepartnertext: Anfang, nach des/der/Eheleute, nach Komma. -> [(b, ausschnitt)]"""
    if not txt:
        return []
    out = []
    starts = [0]
    starts += [m.end() for m in re.finditer(r"\b(?:des|der|Eheleute|Ehel\.)\s+(?:†\s*|verstorbenen\s+|verst\.\s+)?", txt)]
    starts += [m.end() for m in re.finditer(r",\s*", txt)]
    for s in sorted(set(starts)):
        teil = txt[s:]
        teil = re.sub(r"^\s*(?:†\s*|Vater\s+|die\s+|der\s+)", "", teil)
        for b in fuehrende_berufe(teil)[:1]:
            out.append((b, txt[max(0, s - 25): s + 60]))
    return out


EHE = re.compile(r"\b(?:Ehefrau|Witwe|Wittwe|Witwer|uxor|vidua|viduus|relicta|Gattin|Ehemann)\b.*\b(?:des|der)\b", re.I)
KIND = re.compile(r"\b(?:Sohn|Tochter|Kind|filius|filia)\b.*\b(?:des|der|Eheleute)\b|\bVater\b", re.I)
ANDERE = re.compile(r"\b(?:des|der|dem|Eheleute|Mutter|Sohn|Tochter|bei|beim)\b", re.I)


def standfeld(txt):
    """Beruf in einem Standfeld. Eigener Beruf, außer vor dem Beruf steht ein Bezug:
    „Ehefrau/Witwe des …“ -> Ehepartner, „Sohn/Tochter/Kind des …“ oder „Vater …“ -> Vater,
    sonst „des/der/bei …“ (z. B. „wohnhaft bei ihrem Sohn Pfarrer …“) -> nicht gezählt.
    -> eigen [(b, teil)], fremd [(b, teil, 'Vater'|'Ehepartner')]"""
    eigen, fremd = [], []
    if not txt:
        return eigen, fremd
    txt = re.sub(r"geb\.\s*[^;,]*", "", txt)
    for teil in re.split(r"[;,/]|\su\.\s|\sund\s|\s&\s", txt):
        for mt in re.finditer(WORT, teil):
            b = beruf(mt.group(0))
            if not b:
                continue
            vor, nach = teil[: mt.start()], teil[mt.end():]
            if re.match(r"\s*(?:der Braut|des Bräutigams|der Brautleute)", nach):
                break  # „Pfarrer der Braut“
            if "Stand des Vaters" in nach or KIND.search(vor):
                fremd.append((b, teil.strip(), "Vater"))
            elif EHE.search(vor):
                fremd.append((b, teil.strip(), "Ehepartner"))
            elif not ANDERE.search(vor):
                eigen.append((b, teil.strip()))
            break
    return eigen, fremd


def koeln(s):
    s = s.lower().replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "s").replace("ph", "f").replace("th", "t")
    s = re.sub(r"[^a-z ]", "", s)
    return re.sub(r"(.)\1+", r"\1", s)


def namensschluessel(name):
    t = name.split()
    if len(t) < 2:
        return ""
    return "N:" + koeln(t[0])[:4] + ":" + koeln(t[-1])


def jahr(d):
    m = re.search(r"(1[5-9]\d\d|20\d\d)", d or "")
    return int(m.group(1)) if m else None


def nennungen():
    global G
    G = gruppen()
    # auswärtige Personen/Familien (Auswaertig = J) verbinden nur Teilbäume und zählen nicht (Jörg 12/2026)
    P = {p["PID"]: p for p in L("ofb_personen.csv") if p.get("Auswaertig") != "J"}
    F = {f["FID"]: f for f in L("ofb_familien.csv") if f.get("Auswaertig") != "J"}
    von_taufe, von_tod, fam_von_heirat = {}, {}, {}
    for p in P.values():
        if p["Taufe_ID"]:
            von_taufe[p["Taufe_ID"]] = p["PID"]
        for t in re.split(r",\s*", p["Tod_ID"]):
            if t:
                von_tod[t] = p["PID"]
    for f in F.values():
        for h in re.findall(r"\(([^)]+)\)", f["Heirat"]):
            fam_von_heirat[h] = f["FID"]
    todesjahr = {pid: jahr(p["Tod"]) for pid, p in P.items()}

    def vater(pid):
        f = F.get(P[pid]["Eltern_Familie"]) if pid in P else None
        return f["Mann"] if f and f["Mann"] else None

    def partner(pid):
        if pid not in P:
            return None
        for fid in reversed([x for x in re.split(r",\s*", P[pid]["Ehe_Familien"]) if x]):
            f = F.get(fid)
            if f:
                o = f["Frau"] if f["Mann"] == pid else f["Mann"]
                if o:
                    return o
        return None

    out = []

    def add(pid, ersatz, geschl, j, b, rolle, qid, text, tot=False):
        if j is None:
            return
        if tot:  # Beruf eines Verstorbenen: nur mit bekanntem Todesjahr, dann dort zählen
            tj = todesjahr.get(pid) if pid else None
            if not tj or tj > j:
                return
            j = tj
        if b[1] == "Kellner" and j < 1800:  # vor 1800 ist der Kellner der Verwalter der kurfürstlichen Kellnerei
            b = (b[0], "Kellner (Amt), Rentmeister", "Verwaltung, Recht, Heilberufe")
        key = pid or ersatz or ("M:" + qid + ":" + rolle)
        out.append({"Person": key, "Geschlecht": geschl, "Jahr": j, "Jahrzehnt": j // 10 * 10,
                    "Schreibweise": b[0], "Beruf": b[1], "Berufsfeld": b[2], "Rolle": rolle,
                    "Quelle": qid, "Text": text[:90].replace(";", ",")})

    # Taufen: „Vater <Beruf>“
    for t in L("taufen.csv"):
        if t["Signatur"].startswith("KB014"):
            continue
        for m in re.finditer(r"\bVater\s+„?([^;]+)", t["Bemerkung"]):
            bs = fuehrende_berufe(m.group(1).replace("„", "").replace("“", ""))
            if bs:
                pid = vater(von_taufe.get(t["ID"], ""))
                add(pid, namensschluessel(t["Vater_Vorname"] + " " + t["Vater_Nachname"]), "m",
                    jahr(t["Datum_ISO"]), bs[0], "Vater (Taufe)", t["ID"], m.group(0))
                break

    def heirat(h, felder, qid):
        fid = fam_von_heirat.get(qid)
        f = F.get(fid) if fid else None
        j = jahr(h["Datum_ISO"])
        for seite, stand, eltern, vn, nn, g in felder:
            pid = (f["Mann"] if g == "m" else f["Frau"]) if f else None
            eigen, fremd = standfeld(h[stand])
            for b, txt in eigen[:1]:
                add(pid, namensschluessel(h[vn] + " " + h[nn]), g, j, b, seite, qid, txt)
            for b, txt in (berufsstellen(h[eltern]) + [(b, t) for b, t, art in fremd if art == "Vater"])[:1]:
                vp = vater(pid) if pid else None
                tot = bool(TOT.search(txt.split(b[0])[0][-12:] + b[0])) or bool(re.match(r"\s*†", h[eltern]))
                add(vp, namensschluessel(name_danach(h[eltern], b[0])), "m", j, b, "Vater (" + seite + ")", qid, txt, tot)

    for h in L("heiraten.csv"):
        if h["Signatur"].startswith("KB014"):
            continue
        heirat(h, [("Bräutigam", "Br_Herkunft_Stand", "Br_Eltern", "Br_VN", "Br_NN", "m"),
                   ("Braut", "Braut_Herkunft_Stand", "Braut_Eltern", "Braut_VN", "Braut_NN", "w")], h["ID"])
    for h in L("standesamt_heiraten.csv"):
        heirat(h, [("Bräutigam", "Br_Stand", "Br_Eltern", "Br_VN", "Br_NN", "m"),
                   ("Braut", "Braut_Stand", "Braut_Eltern", "Braut_VN", "Braut_NN", "w")], h["ID"])

    def tod(s, qid, stand, datum):
        pid = von_tod.get(qid)
        j = jahr(datum)
        g = {"m": "m", "w": "w"}.get(s["Geschl"], "")
        eigen, fremd = standfeld(s[stand])
        for b, txt in eigen[:1]:
            if g:
                add(pid, namensschluessel(s["VN"] + " " + s["NN"]), g, j, b, "Verstorbene(r)", qid, txt)
        fv = [(b, t) for b, t, a in fremd if a == "Vater"]
        fe = [(b, t) for b, t, a in fremd if a == "Ehepartner"]
        for b, txt in (berufsstellen(s["Eltern"]) + fv)[:1]:
            quelle = s["Eltern"] if b[0] in s["Eltern"] else s[stand]
            tot = bool(TOT.search(quelle[: quelle.find(b[0]) + 1]))
            add(vater(pid) if pid else None, namensschluessel(name_danach(quelle, b[0])), "m", j, b,
                "Vater (Sterbefall)", qid, txt, tot)
        for b, txt in (berufsstellen(s["Ehepartner"]) + fe)[:1]:
            if not g:
                continue
            tot = bool(re.search(r"Witwe|Wittwe|Witwer|vidua|viduus|†|verstorb|sel\.", s["Ehepartner"] + " " + s[stand]))
            add(partner(pid), namensschluessel(name_danach(s["Ehepartner"] or s[stand], b[0])),
                "m" if g == "w" else "w", j, b, "Ehepartner (Sterbefall)", qid, txt, tot)

    for s in L("sterbefaelle.csv"):
        if s["Signatur"].startswith("KB014"):
            continue
        tod(s, s["ID"], "Stand_Beruf_Ort", s["Datum_Tod"] or s["Datum_Begraebnis"])
    for s in L("standesamt_sterbefaelle.csv"):
        tod(s, s["ID"], "Stand_Beruf", s["Datum_Tod_ISO"])
    return out


def personen_je_jahrzehnt(rows):
    """Je Person und Jahrzehnt ein Beruf: der dort am häufigsten genannte (bei Gleichstand der früheste)."""
    je = defaultdict(list)
    for r in rows:
        je[(r["Person"], r["Jahrzehnt"])].append(r)
    out = []
    for (person, jz), rs in je.items():
        rs.sort(key=lambda r: r["Jahr"])
        c = Counter(r["Beruf"] for r in rs)
        best = max(c, key=lambda b: (c[b], -next(i for i, r in enumerate(rs) if r["Beruf"] == b)))
        r = next(r for r in rs if r["Beruf"] == best)
        g = Counter(x["Geschlecht"] for x in rs).most_common(1)[0][0]
        out.append({"Person": person, "Jahrzehnt": jz, "Geschlecht": g, "Beruf": best, "Berufsfeld": r["Berufsfeld"]})
    return out


def unbekannte_woerter():
    """Wörter an Berufsstellen ohne Gruppe (zur Pflege von berufe_gruppen.csv)."""
    c = Counter()
    for t in L("taufen.csv"):
        for m in re.finditer(r"\bVater\s+„?([^;]+)", t["Bemerkung"]):
            w = re.findall(WORT, m.group(1))
            if w and not beruf(w[0]):
                c[w[0].strip("?.„“")] += 1
    return c


if __name__ == "__main__":
    rows = nennungen()
    with open(AUSGABE, "w", encoding="utf-8-sig", newline="") as f:
        felder = ["Quelle", "Rolle", "Person", "Geschlecht", "Jahr", "Schreibweise", "Beruf", "Berufsfeld", "Text"]
        w = csv.DictWriter(f, felder, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["Jahr"], r["Quelle"], r["Rolle"])))
    pj = personen_je_jahrzehnt(rows)
    print(len(rows), "Berufsnennungen,", len({r["Person"] for r in rows}), "Personen,", len(pj), "Person-Jahrzehnte ->", AUSGABE)
    print("ohne OFB-Person:", sum(1 for r in rows if not r["Person"].startswith("I")))
    print("Geschlecht:", Counter(r["Geschlecht"] for r in pj))
    u = unbekannte_woerter()
    if u:
        print("Taufen: Wort nach „Vater“ ohne Berufsgruppe:", ", ".join(f"{w} ({n})" for w, n in u.most_common(40)))
