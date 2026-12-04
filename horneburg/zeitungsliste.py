#!/usr/bin/env python3
"""Tabelle für die Zeitungssuche: Personen des OFB Horneburg, die nach 1850 gelebt haben (oder gelebt haben können).
python3 zeitungsliste.py  -> personen_zeitungssuche.csv  (Semikolon, UTF-8)"""
import contextlib, csv, io, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); sys.path.insert(0, D)
ns = {"__name__": "ofb_link_import", "__file__": os.path.join(D, "ofb_link.py")}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(D, "ofb_link.py"), encoding="utf-8").read(), ns)
personen, info, pid, familien = ns["personen"], ns["info"], ns["pid"], ns["familien"]
sauber, jahr, GEN = ns["sauber"], ns["jahr"], ns["GEN"]
bester_name = ns["bester_name"]

def j_(x):
    return jahr(x) if x else None

# Mentions je Person
ment = {}
for k, p in pid.items():
    ment.setdefault(p, []).append(k)
fam_by_id = {f["id"]: f for f in familien.values()}
pname = {}
for p, d in personen.items():
    vn, nn, nnv = bester_name(d); pname[p] = f"{vn} {nnv}".strip()

def ereignisjahre(p):
    js = []
    for k in ment.get(p, []):
        q = info[k]["q"]
        for f in ("Datum_ISO", "Datum_Tod", "Datum_Begraebnis"):
            if q.get(f) and j_(q[f]): js.append(j_(q[f]))
    return js

def text(*xs):
    return "; ".join(x for x in xs if x)

