#!/usr/bin/env python3
"""Getrennte Teilbäume mit gleichem Familiennamen zusammenführen (Vorschläge für Jörg, nichts wird automatisch verknüpft).

  python3 netz_luecken.py   -> netz_luecken_vorschlaege.csv (Spalte Entscheidung J/N bleibt bei jedem Lauf erhalten)
Läuft automatisch am Ende von ofb_link.py. Zu Beginn von ofb_link.py werden Zeilen mit J oder N mit Begründung
als Person=Person nach verknuepfungen_manuell.csv übernommen (uebernehmen()) und hier entfernt.

Ein Teilbaum ist eine zusammenhängende Gruppe des Familiennetzes (Personen über Eltern, Ehen und Kinder verbunden,
wie im Familiennetz der Website). Gesucht werden Wurzeln eines Teilbaums: Personen ohne Eltern im OFB, die als
Ehemann/Ehefrau oder Elternteil vorkommen (Heirat oder Taufen ihrer Kinder). Zu jeder Wurzel werden Taufen
in einem ANDEREN Teilbaum gesucht, die dieselbe Person sein könnten:
  - gleiches Geschlecht, Familienname gleich (Kölner Phonetik eines Namensteils, bei Frauen auch der Geburtsname),
  - Vornamen passen (gemeinsamer Rufname, Johann/Maria/Anna allein zählen nicht, Kurzformen erlaubt),
  - Taufjahr im Geburtsfenster der Wurzel: aus dem Alter bei Heirat oder Tod (± 2 Jahre), sonst aus Heirat bzw.
    erstem Kind (16 bis 50 Jahre vorher),
  - der Täufling hat keinen anderen Sterbeeintrag vor dem letzten Ereignis der Wurzel und keine Ehe, die zeitlich
    mit der Familie der Wurzel überlappt.
Familiennamen gelten als gleich, wenn Kölner Phonetik UND Schreibweise ähnlich sind (Bröß ≠ Berse).
Kategorien: A eindeutig (einziger Kandidat, Alter belegt, alle Rufnamen gleich), B einziger Kandidat,
C mehrere Kandidaten, D Taufe in Datteln (taufen_datteln.csv, erfasst sind bisher 1695–1704 und ab 1840):
viele Horneburger Familien stammen aus Meckinghoven, Rapen oder Datteln. Ein J bei D kommt als Querverweis
nach querverweise.csv (Horneburg und Datteln bleiben getrennte Bestände).
Hinweis „Kandidat auch bei anderer Wurzel“: derselbe Täufling passt zu mehreren Wurzeln, nur eine kann es sein.
Sortiert nach Familienname, Kategorie und Größe der beiden Teilbäume.
Teilbäume mit nur einer Person (einzelne Sterbefälle) sind nicht dabei, dafür gibt es die Tod->Person-Vorschläge
von ofb_link.py. Schon entschiedene Paare (verknuepfungen_manuell.csv, auch N) werden übersprungen.
"""
import csv, difflib, os, re, sys
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ofb

AUS = os.path.join(D, "netz_luecken_vorschlaege.csv")
QV = os.path.join(os.path.dirname(D), "querverweise.csv")
DAT = os.path.join(os.path.dirname(D), "datteln", "taufen_datteln.csv")
MAN = os.path.join(D, "verknuepfungen_manuell.csv")
VOR = os.path.join(D, "verknuepfung_vorschlaege.csv")
FELDER = ["Entscheidung", "Kategorie", "Familienname", "Wurzel", "Wurzel_Rolle", "Wurzel_Geburt", "Wurzel_Baum",
          "Kandidat", "Kandidat_Taufe", "Kandidat_Eltern", "Kandidat_Baum", "Weitere_Kandidaten", "Hinweis",
          "Quelle", "Ziel", "Link_Quelle", "Link_Ziel", "Vorschlag_ofb_link"]
TAUFNAMEN = {"Johann", "Johanna", "Maria", "Anna"}


def L(name):
    p = os.path.join(D, name)
    return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";")) if os.path.exists(p) else []


def jahr(s):
    m = re.search(r"\d{4}", s or "")
    return int(m.group()) if m else None


