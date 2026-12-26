"""Gemeinsame Sicht auf die Ortsnetze. Schreibt ausschließlich in die gebaute Website."""
import json
import re
from collections import defaultdict
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
ORTE = ("Horneburg", "Datteln", "Ahsen", "Oer")


def nachfolger(pid, verlauf, vorhanden):
    gesehen = set()
    while pid not in vorhanden:
        if pid in gesehen or not verlauf.get(pid):
            raise ValueError(f"Ungeklärte oder zyklische PID-Folge bei {pid}")
        gesehen.add(pid)
        pid = verlauf[pid]
    return pid


def identitaeten(zeilen, register, verlauf, ort_von):
    """Erst alle Entscheidungen auswerten, dann auch indirekte Verbote prüfen."""
    ziel, verbote, aktiv = {}, [], []

    def ende(pid):
        while pid in ziel:
            pid = ziel[pid]
        return pid

    for z in zeilen:
        status = z["Status"]
        if status in ("", "Vorschlag"):
            continue
        if status not in ("J", "AUTO", "N", "VERBOTEN"):
            raise ValueError(f"Unbekannter Status {status}")
        paar = []
        for i in ("1", "2"):
            ort, beleg = z["Ort_" + i], z["Erwaehnung_" + i]
            pid = nachfolger(z["PID_" + i], verlauf, ort_von)
            if ort_von[pid] != ort or register[ort].get(beleg) != pid:
                raise ValueError(f"{ort} · {beleg} gehört nicht zu {pid}")
            if "[[" + beleg.split(":")[1] + "]]" not in z["Begruendung"]:
                raise ValueError(f"Quellenverweis für {beleg} fehlt")
            paar.append(pid)
        a, b = paar
        if z["Ort_1"] == z["Ort_2"]:
            raise ValueError(f"Ortsinterne Zuordnung {a} / {b} gehört ins Ortsnetz")
        if status in ("N", "VERBOTEN"):
            verbote.append((a, b))
            continue
        if ende(a) != ende(b):
            ziel[ende(b)] = ende(a)
        aktiv.append((a, b, status, z["Begruendung"]))

    for a, b in verbote:
        if ende(a) == ende(b):
            raise ValueError(f"Gesperrte Verbindung {a} / {b}")
    gruppen = defaultdict(set)
    for a, b, _, _ in aktiv:
        gruppen[ende(a)].update((a, b))
    alias = {}
    for gruppe in gruppen.values():
        if len({ort_von[p] for p in gruppe}) != len(gruppe):
            raise ValueError(f"Mehrere Personen desselben Orts in {sorted(gruppe)}")
        # Keine neue Nummer vergeben. Auch die anderen Orts-IDs bleiben suchbar.
        haupt = min(gruppe, key=lambda p: (bool(re.fullmatch(r"A\d+", p)), ORTE.index(ort_von[p])))
        alias.update({p: haupt for p in gruppe if p != haupt})
    return alias, aktiv


def lebensdaten(ids, karten, geschlecht):
    def eindeutig(werte, feld):
        werte = set(filter(None, werte))
        if len(werte) > 1:
            raise ValueError(f"Widerspruch bei {feld} für {ids}: {sorted(werte)}")
        return next(iter(werte), "")

    daten = [karten[p]["daten"] or ["", "", ""] for p in ids]
    werte = [eindeutig(spalte, feld) for spalte, feld in zip(zip(*daten), ("Geburt", "Taufe", "Tod"))]
    geb, taufe, tod = werte
    if (geb and taufe and geb > taufe) or (tod and max(geb, taufe) > tod):
        raise ValueError(f"Unvereinbare Lebensdaten für {ids}")
    return werte, eindeutig((geschlecht.get(p) for p in ids), "Geschlecht")


