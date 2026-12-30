"""Erzeugt Suchindizes und datengetriebene Einstiegsgeschichten für die Website.

Schreibt in den Datenordner der gebauten Website:
- daten/entdecken.json: Einstiegsgeschichten je Ansicht, Beispiel-Suchbegriffe sowie
  Suchdaten zu Berufen, Todesursachen und Querverweis-Orten.
- daten/suche_personen_<ort>.json: kompakte Personen-Suchindizes für Horneburg,
  Datteln, Ahsen und Oer (werden im Browser erst bei Bedarf geladen).

Alle Kennzahlen entstehen aus den aktuellen CSV-Dateien des Repositorys; auswärtige
Personen (Spalte Auswaertig = J) zählen nicht mit.
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
WEB = WURZEL / "website"
HOR = WURZEL / "horneburg"
DAT = WURZEL / "datteln"
WAL = WURZEL / "waltrop"
AHS = WURZEL / "ahsen"
OER = WURZEL / "oer"

ORTE = ("Horneburg", "Datteln", "Waltrop", "Ahsen", "Oer")
NETZ_ORTE = ("Horneburg", "Datteln", "Ahsen", "Oer")
KUERZEL_ORT = {"HOR": "Horneburg", "DAT": "Datteln", "WAL": "Waltrop", "AHS": "Ahsen", "OER": "Oer", "STA": "Standesamt Waltrop"}


def _jahr(wert):
    s = (wert or "").strip()
    m = re.match(r"^(\d{4})", s)
    return int(m.group(1)) if m else None


def _jahre_aus_feldern(*felder):
    werte = []
    for f in felder:
        for teil in (f or "").split(","):
            j = _jahr(teil)
            if j:
                werte.append(j)
    return (min(werte), max(werte)) if werte else (None, None)


def _fmt(n):
    return f"{int(n):,}".replace(",", "\u202f")


def _vollname(vn, nn):
    return " ".join(p for p in ((vn or "").strip(), (nn or "").strip()) if p)


def _personen_eintrag(pid, name, von, bis, wt=False, alt=""):
    zeile = [pid, name, von, bis]
    if alt:
        zeile.extend([1 if wt else 0, alt])
    elif wt:
        zeile.append(1)
    return zeile


def _personen_horneburg(hor_ofb):
    eintraege = []
    namen = {}
    for p in hor_ofb("ofb_personen.csv"):
        pid = p["PID"].strip()
        name = _vollname(p.get("Vorname"), p.get("Familienname"))
        if not pid or not name:
            continue
        von, bis = _jahre_aus_feldern(p.get("Taufe"), p.get("Heiraten"), p.get("Tod"))
        wt = bool((p.get("WikiTree_ID") or "").strip())
        eintraege.append(_personen_eintrag(pid, name, von, bis, wt=wt))
        namen[pid] = name
    eintraege.sort(key=lambda r: (r[2] or 9999, r[1].lower(), r[0]))
    return eintraege, namen


def _personen_standard(pfad, lies):
    if not pfad.exists():
        return []
    eintraege = []
    for p in lies(pfad):
        pid = (p.get("PID") or "").strip()
        name = _vollname(p.get("Vorname"), p.get("Familienname"))
        if not pid or not name:
            continue
        von, bis = _jahre_aus_feldern(p.get("Geburt"), p.get("Taufe"), p.get("Tod"))
        alt = (p.get("Weitere_Namen") or "").strip()
        eintraege.append(_personen_eintrag(pid, name, von, bis, alt=alt))
    eintraege.sort(key=lambda r: (r[2] or 9999, r[1].lower(), r[0]))
    return eintraege


def _personen_ahsen(lies, ahsen_pids):
    pfad = AHS / "ofb_familien.csv"
    if not pfad.exists():
        return []
    taufen = {t["ID"]: t for t in lies(AHS / "taufen_ahsen.csv")}
    register = ahsen_pids()
    personen = {}

    def sichern(schluessel, vn="", nn="", taufe="", heirat=""):
        p = personen.setdefault(schluessel, {"vn": "", "nn": "", "jahre": [], "alt": []})
        if not p["vn"] and vn:
            p["vn"] = vn
        if not p["nn"] and nn:
            p["nn"] = nn
        for d in (taufe, heirat):
            j = _jahr(d)
            if j:
                p["jahre"].append(j)
        neu = _vollname(vn, nn)
        haupt = _vollname(p["vn"], p["nn"])
        if neu and haupt and neu.lower() != haupt.lower() and neu not in p["alt"]:
            p["alt"].append(neu)
        return p

    rollen = {}
    for f in lies(pfad):
        hid = f["Heirat_ID"]
        hd = f["Heirat"]
        for partner, kuerzel in (("Mann", "B"), ("Frau", "F")):
            quelle = f"{hid}:{kuerzel}"
            tid = (f.get(partner + "_Taufe_ID") or "").strip()
            schluessel = tid or quelle
            t = taufen.get(tid) if tid else None
            if t:
                sichern(schluessel, t.get("Kind_Vorname", ""), t.get("Vater_Nachname") or t.get("Mutter_Nachname", ""),
                        taufe=t.get("Datum_ISO", ""), heirat=hd)
                sichern(schluessel, f.get(partner + "_VN", ""), f.get(partner + "_NN", ""), heirat=hd)
            else:
                sichern(schluessel, f.get(partner + "_VN", ""), f.get(partner + "_NN", ""), heirat=hd)
            rollen[f"H:{hid}:{kuerzel}"] = schluessel
        for kind in filter(None, (k.strip() for k in (f.get("Kinder_Taufe_IDs") or "").split(","))):
            t = taufen.get(kind)
            if t:
                sichern(kind, t.get("Kind_Vorname", ""), t.get("Vater_Nachname") or t.get("Mutter_Nachname", ""),
                        taufe=t.get("Datum_ISO", ""))
                rollen[f"T:{kind}:K"] = kind

    wt_pids = set()
    wt_pfad = AHS / "wikitree_ids_manuell.csv"
    if wt_pfad.exists():
        for z in lies(wt_pfad):
            schluessel = rollen.get(z.get("Erwaehnung", ""))
            if schluessel:
                wt_pids.add(schluessel)

    eintraege = []
    gesehen = set()
    for schluessel, p in personen.items():
        erw = f"T:{schluessel}:K" if schluessel in taufen else f"H:{schluessel}"
        pid = register.get(erw)
        if not pid or pid in gesehen:
            continue
        gesehen.add(pid)
        name = _vollname(p["vn"], p["nn"])
        if not name:
            continue
        von = min(p["jahre"]) if p["jahre"] else None
        bis = max(p["jahre"]) if p["jahre"] else None
        alt = " | ".join(p["alt"][:3])
        eintraege.append(_personen_eintrag(pid, name, von, bis, wt=(schluessel in wt_pids), alt=alt))
    eintraege.sort(key=lambda r: (r[2] or 9999, r[1].lower(), r[0]))
    return eintraege


def _berufe_daten(lies, hor_namen):
    pfad = HOR / "berufe_nennungen.csv"
    if not pfad.exists():
        return []
    felder = defaultdict(lambda: {"pids": set(), "nennungen": 0, "jahre": [], "dz": defaultdict(set),
                                  "schreib": Counter(), "beispiele": {}})
    berufe = defaultdict(lambda: {"feld": "", "pids": set(), "nennungen": 0, "jahre": [], "dz": defaultdict(set),
                                  "schreib": Counter(), "beispiele": {}})
    for z in lies(pfad):
        pid = (z.get("Person") or "").strip()
        if pid.startswith("A"):
            continue   # auswärtige Personen nicht mitzählen
        feld = (z.get("Berufsfeld") or "").strip()
        beruf = (z.get("Beruf") or "").strip()
        schreib = (z.get("Schreibweise") or "").strip()
        j = _jahr(z.get("Jahr"))
        for ziel, name, ist_beruf in ((felder, feld, False), (berufe, beruf, True)):
            if not name:
                continue
            d = ziel[name]
            if ist_beruf and feld and not d["feld"]:
                d["feld"] = feld
            d["nennungen"] += 1
            if schreib:
                d["schreib"][schreib] += 1
            if pid:
                d["pids"].add(pid)
                if j:
                    d["dz"][j // 10 * 10].add(pid)
                    if pid not in d["beispiele"] or j < d["beispiele"][pid]:
                        d["beispiele"][pid] = j
            if j:
                d["jahre"].append(j)

    def ausgeben(daten, typ):
        erg = []
        for name, d in daten.items():
            spitze = max(d["dz"].items(), key=lambda kv: (len(kv[1]), -kv[0]))[0] if d["dz"] else None
            beispiele = sorted(
                ((j, pid, hor_namen[pid]) for pid, j in d["beispiele"].items() if pid in hor_namen),
                key=lambda x: (x[0], x[2].lower())
            )
            # Gestreute Auswahl über die Zeit, damit frühe, mittlere und späte Personen sichtbar werden
            if len(beispiele) > 6:
                schritt = (len(beispiele) - 1) / 5
                beispiele = [beispiele[round(i * schritt)] for i in range(6)]
            erg.append({
                "name": name,
                "typ": typ,
                "feld": d["feld"] if typ == "beruf" else name,
                "personen": len(d["pids"]),
                "nennungen": d["nennungen"],
                "von": min(d["jahre"]) if d["jahre"] else None,
                "bis": max(d["jahre"]) if d["jahre"] else None,
                "spitze": spitze,
                "schreibweisen": [w for w, _ in d["schreib"].most_common(8)],
                "beispiele": [[pid, pname, j] for j, pid, pname in beispiele],
            })
        return erg

    ergebnis = ausgeben(felder, "feld") + ausgeben(berufe, "beruf")
    ergebnis.sort(key=lambda r: (0 if r["typ"] == "feld" else 1, -r["personen"], -r["nennungen"], r["name"].lower()))
    return ergebnis


def _todesursachen_daten(lies, ist_totgeburt):
    pfad = HOR / "sterbefaelle.csv"
    grp_pfad = WEB / "todesursachen_gruppen.csv"
    if not pfad.exists() or not grp_pfad.exists():
        return []
    gruppen = {z["Ursache"]: z["Gruppe"] for z in lies(grp_pfad)}
    daten = defaultdict(lambda: {"anzahl": 0, "jahre": Counter(), "dz": Counter(), "schreib": Counter()})
    gesehen = set()
    for s in lies(pfad):
        if s["Signatur"].startswith("KB014") or ist_totgeburt(s):
            continue
        d = s["Datum_Tod"] or s["Datum_Begraebnis"]
        j = _jahr(d)
        schluessel = (d, s["NN"].lower(), s["VN"].lower())
        if not j or schluessel in gesehen:
            continue
        gesehen.add(schluessel)
        ursache = (s.get("Todesursache") or "").strip()
        if not ursache:
            continue
        gruppe = gruppen.get(ursache)
        if not gruppe or gruppe == "Totgeburt":
            continue
        if gruppe == "Schwäche":
            gruppe = "Altersschwäche / Lebensschwäche"
        e = daten[gruppe]
        e["anzahl"] += 1
        e["jahre"][j] += 1
        e["dz"][j // 10 * 10] += 1
        e["schreib"][ursache] += 1

    ergebnis = []
    for gruppe, e in daten.items():
        spitze_dz = max(e["dz"].items(), key=lambda kv: (kv[1], -kv[0]))[0]
        spitze_j, spitze_jn = max(e["jahre"].items(), key=lambda kv: (kv[1], -kv[0]))
        ergebnis.append({
            "gruppe": gruppe,
            "anzahl": e["anzahl"],
            "von": min(e["jahre"]),
            "bis": max(e["jahre"]),
            "spitze": spitze_dz,
            "spitze_jahr": spitze_j,
            "spitze_jahr_n": spitze_jn,
            "schreibweisen": [w for w, _ in e["schreib"].most_common(10)],
        })
    ergebnis.sort(key=lambda r: (-r["anzahl"], r["gruppe"].lower()))
    return ergebnis


def _orte_daten(lies):
    pfad = WURZEL / "querverweise.csv"
    if not pfad.exists():
        return [], {"gesamt": Counter(), "ein": Counter(), "aus": Counter()}
    daten = defaultdict(lambda: {"anzahl": 0, "arten": Counter(), "herkunft": Counter(), "jahre": [], "beispiele": []})
    ausgehend = Counter()
    eingehend = Counter()
    gesamt_ort = Counter()
    for z in lies(pfad):
        ziel = (z.get("Ziel_Ort") or "").strip()
        if not ziel or ziel.lower().startswith("unbekannt"):
            continue
        qid = (z.get("Quelle_ID") or "").strip()
        kuerzel = qid.split("_")[0] if "_" in qid else ""
        herk_ort = KUERZEL_ORT.get(kuerzel, "")
        art = (z.get("Ziel_Art") or "").strip() or "Eintrag"
        j = _jahr(z.get("Ziel_Datum"))
        e = daten[ziel]
        e["anzahl"] += 1
        e["arten"][art] += 1
        if kuerzel:
            e["herkunft"][herk_ort or kuerzel] += 1
        if herk_ort in ORTE:
            gesamt_ort[herk_ort] += 1
            if ziel != herk_ort:
                ausgehend[herk_ort] += 1
        if ziel in ORTE:
            if ziel != herk_ort:
                gesamt_ort[ziel] += 1
                eingehend[ziel] += 1
        if j:
            e["jahre"].append(j)
        if len(e["beispiele"]) < 5:
            person = (z.get("Person") or "").strip()
            hinweis = (z.get("Hinweis") or "").strip()
            datum = (z.get("Ziel_Datum") or "").strip()
            if person or hinweis:
                e["beispiele"].append([qid, person, datum, hinweis[:120]])

    ergebnis = []
    for ort, e in daten.items():
        ergebnis.append({
            "ort": ort,
            "anzahl": e["anzahl"],
            "ofb": ort in ORTE,
            "von": min(e["jahre"]) if e["jahre"] else None,
            "bis": max(e["jahre"]) if e["jahre"] else None,
            "arten": dict(e["arten"].most_common(5)),
            "herkunft": dict(e["herkunft"].most_common(5)),
            "beispiele": e["beispiele"],
        })
    ergebnis.sort(key=lambda r: (-r["anzahl"], r["ort"].lower()))
    return ergebnis, {"gesamt": gesamt_ort, "ein": eingehend, "aus": ausgehend}


def _jahre_statistik(erg):
    stats = {}
    for ort, liste in erg.items():
        gesamt = Counter()
        je_jahr = defaultdict(Counter)
        for art, d, _ in liste:
            gesamt[art] += 1
            j = _jahr(d)
            if j:
                je_jahr[j][art] += 1
                je_jahr[j]["Gesamt"] += 1
        jahre = sorted(je_jahr)
        spitze_gesamt = max(je_jahr.items(), key=lambda kv: (kv[1]["Gesamt"], -kv[0])) if je_jahr else (None, Counter())
        spitze_sterb = max(
            ((j, c["Sterbefälle"]) for j, c in je_jahr.items() if c["Sterbefälle"]),
            key=lambda kv: (kv[1], -kv[0]), default=(None, 0)
        )
        spitze_tauf = max(
            ((j, c["Taufen"]) for j, c in je_jahr.items() if c["Taufen"]),
            key=lambda kv: (kv[1], -kv[0]), default=(None, 0)
        )
        stats[ort] = {
            "gesamt": sum(gesamt.values()),
            "arten": gesamt,
            "von": jahre[0] if jahre else None,
            "bis": jahre[-1] if jahre else None,
            "spitze_jahr": spitze_gesamt[0],
            "spitze_n": spitze_gesamt[1]["Gesamt"],
            "spitze_sterb_jahr": spitze_sterb[0],
            "spitze_sterb_n": spitze_sterb[1],
            "spitze_tauf_jahr": spitze_tauf[0],
            "spitze_tauf_n": spitze_tauf[1],
        }
    return stats


def _top_namen(wolke):
    je_ort = defaultdict(list)
    for z in wolke:
        je_ort[z[0]].append((z[1], int(z[2])))
    for ort in je_ort:
        je_ort[ort].sort(key=lambda x: (-x[1], x[0].lower()))
    return je_ort


def _geschichten_und_beispiele(stats, top_namen, personen_anzahl, berufe, todesursachen, orte, ausgehend, aktiv_kreis):
    orte_map = {o["ort"]: o for o in orte}
    geschichten = {}
    beispiele = {}

    # Horneburg: reichhaltigste Auswertungen (Berufe, Todesursachen, Familiennetz, Kreisverbindungen)
    s_hor = stats["Horneburg"]
    tn_hor = top_namen["Horneburg"]
    bergbau = next((b for b in berufe if b["typ"] == "feld" and b["name"] == "Bergbau"), None)
    landw = next((b for b in berufe if b["typ"] == "feld" and b["name"] == "Landwirtschaft"), None)
    top_tu = todesursachen[0] if todesursachen else None
    hor_karten = []
    if bergbau:
        vergl = f" Zum Vergleich: Landwirtschaft zählt {_fmt(landw['personen'])} Personen." if landw else ""
        hor_karten.append({
            "id": "berufswandel",
            "kategorie": "Berufe & Wandel",
            "titel": "Vom Dorfhandwerk zum Bergbau",
            "zahl": _fmt(bergbau["personen"]),
            "einheit": "Personen im Bergbau",
            "text": (f"Mit {_fmt(bergbau['nennungen'])} Nennungen ({bergbau['von']}–{bergbau['bis']}, "
                     f"Spitze in den {bergbau['spitze']}ern) ist der Bergbau das größte Berufsfeld in Horneburg.{vergl}"),
            "aktion": {"label": "Berufe ansehen", "href": "#Horneburg/auswertungen/berufe"},
            "suche": "Bergbau",
        })
    if s_hor["spitze_sterb_jahr"] and top_tu:
        hor_karten.append({
            "id": "krisenjahre",
            "kategorie": "Todesursachen",
            "titel": f"Schwere Jahre und häufigste Ursache",
            "zahl": str(s_hor["spitze_sterb_jahr"]),
            "einheit": f"{_fmt(s_hor['spitze_sterb_n'])} Sterbefälle im Spitzenjahr",
            "text": (f"In den erfassten Ursachen führt „{top_tu['gruppe']}“ mit {_fmt(top_tu['anzahl'])} Fällen "
                     f"(Höhepunkt in den {top_tu['spitze']}ern)."),
            "aktion": {"label": "Todesursachen", "href": "#Horneburg/auswertungen/todesursachen"},
            "suche": str(s_hor["spitze_sterb_jahr"]),
        })
    if tn_hor:
        top3 = ", ".join(n for n, _ in tn_hor[:3])
        hor_karten.append({
            "id": "familiennamen",
            "kategorie": "Familiennamen",
            "titel": f"Prägende Namen: {tn_hor[0][0]} an der Spitze",
            "zahl": _fmt(tn_hor[0][1]),
            "einheit": f"Nennungen für {tn_hor[0][0]}",
            "text": f"Die häufigsten Familiennamen in Horneburg sind {top3} – unter {_fmt(personen_anzahl['Horneburg'])} verknüpften Personen.",
            "aktion": {"label": f"{tn_hor[0][0]} in der Wortwolke", "href": f"#Horneburg/namen/wolke/{tn_hor[0][0]}"},
            "suche": tn_hor[0][0],
        })
    hor_karten.append({
        "id": "nachbarorte",
        "kategorie": "Über die Pfarrgrenze",
        "titel": "Verknüpft mit den Nachbarorten",
        "zahl": _fmt(len(aktiv_kreis)),
        "einheit": "ortsübergreifende Verknüpfungen",
        "text": (f"Das Kreisnetz verbindet Horneburg mit Datteln, Ahsen und Oer; zusätzlich dokumentiert "
                 f"das Projekt {_fmt(sum(o['anzahl'] for o in orte))} Querverweise in {_fmt(len(orte))} Orte."),
        "aktion": {"label": "Kreisnetz öffnen", "href": "#Kreis/netz"},
        "suche": "Waltrop",
    })
    geschichten["Horneburg"] = hor_karten
    beispiele["Horneburg"] = [
        {"label": tn_hor[0][0], "q": tn_hor[0][0], "art": "Name"} if tn_hor else {"label": "Schulte", "q": "Schulte", "art": "Name"},
        {"label": str(s_hor["spitze_sterb_jahr"] or 1870), "q": str(s_hor["spitze_sterb_jahr"] or 1870), "art": "Jahr"},
        {"label": "Bergbau", "q": "Bergbau", "art": "Beruf"},
        {"label": top_tu["gruppe"].split(",")[0] if top_tu else "Schwindsucht",
         "q": top_tu["gruppe"].split(",")[0] if top_tu else "Schwindsucht", "art": "Ursache"},
        {"label": "Waltrop", "q": "Waltrop", "art": "Ort"},
    ]

    # Datteln, Ahsen, Oer, Waltrop
    for ort in ("Datteln", "Ahsen", "Oer", "Waltrop"):
        s = stats[ort]
        tn = top_namen[ort]
        karten = []
        if s["gesamt"]:
            spitze_j = s["spitze_tauf_jahr"] or s["spitze_jahr"]
            spitze_n = s["spitze_tauf_n"] if s["spitze_tauf_jahr"] else s["spitze_n"]
            spitze_art = "Taufen" if s["spitze_tauf_jahr"] else "Einträge"
            karten.append({
                "id": "chronik",
                "kategorie": "Zeitverlauf",
                "titel": f"Überlieferung {s['von']}–{s['bis']}",
                "zahl": _fmt(s["gesamt"]),
                "einheit": "erfasste Ereignisse",
                "text": f"Das stärkste erfasste Jahr ist {spitze_j} mit {_fmt(spitze_n)} {spitze_art}.",
                "aktion": {"label": "Jahreslauf ansehen", "href": f"#{ort}/auswertungen/monate"},
                "suche": str(spitze_j) if spitze_j else "",
            })
        if tn:
            top3 = ", ".join(n for n, _ in tn[:3])
            karten.append({
                "id": "familiennamen",
                "kategorie": "Familiennamen",
                "titel": f"{tn[0][0]} ist der häufigste Name",
                "zahl": _fmt(tn[0][1]),
                "einheit": f"Nennungen für {tn[0][0]}",
                "text": f"Die drei häufigsten Familiennamen in {ort} sind {top3}.",
                "aktion": {"label": f"{tn[0][0]} in der Wortwolke", "href": f"#{ort}/namen/wolke/{tn[0][0]}"},
                "suche": tn[0][0],
            })
        if ort in personen_anzahl and personen_anzahl[ort]:
            karten.append({
                "id": "netz",
                "kategorie": "Familiennetz",
                "titel": "Verknüpfte Personen im Ort",
                "zahl": _fmt(personen_anzahl[ort]),
                "einheit": "Personen im Familiennetz",
                "text": f"Im Familiennetz von {ort} lassen sich Verwandtschaften, Vorfahren und Nachfahren direkt verfolgen.",
                "aktion": {"label": "Familiennetz öffnen", "href": f"#{ort}/netz"},
                "suche": tn[1][0] if len(tn) > 1 else (tn[0][0] if tn else ""),
            })
        else:
            karten.append({
                "id": "quellen",
                "kategorie": "Bearbeitungsstand",
                "titel": "Kirchenbücher im Aufbau",
                "zahl": _fmt(s["arten"]["Taufen"]),
                "einheit": "erfasste Taufen",
                "text": f"Die Erfassung von {ort} läuft fortlaufend; alle bisher erfassten Bände und Fortschritte stehen in den Quellen.",
                "aktion": {"label": "Quellen & Stand", "href": f"#{ort}/quellen"},
                "suche": "Quellen",
            })
        qv_gesamt_ort = ausgehend["gesamt"].get(ort, 0)
        qv_ein = ausgehend["ein"].get(ort, 0)
        qv_aus = ausgehend["aus"].get(ort, 0)
        if qv_gesamt_ort >= 10:
            intern = qv_gesamt_ort - qv_ein - qv_aus
            detail = (f"{_fmt(qv_ein)} von außerhalb nach {ort}, {_fmt(qv_aus)} in andere Orte"
                      + (f" und {_fmt(intern)} innerhalb von {ort}." if intern else "."))
            karten.append({
                "id": "querverweise",
                "kategorie": "Querverweise",
                "titel": f"Spuren zwischen {ort} und Nachbarorten",
                "zahl": _fmt(qv_gesamt_ort),
                "einheit": "Querverweise mit Ortsbezug",
                "text": detail,
                "aktion": {"label": "Kreisansicht öffnen", "href": "#Kreis"},
                "suche": ort if ort in orte_map else (orte[0]["ort"] if orte else ""),
            })
        else:
            karten.append({
                "id": "vornamen",
                "kategorie": "Vornamen-Moden",
                "titel": f"Vornamen in {ort} über die Jahrzehnte",
                "zahl": _fmt(s["arten"]["Taufen"]),
                "einheit": "ausgewertete Taufen",
                "text": f"Welche Taufnamen in {ort} von {s['von']} bis {s['bis']} beliebt waren und wie sie sich ablösten.",
                "aktion": {"label": "Vornamen ansehen", "href": f"#{ort}/namen/vornamen"},
                "suche": "Vornamen",
            })
        geschichten[ort] = karten
        beispiele[ort] = [x for x in [
            {"label": tn[0][0], "q": tn[0][0], "art": "Name"} if tn else None,
            {"label": tn[1][0], "q": tn[1][0], "art": "Name"} if len(tn) > 1 else None,
            {"label": str(s["spitze_tauf_jahr"] or s["spitze_jahr"]),
             "q": str(s["spitze_tauf_jahr"] or s["spitze_jahr"]), "art": "Jahr"} if (s["spitze_tauf_jahr"] or s["spitze_jahr"]) else None,
            {"label": ort, "q": ort, "art": "Ort"} if ort in orte_map and orte_map[ort]["anzahl"] >= 3 else {"label": "Meckinghoven", "q": "Meckinghoven", "art": "Ort"},
            {"label": "Vornamen", "q": "Vornamen", "art": "Thema"},
        ] if x]

    # Kreis Recklinghausen
    s_kr = stats["Kreis"]
    tn_kr = top_namen["Kreis"]
    gesamt_personen = sum(personen_anzahl.values())
    qv_gesamt = sum(o["anzahl"] for o in orte)
    top_ziel = next((o for o in orte if not o["ofb"]), orte[0] if orte else None)
    geschichten["Kreis"] = [
        {
            "id": "ueberblick",
            "kategorie": "Fünf Pfarreien",
            "titel": f"Gemeinsame Chronik {s_kr['von']}–{s_kr['bis']}",
            "zahl": _fmt(s_kr["gesamt"]),
            "einheit": "erfasste Ereignisse",
            "text": (f"Horneburg, Datteln, Waltrop, Ahsen und Oer zusammen: {_fmt(s_kr['arten']['Taufen'])} Taufen, "
                     f"{_fmt(s_kr['arten']['Heiraten'])} Heiraten und {_fmt(s_kr['arten']['Sterbefälle'])} Sterbefälle."),
            "aktion": {"label": "Quellenvergleich", "href": "#Kreis/quellen"},
            "suche": str(s_kr["spitze_jahr"]),
        },
        {
            "id": "kreisnetz",
            "kategorie": "Kreisnetz",
            "titel": "Ein verbundenes Familiennetz",
            "zahl": _fmt(gesamt_personen),
            "einheit": "verknüpfte Personen",
            "text": (f"Über {_fmt(len(aktiv_kreis))} bestätigte Ortsverknüpfungen wachsen die Ortsnetze von Horneburg, "
                     f"Datteln, Ahsen und Oer zusammen."),
            "aktion": {"label": "Kreisnetz öffnen", "href": "#Kreis/netz"},
            "suche": tn_kr[0][0] if tn_kr else "",
        },
        {
            "id": "familiennamen",
            "kategorie": "Kreisweite Namen",
            "titel": f"{tn_kr[0][0]} führt kreisweit" if tn_kr else "Familiennamen im Kreis",
            "zahl": _fmt(tn_kr[0][1]) if tn_kr else "0",
            "einheit": f"Nennungen für {tn_kr[0][0]}" if tn_kr else "Nennungen",
            "text": (f"Die häufigsten Familiennamen über alle fünf Orte sind "
                     f"{', '.join(n for n, _ in tn_kr[:3])}." if tn_kr else ""),
            "aktion": {"label": "Wortwolke Kreis", "href": f"#Kreis/namen/wolke/{tn_kr[0][0]}" if tn_kr else "#Kreis/namen"},
            "suche": tn_kr[0][0] if tn_kr else "",
        },
        {
            "id": "umland",
            "kategorie": "Umland & Querverweise",
            "titel": "Wege ins Münsterland und Ruhrgebiet",
            "zahl": _fmt(qv_gesamt),
            "einheit": f"Querverweise in {_fmt(len(orte))} Orte",
            "text": (f"Außerhalb der fünf OFB-Orte taucht besonders häufig {top_ziel['ort']} ({_fmt(top_ziel['anzahl'])}x) "
                     f"in Randvermerken und Heiraten auf." if top_ziel else ""),
            "aktion": {"label": "Auswertungen", "href": "#Kreis/auswertungen/berufe"},
            "suche": top_ziel["ort"] if top_ziel else "Waltrop",
        },
    ]
    beispiele["Kreis"] = [
        {"label": tn_kr[0][0], "q": tn_kr[0][0], "art": "Name"} if tn_kr else {"label": "Schulte", "q": "Schulte", "art": "Name"},
        {"label": str(s_kr["spitze_jahr"] or 1870), "q": str(s_kr["spitze_jahr"] or 1870), "art": "Jahr"},
        {"label": "Bergbau", "q": "Bergbau", "art": "Beruf"},
        {"label": top_ziel["ort"], "q": top_ziel["ort"], "art": "Ort"} if top_ziel else {"label": "Meckinghoven", "q": "Meckinghoven", "art": "Ort"},
        {"label": "Schwindsucht", "q": "Schwindsucht", "art": "Ursache"},
    ]

    return geschichten, beispiele


def bauen(ziel, *, erg, wolke, lies, hor_ofb, ist_totgeburt, ahsen_pids, aktiv_kreis):
    """Schreibt daten/entdecken.json und daten/suche_personen_<ort>.json."""
    hor_personen, hor_namen = _personen_horneburg(hor_ofb)
    dat_personen = _personen_standard(DAT / "ofb_personen.csv", lies)
    oer_personen = _personen_standard(OER / "ofb_personen.csv", lies)
    ahs_personen = _personen_ahsen(lies, ahsen_pids)

    personen_je_ort = {
        "Horneburg": hor_personen,
        "Datteln": dat_personen,
        "Ahsen": ahs_personen,
        "Oer": oer_personen,
    }
    for ort, liste in personen_je_ort.items():
        (ziel / f"suche_personen_{ort.lower()}.json").write_text(
            json.dumps(liste, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    berufe = _berufe_daten(lies, hor_namen)
    todesursachen = _todesursachen_daten(lies, ist_totgeburt)
    orte, ausgehend = _orte_daten(lies)
    stats = _jahre_statistik(erg)
    top_namen = _top_namen(wolke)
    personen_anzahl = {ort: len(liste) for ort, liste in personen_je_ort.items()}
    geschichten, beispiele = _geschichten_und_beispiele(
        stats, top_namen, personen_anzahl, berufe, todesursachen, orte, ausgehend, aktiv_kreis
    )

    daten = {
        "personen_anzahl": personen_anzahl,
        "beispiele": beispiele,
        "geschichten": geschichten,
        "berufe": berufe,
        "todesursachen": todesursachen,
        "orte": orte,
    }
    (ziel / "entdecken.json").write_text(
        json.dumps(daten, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"Entdecken: {sum(personen_anzahl.values())} Personen indexiert, "
          f"{len(berufe)} Berufe/Felder, {len(todesursachen)} Todesursachen, {len(orte)} Orte")
    return daten