def alter(text):
    """Alter in Jahren aus '31 J.', '40 J. 8 M.', '42 Jahre', '63'; None ohne Jahresangabe"""
    t = (text or "").lower()
    m = re.search(r"(\d{1,3})\s*(?:j\b|j\.|jahr|ann)", t)
    if m:
        return int(m.group(1))
    m = re.fullmatch(r"\s*(\d{1,3})\s*", t)
    return int(m.group(1)) if m else None


def namensteile(nn):
    """Familiennamen-Teile (vor/nach 'gen.', bei Frauen auch Geburtsname), Stamm in Kleinschreibung"""
    t = re.sub(r"\(.*?\)", " ", ofb.sauber(nn or ""))
    teile = re.split(r"\s+(?:gen\.?|gt\.?|gnt\.?|genannt|geb\.?|geborene|geborne|verw\.?|alias|vulgo|sive|"
                     r"(?:con)?dict(?:a|ae|i|o|us|um)?|cond\.?)\s+", t, flags=re.I)
    return {ofb.stamm(x).lower() for x in teile if ofb.stamm(x)}


def namen(nn):
    """Lautcodes der Familiennamen-Teile"""
    return {ofb.koelner_phonetik(x) for x in namensteile(nn)} - {""}


def gleicher_name(a, b):
    """Familienname gleich: ein Teil mit gleichem Lautcode und ähnlicher Schreibweise (Halstrick/Halstrik, nicht Bröß/Berse)"""
    ein = lambda x: x.replace("ß", "ss").replace("ö", "o").replace("ü", "u").replace("ä", "a").replace("th", "t").replace("ck", "k")
    return any(ofb.koelner_phonetik(x) == ofb.koelner_phonetik(y) and
               difflib.SequenceMatcher(None, ein(x), ein(y)).ratio() >= 0.7
               for x in namensteile(a) for y in namensteile(b))


def rufnamen(vn):
    alle = ofb.vorname_norm(vn or "").split()
    return set([x for x in alle if x not in TAUFNAMEN] or alle)


def vornamen_passen(a, b):
    A, B = set(ofb.vorname_norm(a or "").split()), set(ofb.vorname_norm(b or "").split())
    if not (A and B):
        return False
    if (A & B) - {"Maria"}:
        return True
    if any(ofb.vornamen_vereinbar(x, y) for x in A - TAUFNAMEN for y in B - TAUFNAMEN):
        return True
    return "Maria" in A & B and (A == {"Maria"} or B == {"Maria"})


def uebernehmen():
    """Zeilen mit J/N als Person=Person mit Begründung nach verknuepfungen_manuell.csv übernehmen."""
    rows = L("netz_luecken_vorschlaege.csv")
    neu, rest, qv = [], [], []
    for r in rows:
        e = (r.get("Entscheidung") or "").strip().upper()
        if e not in ("J", "N"):
            rest.append(r)
            continue
        q_id, z_id = r["Quelle"].split(":")[1], r["Ziel"].split(":")[1] if ":" in r["Ziel"] else r["Ziel"]
        if z_id.startswith("DAT_"):
            qv.append(r | {"Entscheidung": e})
            continue
        text = (f"{r['Wurzel']} ({r['Wurzel_Rolle']}, geboren {r['Wurzel_Geburt']}) und der Täufling {r['Kandidat']} "
                f"({r['Kandidat_Taufe']}, Eltern {r['Kandidat_Eltern']}): " +
                ("dieselbe Person, von Jörg bestätigt" if e == "J" else "zwei verschiedene Personen, von Jörg abgelehnt") +
                f". [[{q_id}]] [[{z_id}]]" + (f" – {r['Hinweis']}" if r["Hinweis"] else ""))
        neu.append((e, "Person=Person", r["Quelle"], r["Ziel"], "getrennte Teilbäume (netz_luecken.py)",
                    f"{r['Wurzel']} {r['Wurzel_Geburt']}", text.replace(";", ",")))
    if qv:   # Taufe in Datteln: als Querverweis festhalten (10 Spalten, kein Semikolon im Text)
        with open(QV, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";")
            for r in qv:
                q_id, z_id = r["Quelle"].split(":")[1], r["Ziel"]
                txt = lambda x: x.replace(";", ",")
                w.writerow([z_id, txt(f"{r['Kandidat']} (Täufling, {r['Kandidat_Taufe']}, Eltern {r['Kandidat_Eltern']})"),
                            txt(f"= {r['Wurzel']} in Horneburg ({r['Wurzel_Rolle']})"), "Horneburg",
                            "Heirat" if r["Quelle"].startswith("H:") else "Familie", "", q_id,
                            "eindeutig" if r["Entscheidung"] == "J" else "offen",
                            txt(f"{r['Wurzel']}, geboren {r['Wurzel_Geburt']}, ohne Taufe in Horneburg [[{q_id}]]. Taufe in Datteln "
                                f"{r['Kandidat_Taufe']} [[{z_id}]], Eltern {r['Kandidat_Eltern']}. " +
                                ("Von Jörg bestätigt (netz_luecken.py)." if r["Entscheidung"] == "J" else "Von Jörg abgelehnt (netz_luecken.py).")),
                            r["Entscheidung"]])
    if neu or qv:
        if neu:
            import entscheidung_add
            entscheidung_add.add(neu)
        with open(AUS, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, FELDER, delimiter=";", extrasaction="ignore")
            w.writeheader()
            w.writerows(rest)
    return len(neu) + len(qv)