def familiennetz(netze, alias):
    """Kantenrichtung im Ortsnetz: Eltern → Familie → Kinder."""
    familien, paare, herkunft = {}, {}, {}
    for ort, netz in netze.items():
        knoten = netz["knoten"]
        kanten = defaultdict(lambda: ([], []))
        for a, b in netz["kanten"]:
            if knoten[a][4]:
                kanten[knoten[a][0]][1].append(knoten[b][0])
            else:
                kanten[knoten[b][0]][0].append(knoten[a][0])
        for fid, (eltern, kinder) in kanten.items():
            paar = tuple(sorted(alias.get(p, p) for p in eltern))
            kinder = {alias.get(p, p) for p in kinder}
            if len(set(paar)) != len(paar) or kinder.intersection(paar):
                raise ValueError(f"Selbstbezug bei {fid}")
            # Gleiche Elternpaare aus zwei Orten bilden eine Familie. Ein einzelner
            # bekannter Elternteil genügt nie als Schlüssel.
            neu = fid
            if len(paar) == 2:
                kandidaten = [f for f in paare.get(paar, []) if ort not in herkunft[f]]
                if len(kandidaten) == 1:
                    neu = kandidaten[0]
                else:
                    paare.setdefault(paar, []).append(fid)
            if neu == fid:
                familien[neu] = dict(eltern=paar, kinder=set(), aus=True, jahr="")
                herkunft[neu] = set()
            herkunft[neu].add(ort)
            f = familien[neu]
            f["kinder"].update(kinder)
            f["aus"] &= bool(netz["_aus"][fid])
            jahr = netz["heiraten"].get(fid, "")
            if jahr and f["jahr"] and "?" not in (jahr, f["jahr"]) and jahr != f["jahr"]:
                raise ValueError(f"Unterschiedliche Heiratsjahre bei {fid} und {neu}")
            if not f["jahr"] or f["jahr"] == "?":
                f["jahr"] = jahr
    return familien


def pruefe_eltern(familien, verbunden):
    eltern = defaultdict(set)
    for fid, f in familien.items():
        for pid in f["kinder"]:
            eltern[pid].add(fid)
    for pid in verbunden:
        if len(eltern[pid]) > 1:
            raise ValueError(f"Verschiedene Elternfamilien für {pid}: {sorted(eltern[pid])}")
        offen, gesehen = [pid], set()
        while offen:
            kind = offen.pop()
            if kind in gesehen:
                continue
            gesehen.add(kind)
            for fid in eltern[kind]:
                if pid in familien[fid]["eltern"]:
                    raise ValueError(f"Person ist eigener Vorfahr: {pid}")
                offen.extend(familien[fid]["eltern"])


def vereinigen(ids, karten, daten, ort_von, gruende):
    p = dict(name=karten[ids[0]]["name"], daten=daten, familie=[], eigene=[], weitere={},
             texte=[], quellen={}, auswaertig=all(karten[i]["auswaertig"] for i in ids),
             orte={i: ort_von[i] for i in ids})
    for i in ids:
        alt = karten[i]
        for qid, q in alt["quellen"].items():
            vorher = p["quellen"].get(qid, {})
            if vorher and (vorher["datum"], vorher["ort"]) != (q["datum"], q["ort"]):
                raise ValueError(f"Abweichende Quellenangaben zu {qid} für {ids}")
            p["quellen"][qid] = q | vorher
        p["weitere"].update(alt["weitere"])
        for feld in ("eigene", "texte", "wikitree", "akten", "zeitungen", "weitereNamen"):
            for wert in alt.get(feld, []):
                if wert not in p.setdefault(feld, []):
                    p[feld].append(wert)
        if alt["name"] != p["name"] and alt["name"] not in p.setdefault("weitereNamen", []):
            p["weitereNamen"].append(alt["name"])
    for qid in p["eigene"]:
        p["weitere"].pop(qid, None)
    p["texte"] = gruende + p["texte"]
    return p


def zuordnungen(lies):
    """Die Wortwolke und die Netze verwenden dieselben Personen-IDs."""
    register, verlauf, ort_von = {}, {}, {}
    for ort in ORTE:
        pfad = WURZEL / ort.lower()
        register[ort] = {z["Erwaehnung"]: z["PID"] for z in lies(pfad / "pid_register.csv")}
        ort_von.update(dict.fromkeys(register[ort].values(), ort))
        if (pfad / "pid_verlauf.csv").exists():
            verlauf.update({z["PID"]: z["Nachfolger"] for z in lies(pfad / "pid_verlauf.csv")})
    return identitaeten(lies(WURZEL / "kreis/verknuepfungen.csv"), register, verlauf, ort_von)


def verbundene_knoten(knoten, ausgang):
    """Nur vollständige Komponenten mit mindestens einer Person aus dem Ortsnetz."""
    gruppen = {k[5] for k in knoten if not k[4] and k[0] in ausgang}
    return {k[0] for k in knoten if k[5] in gruppen}


