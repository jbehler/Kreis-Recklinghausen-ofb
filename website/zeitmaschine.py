"""Jahresdaten der Horneburger Zeitmaschine."""
from collections import defaultdict
import json
import re


def ids(text):
    return re.findall(r"\(([^)]+)\)", text)


def liste(text):
    return [teil.strip() for teil in text.split(",") if teil.strip()]


def offen_nach_jahr(vorschlaege, entscheidungen, quelljahre):
    entschieden = {(z["Typ"], z["Quelle"], z["Ziel"]) for z in entscheidungen
                   if z["Entscheidung"].strip() in {"J", "N", "VERBOTEN"}}
    offen = defaultdict(set)
    for z in vorschlaege:
        schluessel = z["Typ"], z["Quelle"], z["Ziel"]
        if (z["Entscheidung"].strip() or schluessel in entschieden
                or (z["Typ"], z["Quelle"], "*") in entschieden):
            continue
        # Sowohl ID:B als auch Rollen wie T:ID:V kommen vor.
        for bezug in schluessel[1:]:
            for teil in bezug.split(":"):
                jahr = quelljahre.get(teil)
                if jahr is not None:
                    offen[jahr].add(schluessel)
    return offen


def bauen(ziel, ereignisse, berufsnennungen, *, hor, dat, lies, hor_ofb, jahreszahl, rollen_ids, netz_lebensdaten,
          eigene_jahre, horneburg_gedcom, zeitungsbelege):
    """Erzeugt einen kleinen Index und eine Datei pro Jahr."""
    personen = {p["PID"]: p for p in hor_ofb("ofb_personen.csv")}
    rollen = defaultdict(list)
    for (quelle, rolle), pid in rollen_ids(personen.values()).items():
        rollen[quelle].append(dict(id=pid, rolle=rolle))
    kinder = defaultdict(list)
    for pid, person in personen.items():
        if person["Taufe_ID"]:
            kinder[person["Taufe_ID"]].append(pid)
    for quelle, pids in kinder.items():
        if len(pids) == 1:
            rollen[quelle].append(dict(id=pids[0], rolle="Kind"))

    quellen = {
        z["ID"]: (art, z)
        for datei, art in (("taufen", "Taufe"), ("heiraten", "Heirat"),
                           ("sterbefaelle", "Tod"), ("standesamt_heiraten", "Heirat"),
                           ("standesamt_sterbefaelle", "Tod"), ("auswaertige_eintraege", ""))
        for z in lies(hor / (datei + ".csv"))
    }

    # Wie auf der Personenkarte können auch auswärtige Taufen einen Lebensbeleg liefern.
    for z in lies(dat / "taufen_datteln.csv"):
        quellen.setdefault(z["ID"], ("Taufe", z))

    def datierung(art, z):
        if art == "Heirat" and re.match(r"\s*Proklamation", z.get("Bemerkung", ""), re.I):
            return "Aufgebot", z["Datum_ISO"]
        if art == "Tod":
            tod = z.get("Datum_Tod") or z.get("Datum_Tod_ISO")
            return ("Tod", tod) if tod else ("Begräbnis", z.get("Datum_Begraebnis", ""))
        return art or z.get("Art", ""), z.get("Datum_ISO", "")

    quelljahre = {qid: jahreszahl(datierung(art, z)[1]) for qid, (art, z) in quellen.items()}
    offen = offen_nach_jahr(lies(hor / "verknuepfung_vorschlaege.csv"),
                            lies(hor / "verknuepfungen_manuell.csv"), quelljahre)
    sichtbare_ids = {z["ID"] for _, _, z in ereignisse}
    berufe = defaultdict(list)
    personberufe = defaultdict(set)
    for z in berufsnennungen:
        qid = z["Quelle"]
        feld = z["Berufsfeld"]
        wort = z["Schreibweise"]
        if wort + "?" in z["Text"]:
            wort += "?"
        berufe[qid].append(dict(rolle=z["Rolle"], text=wort, feld=feld))
        rolle = {"Vater (Taufe)": "Vater", "Verstorbene(r)": "Tod"}.get(z["Rolle"], z["Rolle"])
        for beteiligung in rollen[qid]:
            if qid in sichtbare_ids and feld and beteiligung["rolle"] == rolle:
                personberufe[beteiligung["id"], quelljahre.get(qid)].add(feld)

    erwaehnt = defaultdict(set)
    jahresereignisse = defaultdict(list)
    for _, _, z in ereignisse:
        qid = z["ID"]
        art, tag = datierung(*quellen[qid])
        jahr = jahreszahl(tag)
        if jahr is None:
            continue
        beteiligte = rollen[qid]
        for b in beteiligte:
            erwaehnt[b["id"]].add(jahr)
        paare = {"Taufe": [("Kind_Vorname", "")],
                 "Heirat": [("Br_VN", "Br_NN"), ("Braut_VN", "Braut_NN")],
                 "Aufgebot": [("Br_VN", "Br_NN"), ("Braut_VN", "Braut_NN")]}
        namen = [" ".join(filter(None, (z.get(vn), z.get(nn))))
                 for vn, nn in paare.get(art, [("VN", "NN")])]
        if art == "Taufe" and len(kinder[qid]) == 1:
            kind = personen[kinder[qid][0]]
            namen = [" ".join(filter(None, (z["Kind_Vorname"], kind["Familienname"])))]
        link = (z.get(None) or [z["Link"]])[-1]
        zeugen = [z[k] for k in ("Pate1", "Pate2", "Pate3", "Zeuge1", "Zeuge2", "Zeuge3", "Zeugen")
                  if z.get(k)]
        jahresereignisse[jahr].append(dict(
            id=qid, art=art, datum=tag, name=" / ".join(filter(None, namen)) or "Name unbekannt",
            personen=beteiligte, link=link, band=z.get("Band", ""),
            ort=("Standesamt Waltrop" if "Band" in z else
                 "Pfarrei Datteln" if "Taufe Pfarrei Datteln" in z.get("Bemerkung", "") else "Horneburg"),
            ursache=z.get("Todesursache", ""), paten=zeugen, berufe=berufe[qid]))

    lebensdaten = netz_lebensdaten()
    jahrespersonen = defaultdict(list)
    erstes, letztes = min(jahresereignisse), max(jahresereignisse)
    ged_taufen, _, _ = horneburg_gedcom(quellen)
    familien = {f["FID"]: f for f in hor_ofb("ofb_familien.csv")}
    eigene_quellen = defaultdict(set)
    for pid, person in personen.items():
        geburt = lebensdaten.get(pid, [""])[0]
        eigene = {person["Taufe_ID"], *ids(person["Heiraten"]), *liste(person["Tod_ID"])}
        for qid in filter(None, eigene):
            eigene_quellen[qid].add(pid)
        eigene.update(ged_taufen[pid])
        for fid in liste(person["Ehe_Familien"]):
            if fid in familien:
                eigene.update(ids(familien[fid]["Heirat"]))
        eigene_belege = [datierung(*quellen[qid]) for qid in sorted(eigene) if qid in quellen]
        direkt = eigene_jahre(geburt, eigene_belege)
        von, bis = (min(direkt), max(direkt)) if direkt else (None, None)
        jahre = erwaehnt[pid].copy()
        if direkt:
            jahre.update(range(von, bis + 1))
        for jahr in sorted(jahre):
            if not erstes <= jahr <= letztes:
                continue
            art = ("direkt" if jahr in direkt else
                   "spanne" if direkt and von <= jahr <= bis else "erwaehnt")
            jahrespersonen[jahr].append(dict(
                id=pid, name=f"{person['Vorname']} {person['Familienname']}".strip() or "Name unbekannt",
                nachname=person["Familienname"], geburt=geburt, art=art, von=von, bis=bis,
                berufe=sorted(personberufe[pid, jahr])))

    zeitungen = defaultdict(dict)
    for belege in zeitungsbelege(eigene_quellen).values():
        for beleg in belege:
            zeitungen[jahreszahl(beleg["datum"])][beleg["link"]] = beleg

    ordner = ziel / "zeitmaschine"
    ordner.mkdir(exist_ok=True)

    def schreiben(datei, inhalt):
        (ordner / datei).write_text(json.dumps(inhalt, ensure_ascii=False, separators=(",", ":")),
                                     encoding="utf-8")

    schreiben("index.json", dict(von=erstes, bis=letztes))
    for jahr in range(erstes, letztes + 1):
        forschung = {k: set() for k in ("kinder", "tote", "brautleute")}
        for ereignis in jahresereignisse[jahr]:
            for beteiligung in ereignis["personen"]:
                pid, rolle = beteiligung["id"], beteiligung["rolle"]
                person = personen[pid]
                if rolle == "Kind" and not person["Heiraten"] and not person["Tod_ID"]:
                    forschung["kinder"].add(pid)
                elif rolle == "Tod" and not (person["Taufe_ID"] or ged_taufen[pid]):
                    forschung["tote"].add(pid)
                elif (rolle in ("Braut", "Bräutigam") and ereignis["art"] == "Heirat"
                      and not person["Eltern_Familie"]):
                    forschung["brautleute"].add(pid)
        schreiben(f"{jahr}.json", dict(
            jahr=jahr, personen=jahrespersonen[jahr],
            ereignisse=sorted(jahresereignisse[jahr], key=lambda z: (z["datum"], z["id"])),
            zeitungen=sorted(zeitungen[jahr].values(), key=lambda z: (z["datum"], z["link"])),
            forschung={**{k: sorted(pids) for k, pids in forschung.items()}, "offen": len(offen[jahr])}))