def main():
    P = {p["PID"]: p for p in L("ofb_personen.csv")}
    F = {f["FID"]: f for f in L("ofb_familien.csv")}
    taufen = {t["ID"]: t for t in L("taufen.csv")}
    heiraten = {h["ID"]: h for h in L("heiraten.csv")}
    sta_h = {h["ID"]: h for h in L("standesamt_heiraten.csv")}
    tode = {s["ID"]: s for s in L("sterbefaelle.csv")}
    sta_s = {s["ID"]: s for s in L("standesamt_sterbefaelle.csv")}

    # Teilbäume wie im Familiennetz: Personen über Familien verbunden
    eltern = {pid: pid for pid in P}
    def wurzel(x):
        while eltern[x] != x:
            eltern[x] = eltern[eltern[x]]
            x = eltern[x]
        return x
    kinder = {}
    for f in F.values():
        kinder[f["FID"]] = [k.strip() for k in f["Kinder"].split(",") if k.strip() in P]
        glieder = [x for x in (f["Mann"], f["Frau"], *kinder[f["FID"]]) if x in P]
        for x in glieder[1:]:
            eltern[wurzel(x)] = wurzel(glieder[0])
    baum = {pid: wurzel(pid) for pid in P}
    # auswärtige Personen (A…, auswaertige_eintraege.csv) verbinden nur Teilbäume, gezählt werden sie nicht
    groesse = Counter(b for pid, b in baum.items() if P[pid].get("Auswaertig") != "J")
    nn_baum = defaultdict(Counter)
    for pid, b in baum.items():
        if P[pid].get("Auswaertig") == "J":
            continue
        n = ofb.sauber(P[pid]["Familienname"])
        if n:
            nn_baum[b][re.split(r"\s+(?:gen\.?|gt\.?|geb\.?)\s+", n)[0]] += 1
    def baum_text(b):
        return f"{groesse[b]} Personen ({'/'.join(n for n, _ in nn_baum[b].most_common(2))})"

    ehen = defaultdict(list)
    for f in F.values():
        for rolle in ("Mann", "Frau"):
            if f[rolle] in P:
                ehen[f[rolle]].append(f)
    def heirat_ids(f):
        ids = re.findall(r"\(([^)]+)\)", f["Heirat"])
        return sorted(ids, key=lambda i: (i.startswith("STA"), i))
    def fam_jahre(f):
        js = [jahr(x) for x in re.findall(r"\d{4}-\d\d(?:-\d\d)?|\b\d{4}\b", f["Heirat"])]
        js += [jahr(P[k]["Taufe"]) for k in kinder[f["FID"]]]
        return [j for j in js if j]
    def heirat_alter(hid, mann):
        h = heiraten.get(hid)
        if h:
            return alter(h["Br_Herkunft_Stand" if mann else "Braut_Herkunft_Stand"]), jahr(h["Datum_ISO"])
        h = sta_h.get(hid)
        if h:
            t = h["Br_Alter_Geb" if mann else "Braut_Alter_Geb"]
            m = re.search(r"\b(1[6-9]\d\d)\b", t)
            if m:
                return jahr(h["Datum_ISO"]) - int(m.group(1)), jahr(h["Datum_ISO"])
            return alter(t), jahr(h["Datum_ISO"])
        return None, None
    def tod_alter(p):
        s = tode.get(p["Tod_ID"]) or sta_s.get(p["Tod_ID"])
        return alter(s["Alter"]) if s else None
    def link(i):
        for q in (taufen, heiraten, tode, sta_h, sta_s):
            if i in q:
                return q[i].get("Link", "")
        return ""

    # Entscheidungen: schon entschiedene Paare überspringen
    entschieden = set()
    for z in L("verknuepfungen_manuell.csv"):
        entschieden.add((z["Quelle"], z["Ziel"]))
        entschieden.add((z["Ziel"], z["Quelle"]))
    qv_taufe = defaultdict(list)   # Horneburger Eintrag -> Querverweise auf eine auswärtige Taufe
    if os.path.exists(QV):
        for z in csv.DictReader(open(QV, encoding="utf-8-sig"), delimiter=";"):
            if z["Quelle_ID"] and z["Ziel_ID"]:
                entschieden.add((z["Quelle_ID"], z["Ziel_ID"]))
                entschieden.add((z["Ziel_ID"], z["Quelle_ID"]))
            # nur Verweise über Braut/Bräutigam selbst (nicht Trauzeugen, Paten, Eltern)
            rolle = "m" if "(Bräutigam)" in z["Person"] else "w" if "(Braut)" in z["Person"] else ""
            if rolle and z["Ziel_Art"] == "Taufe" and z["Quelle_ID"].startswith(("HOR_", "STA_")):
                qv_taufe[z["Quelle_ID"]].append((rolle, z["Status"], z["Ziel_ID"] or z["Ziel_Ort"]))
    alt = {(r["Quelle"], r["Ziel"]): r["Entscheidung"] for r in L("netz_luecken_vorschlaege.csv")}
    vorschlag_ofb = {}
    for z in L("verknuepfung_vorschlaege.csv"):
        q, ziel = z["Quelle"], z["Ziel"]
        if z["Typ"] == "Heirat->Taufe":
            vorschlag_ofb[(f"H:{q}", f"T:{ziel}:K")] = z["Punkte"]
        elif z["Typ"] == "Tod->Person":
            vorschlag_ofb[(f"S:{q}:D", ziel)] = z["Punkte"]

    # Täuflinge je Familienname-Lautcode
    tauf_idx = defaultdict(list)
    for p in P.values():
        if p["Taufe_ID"] and jahr(p["Taufe"]):
            for c in namen(p["Familienname"]):
                tauf_idx[c].append(p)
    dat_idx = defaultdict(list)
    if os.path.exists(DAT):
        for t in csv.DictReader(open(DAT, encoding="utf-8-sig"), delimiter=";"):
            nn = t["Vater_Nachname"] or t["Mutter_Nachname"]
            if jahr(t["Datum_ISO"]) and nn and t["Kind_Vorname"]:
                for c in namen(nn):
                    dat_idx[c].append(t | {"_nn": nn})

    zeilen = []
    for p in P.values():
        if p["Eltern_Familie"] or groesse[baum[p["PID"]]] < 2 or not ehen[p["PID"]] or p.get("Auswaertig") == "J":
            continue
        mann = p["Geschlecht"] == "m"
        fams = sorted(ehen[p["PID"]], key=lambda f: min(fam_jahre(f) or [9999]))
        jahre = [j for f in fams for j in fam_jahre(f)]
        if not jahre:
            continue
        # Geburtsfenster
        fenster, beleg, quelle = None, "", None
        for f in fams:
            for hid in heirat_ids(f):
                a, hj = heirat_alter(hid, mann)
                if quelle is None:
                    quelle = (f"H:{hid}:{'B' if mann else 'F'}", hid, f"Heirat {hj}")
                if a and hj and not fenster:
                    fenster, beleg = (hj - a - 2, hj - a + 1), f"Alter {a} bei Heirat {hj}"
        ta = tod_alter(p)
        tj = jahr(p["Tod"])
        if ta and tj:
            f2 = (tj - ta - 2, tj - ta + 1)
            fenster = (max(fenster[0], f2[0]), min(fenster[1], f2[1])) if fenster else f2
            beleg = (beleg + ", " if beleg else "") + f"Alter {ta} bei Tod {tj}"
        if fenster and fenster[0] > fenster[1]:
            continue   # Altersangaben widersprechen sich
        if not fenster:
            fenster, beleg = (min(jahre) - 50, min(jahre) - 16), f"erstes Ereignis {min(jahre)}"
        if quelle is None:   # Familie nur aus Taufen der Kinder
            f0 = fams[0]
            k0 = min((P[k] for k in kinder[f0["FID"]] if P[k]["Taufe_ID"]), key=lambda k: k["Taufe"], default=None)
            if not k0:
                continue
            quelle = (f"T:{k0['Taufe_ID']}:{'V' if mann else 'M'}", k0["Taufe_ID"], f"Elternteil {jahr(k0['Taufe'])}")
        # Taufe auswärts schon als Querverweis bekannt?
        eigene_ids = {i for f in fams for i in heirat_ids(f)} | {quelle[1]}
        qv = [(st, z) for i in eigene_ids for r_, st, z in qv_taufe.get(i, []) if r_ == p["Geschlecht"]]
        if any(st == "eindeutig" for st, _ in qv):
            continue
        qv_hinweis = ", ".join(f"Querverweis {st}: Taufe {z}" for st, z in qv)

        kand = {}
        for c in namen(p["Familienname"]):
            for t in tauf_idx.get(c, []):
                if t["PID"] in kand or baum[t["PID"]] == baum[p["PID"]] or t["Geschlecht"] != p["Geschlecht"] \
                        or not gleicher_name(p["Familienname"], t["Familienname"]):
                    continue
                tjahr = jahr(t["Taufe"])
                if not (fenster[0] <= tjahr <= fenster[1]) or not ofb.vorname_norm(t["Vorname"]) \
                        or not vornamen_passen(p["Vorname"], t["Vorname"]):
                    continue
                kt = jahr(t["Tod"])
                if kt and (tj and t["Tod_ID"] != p["Tod_ID"] or kt < max(jahre)):
                    continue   # eigener Sterbefall passt nicht
                if any(set(range(min(fam_jahre(g) or [0]), max(fam_jahre(g) or [0]) + 1)) &
                       set(range(min(jahre), max(jahre) + 1)) for g in ehen[t["PID"]]):
                    continue   # gleichzeitig andere Ehe
                ziel = f"T:{t['Taufe_ID']}:K"
                if (quelle[0], ziel) in entschieden:
                    continue
                kand[t["PID"]] = t
        dkand = {}
        for c in namen(p["Familienname"]):
            for t in dat_idx.get(c, []):
                if t["ID"] in dkand or t["Geschlecht"] != p["Geschlecht"] or not gleicher_name(p["Familienname"], t["_nn"]) \
                        or not (fenster[0] <= jahr(t["Datum_ISO"]) <= fenster[1]) \
                        or not vornamen_passen(p["Vorname"], t["Kind_Vorname"]) or (quelle[1], t["ID"]) in entschieden:
                    continue
                dkand[t["ID"]] = t
        for nr, t in enumerate(sorted(dkand.values(), key=lambda t: (rufnamen(t["Kind_Vorname"]) != rufnamen(p["Vorname"]),
                                                                       t["Datum_ISO"]))[:3]):
            gleich = rufnamen(t["Kind_Vorname"]) == rufnamen(p["Vorname"])
            zeilen.append({
                "Entscheidung": alt.get((quelle[0], t["ID"]), ""),
                "Kategorie": "D Datteln, " + ("einziger Kandidat" if len(dkand) == 1 else "mehrere Kandidaten"),
                "Familienname": re.split(r"\s+(?:gen\.?|gt\.?|geb\.?)\s+", ofb.sauber(p["Familienname"]))[0],
                "Wurzel": f"{p['Vorname']} {p['Familienname']}".strip(),
                "Wurzel_Rolle": quelle[2] + (f", † {p['Tod'][:4]}" if p["Tod"] else ""),
                "Wurzel_Geburt": (f"{fenster[0]}–{fenster[1]}" if fenster[1] - fenster[0] > 3 else f"um {fenster[0] + 2}") + f" ({beleg})",
                "Wurzel_Baum": baum_text(baum[p["PID"]]),
                "Kandidat": f"{t['Kind_Vorname']} {t['_nn']}", "Kandidat_Taufe": f"{t['Datum_ISO']} Datteln",
                "Kandidat_Eltern": f"{t['Vater_Vorname']} {t['Vater_Nachname']} × {t['Mutter_Vorname']} {t['Mutter_Nachname']}"
                                   + (f", {t['Vater_Ort_Hof']}" if t["Vater_Ort_Hof"] else ""),
                "Kandidat_Baum": "Datteln", "Weitere_Kandidaten": len(dkand) - 1,
                "Hinweis": ", ".join(x for x in ("" if gleich else "Rufnamen nur teilweise gleich",
                                                 f"Lesung unsicher: {t['Unsicher']}" if t["Unsicher"] else "", qv_hinweis) if x),
                "Quelle": quelle[0], "Ziel": t["ID"], "Link_Quelle": link(quelle[1]), "Link_Ziel": t["Link"],
                "Vorschlag_ofb_link": "", "_sort": (-groesse[baum[p["PID"]]], nr), "_pid": ""})
        if not kand:
            continue
        reihen = sorted(kand.values(), key=lambda t: (rufnamen(t["Vorname"]) != rufnamen(p["Vorname"]),
                                                     -groesse[baum[t["PID"]]], t["Taufe"]))
        for nr, t in enumerate(reihen[:3]):
            gleich = rufnamen(t["Vorname"]) == rufnamen(p["Vorname"])
            kat = ("A eindeutig" if gleich and "Alter" in beleg else "B einziger Kandidat") if len(reihen) == 1 \
                else "C mehrere Kandidaten"
            ef = F.get(t["Eltern_Familie"], {})
            hinweise = []
            if not gleich:
                hinweise.append("Rufnamen nur teilweise gleich")
            if ehen[t["PID"]]:
                hinweise.append("Täufling hat schon eine andere Ehe (zweite Ehe?)")
            if qv_hinweis:
                hinweise.append(qv_hinweis)
            ziel = f"T:{t['Taufe_ID']}:K"
            punkte = vorschlag_ofb.get((quelle[0], ziel), "")
            zeilen.append({
                "Entscheidung": alt.get((quelle[0], ziel), ""), "Kategorie": kat,
                "Familienname": re.split(r"\s+(?:gen\.?|gt\.?|geb\.?)\s+", ofb.sauber(p["Familienname"]))[0],
                "Wurzel": f"{p['Vorname']} {p['Familienname']}".strip(),
                "Wurzel_Rolle": quelle[2] + (f", † {p['Tod'][:4]}" if p["Tod"] else ""),
                "Wurzel_Geburt": (f"{fenster[0]}–{fenster[1]}" if fenster[1] - fenster[0] > 3 else f"um {fenster[0] + 2}") + f" ({beleg})",
                "Wurzel_Baum": baum_text(baum[p["PID"]]),
                "Kandidat": f"{t['Vorname']} {t['Familienname']}".strip(), "Kandidat_Taufe": t["Taufe"],
                "Kandidat_Eltern": f"{ef.get('Mann_Name', '')} × {ef.get('Frau_Name', '')}" if ef else "",
                "Kandidat_Baum": baum_text(baum[t["PID"]]),
                "Weitere_Kandidaten": len(reihen) - 1, "Hinweis": ", ".join(hinweise),
                "Quelle": quelle[0], "Ziel": ziel, "Link_Quelle": link(quelle[1]), "Link_Ziel": link(t["Taufe_ID"]),
                "Vorschlag_ofb_link": f"ja ({punkte} Punkte)" if punkte else "",
                "_sort": (-max(groesse[baum[p["PID"]]], groesse[baum[t["PID"]]]), nr), "_pid": t["PID"]})
    # derselbe Täufling bei mehreren Wurzeln
    mehrfach = Counter(z["Ziel"] for z in zeilen)
    for z in zeilen:
        if mehrfach[z["Ziel"]] > 1:
            z["Hinweis"] = ", ".join(x for x in (z["Hinweis"], f"Kandidat auch bei anderer Wurzel ({mehrfach[z['Ziel']] - 1})") if x)
    zeilen.sort(key=lambda z: (z["Familienname"].lower(), z["Kategorie"], z["_sort"], z["Wurzel"]))
    with open(AUS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, FELDER, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(zeilen)
    print(len(zeilen), "Vorschläge ->", AUS, dict(Counter(z["Kategorie"][0] for z in zeilen)))


if __name__ == "__main__":
    main()