rows = []
for p, d in personen.items():
    js = ereignisjahre(p)
    if not js:
        continue
    t = d["taufe"][0] if d["taufe"] else None
    ty = j_(t["Datum_ISO"]) if t else None
    tode = d["tod"]
    tj = min([j_(s["Datum_Tod"] or s["Datum_Begraebnis"]) for s in tode if j_(s["Datum_Tod"] or s["Datum_Begraebnis"])] or [None])
    spaet = max(js)
    # nach 1850 gelebt: Ereignis ab 1850, oder (geboren ab 1775 und kein Tod bekannt)
    if not (spaet >= 1850 or (not tj and ((ty and ty >= 1775) or min(js) >= 1790))):
        continue
    if tj and tj < 1850:
        continue
    vn, nn, nnv = bester_name(d)
    # Namensvarianten
    var = []
    for k in ment[p]:
        x = f"{info[k]['vn']} {info[k]['nn']}".strip()
        if x and x not in var: var.append(x)
    # Beruf / Stand / Wohnort
    beruf, ort, quellen = [], [], []
    for k in ment[p]:
        typ, eid, rolle = k.split(":")
        q = info[k]["q"]; quellen.append(q["ID"])
        if rolle == "D":
            if q.get("STA"):
                beruf.append(q.get("Stand_Beruf", "")); ort.append(q.get("Wohnort", ""))
            else:
                beruf.append(q.get("Stand_Beruf_Ort", ""))
        elif rolle in ("B", "F"):
            pre = "Br" if rolle == "B" else "Braut"
            if q.get("STA"):
                beruf.append(q.get(pre + "_Stand", "")); ort.append(q.get(pre + "_Wohnort", ""))
            else:
                beruf.append(q.get(pre + "_Herkunft_Stand", ""))
        elif rolle == "V":
            ort.append(q.get("Vater_Ort_Hof", ""))
            m = re.search(r"Vater ([A-ZÄÖÜ][a-zäöüß]+(?:meister|er|mann|wirth?|ling)?)", q.get("Bemerkung", "") or "")
            if m: beruf.append(m.group(1))
    # Geburtsdatum/-jahr aus Angaben bei Heirat/Tod ("geb. 12. Januar 1873", "25 J. 10 M.", "64 Jahre")
    geb, geb_quelle = "", ""
    for k in ment[p]:
        typ, eid, rolle = k.split(":"); q = info[k]["q"]
        felder = [q.get("Geburtsdatum_Geburtsort", ""), q.get("Alter", "")] if rolle == "D" else \
                 [q.get(("Br" if rolle == "B" else "Braut") + "_Herkunft_Stand", ""), q.get(("Br" if rolle == "B" else "Braut") + "_Alter_Geb", "")] if rolle in ("B", "F") else []
        for f_ in felder:
            m = re.search(r"geb\.?\s*(?:am\s*)?(\d{1,2}\.\s*(?:\d{1,2}\.|[A-Za-zäöü]+\.?)\s*\d{4})", f_ or "")
            if m and not geb:
                geb, geb_quelle = m.group(1), q["ID"]
    if not geb and not t:
        for k in ment[p]:
            typ, eid, rolle = k.split(":"); q = info[k]["q"]
            a = q.get("Alter", "") if rolle == "D" else (q.get(("Br" if rolle == "B" else "Braut") + "_Herkunft_Stand", "") + " " + q.get(("Br" if rolle == "B" else "Braut") + "_Alter_Geb", "")) if rolle in ("B", "F") else ""
            m = re.search(r"(\d{1,3})\s*(?:J\b|J\.|Jahr)", a or "")
            ej = j_(q.get("Datum_ISO") or q.get("Datum_Tod") or q.get("Datum_Begraebnis"))
            if m and ej:
                geb, geb_quelle = f"ca. {ej - int(m.group(1))}", q["ID"]; break
    MUELL = re.compile(r"^(\d+\s*(J|Jahre?|M|Mon|T|Tg|Tage)\.?.*|kath\.?|ev\.?|evangelisch|katholisch|unverehelicht|ledig|geb\..*|\d+)$", re.I)
    def uniq(xs):
        teile = []
        for x in xs:
            for y in re.split(r";\s*", sauber(x or "")):
                y = y.strip(" ,")
                if y and y != "-" and not MUELL.match(y) and y not in teile:
                    teile.append(y)
        return "; ".join(teile)
    # Ehepartner, Eltern, Kinder
    ehe = []
    for fid in sorted(d["ehe_fam"]):
        f = fam_by_id[fid]
        part = f["frau"] if f["mann"] == p else f["mann"]
        hd = ", ".join(sorted({h["Datum_ISO"] for h in f["heirat"]}))
        ehe.append(f"{pname.get(part, '?')} ({part})" + (f" ⚭ {hd}" if hd else ""))
    eltern = []
    for fid in sorted(d["eltern_fam"]):
        f = fam_by_id[fid]
        eltern.append(" & ".join(f"{pname.get(x)} ({x})" for x in (f["mann"], f["frau"]) if x))
    kinder = []
    for fid in sorted(d["ehe_fam"]):
        for tt in fam_by_id[fid]["taufen"]:
            k = pid.get(f"T:{tt['ID']}:K")
            if k: kinder.append(f"{pname.get(k)} {tt['Datum_ISO'][:4]}")
    sterbeort = ""
    for s in tode:
        if s.get("Sterbeort"): sterbeort = s["Sterbeort"]; break
    nn_such = []
    for x in [nnv] + [info[k]["nn"] for k in ment[p]]:
        for y in re.split(r"\s+(?:gen\.?|gt\.?|genannt|geb\.?|geborene|verw\.?|condicta|alias|vulgo)\s+", sauber(x or ""), flags=re.I):
            y = y.strip(" ,")
            if y and y not in nn_such: nn_such.append(y)
    rows.append({
        "PID": p, "Familienname": nnv, "Vornamen": vn, "Geschlecht": "/".join(sorted(d["g"])),
        "Namensvarianten": " | ".join(var),
        "Suchnamen": ", ".join(nn_such),
        "Taufe": t["Datum_ISO"] if t else "",
        "Geburt_lt_Angabe": geb + (f" ({geb_quelle})" if geb_quelle else ""),
        "Tod": (tode[0]["Datum_Tod"] or tode[0]["Datum_Begraebnis"]) if tode else "",
        "Sterbeort": sterbeort,
        "Ereignisse_von_bis": f"{min(js)}–{max(js)}",
        "Beruf_Stand": uniq(beruf), "Wohnort_Adresse": uniq(ort),
        "Ehepartner": " | ".join(ehe), "Eltern": " | ".join(eltern),
        "Kinder": ", ".join(kinder),
        "Quellen_IDs": ", ".join(dict.fromkeys(quellen)),
    })
rows.sort(key=lambda r: (r["Familienname"].lower(), r["Vornamen"].lower(), r["Taufe"]))
F = ["PID", "Familienname", "Vornamen", "Geschlecht", "Namensvarianten", "Suchnamen", "Taufe", "Geburt_lt_Angabe", "Tod", "Sterbeort",
     "Ereignisse_von_bis", "Beruf_Stand", "Wohnort_Adresse", "Ehepartner", "Eltern", "Kinder", "Quellen_IDs"]
with open(os.path.join(D, "personen_zeitungssuche.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, F, delimiter=";", extrasaction="ignore"); w.writeheader(); w.writerows(rows)
print(len(rows), "Personen -> personen_zeitungssuche.csv")
