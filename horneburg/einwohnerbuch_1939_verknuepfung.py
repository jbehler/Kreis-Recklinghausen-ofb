#!/usr/bin/env python3
"""Verknüpfungsvorschläge Einwohnerbuch 1939 → OFB-Personen.

Liest die beiden Verzeichnisse des Einwohnerbuchs 1939 (einwohnerbuch_1939.csv,
einwohnerbuch_1939_einwohner.csv, zusammengeführt über einwohnerbuch_1939_abgleich.csv)
und sucht für jede genannte Person Kandidaten im OFB (frische Personenliste aus
ofb_stand.py, ofb_personen.csv). Schreibt einwohnerbuch_1939_vorschlaege.csv.
Ziel ist der dauerhafte Erwähnungsschlüssel der OFB-Person (z. B. T:HOR_KB007-020-02:K),
PID_Stand nur die PID dieses Laufs (PIDs ändern sich bei jedem Lauf von ofb_link.py).

Kandidat ist eine OFB-Person,
- deren Familienname, Geburtsname, Ehename oder genannt-Name (Spalte Suchnamen) dem
  Nachnamen von 1939 entspricht (gleich nach Vereinheitlichung oder sehr ähnlich),
- deren Vorname passt (gleich, Kurzform, Abkürzung mit Punkt),
- die nach 1938 noch gelebt haben kann: kein Sterbeeintrag (das OFB reicht bis 1938),
  geboren 1845 oder später; ohne bekannte Geburt muss das erste Ereignis 1868 oder
  später liegen.
Belege: dieselbe Adresse 1900–1938 in adressen.csv (Person selbst oder ihre Familie).

Einschätzung:
- eindeutig: genau ein Kandidat, voller Vorname (nicht nur Johann/Maria/Anna),
  gleiche Adresse belegt, und der Kandidat passt zu keiner anderen Person von 1939.
- vorschlag: genau ein Kandidat, sonst nicht alle Bedingungen erfüllt.
- mehrdeutig: mehrere Kandidaten (alle stehen in der Liste).
Entscheidung bleibt leer: Jörg entscheidet J/N (AGENTS.md Grundregel 4). Das OFB
(ofb_link.py) wird nicht verändert.
"""
import csv
import difflib
import re
from collections import Counter, defaultdict
from pathlib import Path

import ofb_stand

HIER = Path(__file__).resolve().parent
TAUFNAMEN_ZUSATZ = {"johann", "johannes", "joh", "maria", "anna"}
KURZ_EXTRA = {"toni": {"antonia", "anton"}, "frz": {"franz"}, "max": {"maximilian"},
              "elfriede": {"frieda"}, "antonette": {"antonia"}, "marta": {"martha"},
              "josefine": {"josefa", "josepha"}, "jan": {"johann", "johannes"},
              "klemens": {"clemens"}, "ignatz": {"ignatius", "ignaz"},
              "theresia": {"teresia", "theresa"}, "margarete": {"margaretha", "margareta"},
              "kaspar": {"caspar"}, "stefan": {"stephan", "stephanus"}}


def lies(name):
    with open(HIER / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def grund(s):
    s = s.lower().replace("?", "").replace("ß", "ss")
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("é", "e")):
        s = s.replace(a, b)
    return s


def nn(s):
    """Nachname vereinheitlicht (nur für den Vergleich)."""
    s = re.sub(r"[^a-z]", "", grund(s))
    for a, b in (("ph", "f"), ("th", "t"), ("ck", "k"), ("c", "k"), ("y", "i"), ("dt", "t"), ("tz", "z")):
        s = s.replace(a, b)
    s = re.sub(r"(.)\1", r"\1", s)
    return s


def vn_tokens(s):
    """Vornamen-Teile: (vereinheitlicht, mit Punkt abgekürzt?)."""
    aus = []
    for t in grund(s).replace("-", " ").split():
        abk = t.endswith(".")
        t = re.sub(r"[^a-z]", "", t)
        if not t:
            continue
        for a, b in (("ph", "f"), ("th", "t"), ("c", "k"), ("y", "i")):
            t = t.replace(a, b)
        aus.append((t, abk))
    return aus


def lade_kurzformen():
    k = defaultdict(set)
    for r in lies("vornamen_kurzformen.csv"):
        kurz = vn_tokens(r["Kurzform"])[0][0]
        for v in r["Vollformen"].split("|"):
            k[kurz].add(vn_tokens(v)[0][0])
    for a, bs in KURZ_EXTRA.items():
        for b in bs:
            k[vn_tokens(a)[0][0]].add(vn_tokens(b)[0][0])
    return k