def bauen(ziel, namen, stamm, alias, aktiv, netznamen, netz_gruppen, netz_kurznamen):
    from netzwerk import netz_berechnen
    from ortsstammbaum import erzeugen
    netze, ort_von, geschlecht = {}, {}, {}
    for ort in ORTE:
        suffix = "" if ort == "Horneburg" else "_" + ort.lower()
        n = netze[ort] = json.loads((ziel / f"familiennetz{suffix}.json").read_text(encoding="utf-8"))
        n["_aus"] = {k[0]: k[8] for k in n["knoten"]}
        geschlecht.update(n["geschlecht"])
        for k in n["knoten"]:
            if not k[4]:
                if k[0] in ort_von:
                    raise ValueError(f"Doppelte Orts-ID {k[0]}")
                ort_von[k[0]] = ort

    gruppen, gruende = defaultdict(list), defaultdict(list)
    for a, b, status, grund in aktiv:
        if a not in ort_von or b not in ort_von:
            raise ValueError(f"Person fehlt im gebauten Netz bei {a} / {b}")
        art = "bestätigt" if status == "J" else "automatisch zugeordnet"
        text = re.sub(r"\[\[([^]]+)\]\]", r"(\1)", grund)
        gruende[alias.get(a, a)].append(f"Kreisnetz · {a} und {b} ({art}). {text}")
    for alt, neu in alias.items():
        gruppen[neu].append(alt)
    familien = familiennetz(netze, alias)
    pruefe_eltern(familien, gruppen)
    karten = {}
    for pfad in sorted((ziel / "personen").glob("*.json")):
        paket = json.loads(pfad.read_text(encoding="utf-8"))
        # Im alten Horneburger Auszug war die Registernummer statt der Position
        # auf Bild 15 angegeben. Nur die Kreisansicht übersetzt diesen Verweis.
        if pfad.stem.startswith(("I", "A0")):
            for p in paket.values():
                alt, neu = "AHS_KB019-015-03", "AHS_KB019-015-11"
                if alt in p["quellen"]:
                    if p["quellen"][alt]["datum"] != "1895-11-16":
                        raise ValueError(f"Unbekannte Belegung von {alt}")
                    p["quellen"][neu] = p["quellen"].pop(alt)
                    if alt in p["weitere"]:
                        p["weitere"][neu] = p["weitere"].pop(alt)
                    p["eigene"] = [neu if q == alt else q for q in p["eigene"]]
                    p["texte"] = [t.replace(alt, neu) for t in p["texte"]]
                    p["berichtigt"] = True
        karten.update(paket)
    neu = {}
    for pid, andere in gruppen.items():
        ids = [pid, *sorted(andere)]
        daten, geschlecht[pid] = lebensdaten(ids, karten, geschlecht)
        neu[pid] = vereinigen(ids, karten, daten, ort_von, gruende[pid])
        for grund in gruende[pid]:
            for qid in re.findall(r"\(([A-Z]+_[^() ]+)\)", grund):
                if qid not in neu[pid]["quellen"]:
                    raise ValueError(f"Fehlender Beleg {qid} für {pid}")
    karten.update(neu)
    personen = {pid: p for pid, p in karten.items() if pid not in alias}
    saetze, angehoerige, paare = {}, defaultdict(dict), []
    for pid, p in personen.items():
        felder = defaultdict(list, NAME=[p["name"]])
        if p["auswaertig"]:
            felder["_AUSW"] = ["J"]
        saetze[pid] = ("INDI", felder)
    for fid, f in familien.items():
        eltern, kinder = f["eltern"], sorted(f["kinder"])
        felder = defaultdict(list, CHIL=kinder)
        for pid in eltern:
            felder["WIFE" if geschlecht.get(pid) == "w" else "HUSB"].append(pid)
            for partner in eltern:
                if pid != partner:
                    angehoerige[pid][partner] = "Ehepartner" if f["jahr"] else "Weiterer Elternteil"
            for kind in kinder:
                angehoerige[pid][kind] = "Kind"
                angehoerige[kind][pid] = "Mutter" if geschlecht.get(pid) == "w" else "Vater"
        for kind in kinder:
            for anderes in kinder:
                if anderes != kind:
                    angehoerige[kind][anderes] = "Geschwister"
        if f["aus"]:
            felder["_AUSW"] = ["J"]
        saetze[fid] = ("FAM", felder)
        paare.append(dict(FID=fid, Mann=eltern[0] if eltern else "", Frau=eltern[1] if len(eltern) > 1 else ""))

    # Unveränderte Karten lädt der Browser weiterhin aus dem Ortsbestand.
    for pid, p in personen.items():
        if pid in neu or p.pop("berichtigt", False) or any(x["id"] in alias or x["id"] in gruppen
                                                          for x in p["familie"]):
            neu[pid] = p
            p["familie"] = [dict(id=i, name=personen[i]["name"], rolle=rolle, daten=personen[i]["daten"])
                            for i, rolle in angehoerige[pid].items()]
    daten = netz_berechnen(saetze)[3]
    for pid in gruppen:
        p = personen[pid]
        stamm[pid].update(Taufe=p["daten"][1], Tod=p["daten"][2],
                          Heiraten=",".join(p["quellen"][i]["datum"] for i in p["eigene"]
                                            if p["quellen"][i]["art"] == "Heirat"))
    daten["heiraten"] = {f: z["jahr"] for f, z in familien.items() if z["jahr"]}
    daten["lebensdaten"] = {i: p["daten"] for i, p in personen.items() if p["daten"]}
    daten["geschlecht"] = {i: geschlecht[i] for i in personen if geschlecht.get(i)}
    daten["wikitree"] = {i: p["wikitree"] for i, p in personen.items() if p.get("wikitree")}
    daten["eintraege"] = dict(alias)
    daten["lebensjahre"], daten["quellenanzahl"] = {}, {}
    for n in netze.values():
        for id_, pid in n.get("eintraege", {}).items():
            daten["eintraege"][id_] = alias.get(pid, pid)
        for pid, jahre in n["lebensjahre"].items():
            key = alias.get(pid, pid)
            bisher = daten["lebensjahre"].get(key, jahre)
            daten["lebensjahre"][key] = [min(bisher[0], jahre[0]), max(bisher[1], jahre[1])]
        daten["quellenanzahl"].update({i: q for i, q in n["quellenanzahl"].items() if i not in alias})
    for pid in gruppen:
        p = personen[pid]
        daten["quellenanzahl"][pid] = [len(p["quellen"]) + len({a["signatur"] for a in p.get("akten", [])}) + len(p.get("zeitungen", [])), len(p["weitere"])]
    daten["orte"] = {pid: personen[pid]["orte"] for pid in gruppen}
    daten["weitereNamen"] = {pid: personen[pid].get("weitereNamen", []) for pid in gruppen}
    daten["netznamen"] = netznamen["Kreis"]

    # Das reine Ortsnetz bleibt verfügbar. Für die erweiterte Ansicht nur die
    # tatsächlich verbundenen Zweige neu anordnen und eigene PDF-Tafeln bauen.
    lokal = netze["Horneburg"]
    ausgang = {alias.get(pid, pid) for pid, ort in ort_von.items() if ort == "Horneburg"}
    verbunden = verbundene_knoten(daten["knoten"], ausgang)
    erweitert = netz_berechnen({i: s for i, s in saetze.items() if i in verbunden})[3]
    for feld in ("heiraten", "lebensdaten", "geschlecht", "wikitree", "lebensjahre", "quellenanzahl",
                 "orte", "weitereNamen"):
        erweitert[feld] = {i: v for i, v in daten[feld].items() if i in verbunden}
    erweitert["eintraege"] = {k: i for k, i in daten["eintraege"].items() if i in verbunden}
    erweitert["netznamen"] = {name: sorted({alias.get(i, i) for i in ids})
                              for name, ids in netznamen["Horneburg"].items()}
    erweitert["ortsbestand"] = dict(personen=sum(t[0] for t in lokal["teile"]), haupt=lokal["teile"][0][0])
    katalog = {}
    for ort, netz in (("Kreis", daten), ("HorneburgPlus", erweitert)):
        bestand = {k[0]: stamm[k[0]] for k in netz["knoten"] if not k[4]}
        netz["gruppen"] = netz_gruppen(netz["knoten"], namen, "Kreis" if ort == "Kreis" else "Horneburg",
                                       (p for i, p in bestand.items() if not personen[i]["auswaertig"]))
        netz["kurz"] = netz_kurznamen(netz["knoten"], bestand.values(), paare)
        katalog[ort] = erzeugen(ziel.parent, ort, netz, bestand)
        netz["ortsstammbaeume"] = [g["id"] for g in katalog[ort]]
    for datei, inhalt in (("familiennetz_kreis", daten), ("familiennetz_horneburgplus", erweitert),
                          ("kreis_personen", dict(alias=alias, personen=neu))):
        (ziel / (datei + ".json")).write_text(json.dumps(inhalt, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Kreisnetz: {len(personen)} Personen einschließlich Auswärtiger, {len(familien)} Familien, "
          f"{len(gruppen)} Personen in mehreren Ortsnetzen")
    return katalog