KURZ = lade_kurzformen()


def token_passt(x, xabk, y):
    """Stufe 2 = gleich, 1 = Kurzform/Abkürzung, 0 = nein."""
    if x == y:
        return 2
    if y in KURZ.get(x, ()) or x in KURZ.get(y, ()):
        return 1
    if xabk and y.startswith(x):
        return 1
    return 0


def vorname_vergleich(v1939, vofb):
    """Gibt (Stufe, passende Teile) zurück. Stufe 2 voller Vorname, 1 Kurzform/Abkürzung,
    0.5 nur Taufnamen-Zusatz (Johann/Maria/Anna), 0 kein Treffer."""
    ofb = [t for t, _ in vn_tokens(vofb)]
    beste, teile = 0, []
    for x, abk in vn_tokens(v1939):
        for y in ofb:
            st = token_passt(x, abk, y)
            if st and x in TAUFNAMEN_ZUSATZ and len(ofb) > 1:
                st = 0.5
            if st > beste:
                beste = st
            if st:
                teile.append(y)
    return beste, teile


def strasse_norm(s):
    s = grund(s).replace(" ", "").replace("strasse", "str").replace("weg", "str")
    return s


def jahr(s):
    m = re.search(r"(1[789]\d\d)", s or "")
    return int(m.group(1)) if m else None


def main():
    # frischer OFB-Stand: die eingecheckte personen_zeitungssuche.csv kann ältere PIDs haben
    personen_frisch, _, anker = ofb_stand.stand()
    zs = {r["PID"]: r for r in personen_frisch}
    ofb = {r["PID"]: r for r in lies("ofb_personen.csv")}
    fam = {r["FID"]: r for r in lies("ofb_familien.csv")}

    # Geschlecht der Vornamen aus dem OFB (für Josef/Josefa usw.)
    gzaehl = defaultdict(Counter)
    for r in ofb.values():
        for t, _ in vn_tokens(r["Vorname"])[:1]:
            gzaehl[t][r["Geschlecht"]] += 1

    def geschlecht(v):
        t = vn_tokens(v)
        if not t:
            return ""
        c = gzaehl.get(t[0][0])
        if c and c.most_common(1)[0][1] >= 3 * max(1, sum(c.values()) - c.most_common(1)[0][1]):
            return c.most_common(1)[0][0]
        return ""

    # Kandidaten: lebten möglicherweise 1939
    kandidaten = []
    for pid, z in zs.items():
        if z["Tod"]:
            continue
        geb = jahr(z["Taufe"]) or jahr(z["Geburt_lt_Angabe"])
        ev = [int(x) for x in re.findall(r"1[789]\d\d", z["Ereignisse_von_bis"])]
        if geb:
            if not 1845 <= geb <= 1925:
                continue
        elif not ev or min(ev) < 1868:
            continue
        namen = {nn(x) for x in z["Suchnamen"].split(",") if x.strip()}
        namen |= {nn(x) for x in re.split(r"\s+(?:geb\.|gt\.|genannt)\s+", z["Familienname"]) if x.strip()}
        namen.discard("")
        kandidaten.append((pid, z, geb, namen))

    # Adressbelege 1900-1938: die Person selbst, ihre Familie (Eltern, Geschwister,
    # Ehepartner, Kinder) und Anzeigen des Todes unter ihrem Namen
    def familien(pid):
        o = ofb.get(pid, {})
        return {f.strip() for f in ((o.get("Ehe_Familien") or "") + "," + (o.get("Eltern_Familie") or "")).split(",") if f.strip()}

    adr_pid, adr_fid, anzeigen = defaultdict(list), defaultdict(list), []
    for a in lies("adressen.csv"):
        if a["Quelle_ID"].startswith("ADB") or not a["Strasse"] or not a["Jahr"].isdigit():
            continue
        if not 1900 <= int(a["Jahr"]) <= 1938:
            continue
        eintrag = (strasse_norm(a["Strasse"]), a["Hausnr"].lower(), a["Jahr"], a["Quelle_ID"], a["Strasse"], a["Hausnr"])
        if a["PID"]:
            adr_pid[a["PID"]].append(eintrag + ("selbst",))
            for f in familien(a["PID"]):
                adr_fid[f].append(eintrag + ("Familie " + f,))
        elif a["FID"]:
            adr_fid[a["FID"]].append(eintrag + ("Familie " + a["FID"],))
        elif a["Rolle"].startswith("Anzeige"):
            anzeigen.append((a["Name_Quelle"], eintrag + ("Anzeige " + a["Name_Quelle"],)))

    def belege(pid, z, geb):
        b = list(adr_pid.get(pid, []))
        for f in familien(pid):
            b += [e for e in adr_fid.get(f, []) if e[3] not in {x[3] for x in b}]
        namen = {nn(x) for x in z["Suchnamen"].split(",") if x.strip()}
        for name, e in anzeigen:
            teile = re.split(r"\s+(?:gen\.|genannt|gt\.|geb\.)\s+", name.replace("?", ""))[0].split()
            if geb and int(e[2]) - geb < 18:
                continue  # als Kind kein Anzeigender
            if len(teile) >= 2 and nn(teile[-1]) in namen and vorname_vergleich(" ".join(teile[:-1]), z["Vornamen"])[0] >= 1:
                b.append(e)
        return b

    # Personen 1939: Paare aus dem Abgleich zusammenführen
    strv = {r["ID"]: r for r in lies("einwohnerbuch_1939.csv")}
    alpha = {r["ID"]: r for r in lies("einwohnerbuch_1939_einwohner.csv")}
    personen = []
    gepaart = set()
    for r in lies("einwohnerbuch_1939_abgleich.csv"):
        s = strv[r["ID_Strassenverz"]]
        if not s["Vorname"]:
            continue  # Einrichtung
        eintraege = [s]
        if r["ID_Einwohnerverz"]:
            eintraege.append(alpha[r["ID_Einwohnerverz"]])
            gepaart.add(r["ID_Einwohnerverz"])
        personen.append(eintraege)
    for aid, a in alpha.items():
        if aid not in gepaart:
            personen.append([a])

    ergebnis = []
    treffer_je_pid = Counter()
    for eintraege in personen:
        ids = " + ".join(e["ID"] for e in eintraege)
        nachnamen = {e["Nachname"] for e in eintraege}
        vornamen = {e["Vorname"] for e in eintraege}
        adressen = {(strasse_norm(e["Strasse"]), e["Hausnr"].lower()) for e in eintraege if e["Strasse"]}
        strassen = {a for a, _ in adressen}
        g1939 = {geschlecht(v) for v in vornamen} - {""}
        beruf = ", ".join(sorted({e["Beruf_Stand"] for e in eintraege if e["Beruf_Stand"]}))
        k = []
        for pid, z, geb, namen in kandidaten:
            # Nachname
            nstufe = 0
            for n1 in nachnamen:
                x = nn(n1)
                for y in namen:
                    if x == y:
                        nstufe = max(nstufe, 2)
                    elif len(x) > 4 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.85:
                        nstufe = max(nstufe, 1)
            if not nstufe:
                continue
            if g1939 and z["Geschlecht"] and z["Geschlecht"] not in g1939:
                continue
            vst, teile = 0, []
            for v in vornamen:
                s_, t_ = vorname_vergleich(v, z["Vornamen"] or ofb.get(pid, {}).get("Vorname", ""))
                if s_ > vst:
                    vst, teile = s_, t_
            if not vst:
                continue
            b = belege(pid, z, geb)
            gleich = sorted({(e[2], e[3], e[6]) for e in b if (e[0], e[1]) in adressen})
            nur_str = sorted({(e[2], e[3], e[4], e[5]) for e in b if e[0] in strassen and (e[0], e[1]) not in adressen})
            # verheiratete Frau: 1939 steht sie unter dem Namen des (letzten) Ehemanns
            andere_ehe = []
            if z["Geschlecht"] == "w":
                n1939 = {nn(x) for x in nachnamen}
                for f in (ofb.get(pid, {}).get("Ehe_Familien") or "").split(","):
                    m = fam.get(f.strip(), {}).get("Mann", "")
                    if not m:
                        continue
                    mnamen = {nn(x) for x in zs.get(m, {}).get("Suchnamen", "").split(",") if x.strip()}
                    mnamen |= {nn(fam[f.strip()]["Mann_Name"].split()[-1])} if fam[f.strip()]["Mann_Name"] else set()
                    if n1939 & mnamen:
                        andere_ehe = []
                        break
                    andere_ehe.append(fam[f.strip()]["Mann_Name"])
            punkte = -20 * bool(andere_ehe) + (40 if nstufe == 2 else 25) + {2: 30, 1: 20, 0.5: 5}[vst] + (40 if gleich else 0) \
                + (10 if nur_str and not gleich else 0) + (5 if geb else 0)
            k.append({"pid": pid, "z": z, "geb": geb, "nstufe": nstufe, "vst": vst, "gleich": gleich,
                      "nur_str": nur_str, "punkte": punkte, "andere_ehe": andere_ehe})
        k.sort(key=lambda c: -c["punkte"])
        for c in k:
            treffer_je_pid[c["pid"]] += 1
        ergebnis.append((eintraege, ids, beruf, k))

    # Haushalt: wohnt ein OFB-Angehöriger des Kandidaten (Ehepartner, Kind, Elternteil,
    # Geschwister) 1939 an derselben Adresse, d. h. ist er Kandidat einer anderen Person
    # derselben Adresse? Wohnen Angehörige 1939 woanders, wird das nur vermerkt.
    def pids(text):
        return [x.strip() for x in (text or "").split(",") if x.strip()]

    def angehoerige(pid):
        o = ofb.get(pid, {})
        rel = {}
        for f in pids(o.get("Ehe_Familien")):
            fr = fam.get(f, {})
            for x in (fr.get("Mann"), fr.get("Frau")):
                if x and x != pid:
                    rel[x] = "Ehepartner"
            for x in pids(fr.get("Kinder")):
                rel.setdefault(x, "Kind")
        fr = fam.get(o.get("Eltern_Familie", ""), {})
        for x in (fr.get("Mann"), fr.get("Frau")):
            if x:
                rel.setdefault(x, "Elternteil")
        for x in pids(fr.get("Kinder")):
            if x != pid:
                rel.setdefault(x, "Geschwister")
        return rel

    adr_person = []
    for eintraege, ids, beruf, k in ergebnis:
        adr_person.append({(strasse_norm(e["Strasse"]), e["Hausnr"].lower()) for e in eintraege if e["Strasse"]})
    kandidat_von = defaultdict(list)  # PID -> [(Index der Person 1939)]
    for i, (_, _, _, k) in enumerate(ergebnis):
        for c in k:
            kandidat_von[c["pid"]].append(i)
    for i, (eintraege, ids, beruf, k) in enumerate(ergebnis):
        for c in k:
            c["haushalt"], c["woanders"] = [], []
            for rpid, art in angehoerige(c["pid"]).items():
                for j in kandidat_von.get(rpid, []):
                    if j == i:
                        continue
                    e2 = ergebnis[j][0][0]
                    name2 = f"{e2['Vorname']} {e2['Nachname']}"
                    rz = zs.get(rpid, {})
                    rname = f"{rz.get('Vornamen', '')} {rz.get('Familienname', '')}".strip()
                    rgeb = jahr(rz.get("Taufe")) or jahr(rz.get("Geburt_lt_Angabe"))
                    rname += f" (* {rgeb})" if rgeb else ""
                    if adr_person[i] & adr_person[j]:
                        c["haushalt"].append(f"{art} {rname} als Kandidat für {name2} [[{ergebnis[j][1].split(' + ')[-1]}]]")
                    else:
                        c["woanders"].append(f"{art} {rname} als Kandidat für {name2}, {e2['Strasse']} {e2['Hausnr']}")
            c["haushalt"] = list(dict.fromkeys(c["haushalt"]))
            c["woanders"] = list(dict.fromkeys(c["woanders"]))
            if c["haushalt"]:
                c["punkte"] += 25
        k.sort(key=lambda c: -c["punkte"])

    zeilen = []
    for eintraege, ids, beruf, k in ergebnis:
        e0 = eintraege[0]
        name1939 = " / ".join(dict.fromkeys(f"{e['Vorname']} {e['Nachname']}" for e in eintraege))
        adr1939 = " / ".join(dict.fromkeys(f"{e['Strasse']} {e['Hausnr']}".strip() for e in eintraege))
        links = " ".join(dict.fromkeys(e["Link"] for e in eintraege))
        if not k:
            continue
        for c in k:
            z = c["z"]
            if len(k) > 1:
                einsch = "mehrdeutig"
            elif c["vst"] == 2 and c["gleich"] and c["nstufe"] == 2 and treffer_je_pid[c["pid"]] == 1 and not c["andere_ehe"]:
                einsch = "eindeutig"
            else:
                einsch = "vorschlag"
            gr = []
            gr.append("Nachname gleich" if c["nstufe"] == 2 else "Nachname ähnlich")
            gr.append({2: "Vorname gleich", 1: "Vorname als Kurzform/Abkürzung", 0.5: "nur Taufnamen-Zusatz Johann/Maria/Anna gleich"}[c["vst"]])
            if c["geb"]:
                gr.append(f"geboren um {c['geb']} (1939 etwa {1939 - c['geb']} Jahre)")
            else:
                gr.append(f"Geburt unbekannt, im OFB {z['Ereignisse_von_bis']}")
            if c["gleich"]:
                gr.append("gleiche Adresse " + ", ".join(f"{j} {art} [[{q}]]" for j, q, art in c["gleich"][:4]))
            elif c["nur_str"]:
                gr.append("gleiche Straße, andere Nr. " + ", ".join(f"{s} {n} {j} [[{q}]]" for j, q, s, n in c["nur_str"][:3]))
            else:
                gr.append("keine Adresse 1900–1938 im OFB")
            alter = 1939 - c["geb"] if c["geb"] else None
            if alter and re.search(r"haustochter|student", beruf.lower()) and (alter > 40 or z["Ehepartner"]):
                gr.append(f"Achtung: 1939 {beruf}, Kandidat aber {alter} Jahre" + (" und verheiratet" if z["Ehepartner"] else ""))
            if alter and re.search(r"witwe", beruf.lower()) and not z["Ehepartner"] and not ofb.get(c["pid"], {}).get("Ehe_Familien"):
                gr.append("Achtung: 1939 Witwe, im OFB keine Ehe")
            if alter and alter < 50 and re.search(r"invalid|inv\.|rentner|witwe", beruf.lower()):
                gr.append(f"Hinweis: 1939 {beruf} mit {alter} Jahren")
            if c["andere_ehe"]:
                gr.append("Achtung: im OFB verheiratet mit " + " / ".join(c["andere_ehe"]) + ", 1939 wäre der Ehename zu erwarten")
            if c["haushalt"]:
                gr.append("Haushalt 1939 passt: " + ", ".join(c["haushalt"][:4]))
                andere = [x for x in k if x is not c]
                if andere and not any(x["haushalt"] for x in andere):
                    gr.append("nur dieser Kandidat lebt 1939 mit OFB-Angehörigen zusammen")
            elif c["woanders"]:
                gr.append("Angehörige 1939 nur an anderer Adresse: " + ", ".join(c["woanders"][:3]))
            if treffer_je_pid[c["pid"]] > 1:
                gr.append(f"Kandidat passt zu {treffer_je_pid[c['pid']]} Einträgen von 1939")
            zeilen.append({
                "Entscheidung": "", "Einschaetzung": einsch, "Quelle": ids, "Ziel": anker[c["pid"]],
                "PID_Stand": c["pid"],
                "Punkte": str(c["punkte"]), "Name_1939": name1939, "Beruf_1939": beruf,
                "Adresse_1939": adr1939, "OFB_Name": f"{z['Vornamen']} {z['Familienname']}".strip(),
                "OFB_Lebensdaten": z["Ereignisse_von_bis"],
                "OFB_Geburt": z["Taufe"] or z["Geburt_lt_Angabe"],
                "OFB_Ehepartner": z["Ehepartner"], "OFB_Eltern": z["Eltern"],
                "OFB_Quellen": z["Quellen_IDs"],
                "Grund": ", ".join(gr), "Link_1939": links, "Ausschnitt_1939": e0["Ausschnitt"],
            })
    for r in zeilen:
        for key, v in r.items():
            if ";" in v:
                r[key] = v.replace(";", ",")
    reihen = {"eindeutig": 0, "vorschlag": 1, "mehrdeutig": 2}
    zeilen.sort(key=lambda r: (reihen[r["Einschaetzung"]], r["Quelle"], -int(r["Punkte"])))
    with open(HIER / "einwohnerbuch_1939_vorschlaege.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)
    pers = Counter()
    for r in zeilen:
        pers[(r["Einschaetzung"], r["Quelle"])] += 1
    je = Counter(e for e, _ in pers)
    print(f"{len(personen)} Personen 1939, davon mit Kandidaten: {len({q for _, q in pers})}")
    for e in ("eindeutig", "vorschlag", "mehrdeutig"):
        print(f"  {e}: {je[e]} Personen")
    print(f"{len(zeilen)} Zeilen in einwohnerbuch_1939_vorschlaege.csv")


if __name__ == "__main__":
    main()
