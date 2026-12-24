"""Erzeugt die Familiennetz-Ansicht und die Gephi- und yEd-Exporte."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import ceil, sqrt
from pathlib import Path
import random
import xml.etree.ElementTree as ET

import numpy as np


QUELLE = Path(__file__).with_name("horneburg_ofb.ged")
FARBEN = ["#005da8", "#a54812", "#187258", "#a33673", "#6348a5", "#737d88"]


def gedcom_lesen(pfad):
    datensaetze = {}
    felder = None
    for zeile in pfad.read_text(encoding="utf-8-sig").splitlines():
        teile = zeile.split(" ", 2)
        if teile[0] == "0":
            felder = None
            if len(teile) == 3 and teile[2] in {"INDI", "FAM"}:
                kennung = teile[1].strip("@")
                if kennung in datensaetze:
                    raise ValueError(f"Doppelte GEDCOM-ID {kennung}")
                felder = datensaetze[kennung] = (teile[2], defaultdict(list))
        elif felder and teile[0] == "1" and len(teile) == 3:
            felder[1][teile[1]].append(teile[2])
    return datensaetze


def graph_aufbauen(datensaetze):
    knoten = {}
    kanten = set()
    familien = defaultdict(set)
    for kennung, (typ, felder) in datensaetze.items():
        if typ == "INDI":
            name = felder.get("NAME", [kennung])[0]
            knoten[kennung] = " ".join(name.replace("/", "").split()) or kennung
    for kennung, (typ, felder) in datensaetze.items():
        if typ != "FAM":
            continue
        eltern = []
        for rolle in ("HUSB", "WIFE", "CHIL"):
            for verweis in felder[rolle]:
                person = verweis.strip("@")
                if datensaetze.get(person, ("",))[0] != "INDI":
                    raise ValueError(f"Unbekannter Personenverweis {verweis} in {kennung}")
                familien[person].add(kennung)
                if rolle == "CHIL":
                    kanten.add((kennung, person, "Kind"))
                else:
                    eltern.append(knoten[person])
                    kanten.add((person, kennung, "Elternteil/Partner"))
        knoten[kennung] = " × ".join(eltern) or kennung
    return knoten, sorted(kanten), familien


def komponenten(knoten, nachbarn):
    offen = set(knoten)
    gruppen = []
    for start in knoten:
        if start not in offen:
            continue
        gruppe = [start]
        offen.remove(start)
        for knoten_id in gruppe:
            neu = sorted(nachbarn[knoten_id] & offen)
            gruppe.extend(neu)
            offen.difference_update(neu)
        gruppen.append(gruppe)
    return sorted(gruppen, key=lambda gruppe: (-len(gruppe), gruppe[0]))


def modularitaet(teilnetz, nachbarn):
    """Lokale Modularitätsoptimierung mit anschließender Zusammenfassung."""
    gruppen = {k: [k] for k in teilnetz}
    gewichte = {k: Counter(sorted(nachbarn[k])) for k in teilnetz}
    doppelte_kantenzahl = sum(sum(n.values()) for n in gewichte.values())
    if not doppelte_kantenzahl:
        return list(gruppen.values())
    zufall = random.Random(37)
    while True:
        zuordnung = {k: k for k in gruppen}
        grad = {k: sum(n.values()) for k, n in gewichte.items()}
        volumen = grad.copy()
        reihenfolge = list(gruppen)
        bewegt = True
        while bewegt:
            bewegt = False
            zufall.shuffle(reihenfolge)
            for knoten in reihenfolge:
                alt = zuordnung[knoten]
                volumen[alt] -= grad[knoten]
                verbindungen = Counter()
                for anderer, gewicht in gewichte[knoten].items():
                    if anderer != knoten:
                        verbindungen[zuordnung[anderer]] += gewicht
                faktor = grad[knoten] / doppelte_kantenzahl
                beste = alt
                gewinn = verbindungen[alt] - volumen[alt] * faktor
                for kandidat, anzahl in verbindungen.items():
                    wert = anzahl - volumen[kandidat] * faktor
                    if wert > gewinn + 1e-10:
                        beste, gewinn = kandidat, wert
                zuordnung[knoten] = beste
                volumen[beste] += grad[knoten]
                bewegt |= beste != alt
        zusammen = defaultdict(list)
        for knoten, mitglieder in gruppen.items():
            zusammen[zuordnung[knoten]].extend(mitglieder)
        if len(zusammen) == len(gruppen):
            return list(zusammen.values())
        neue_gewichte = {k: Counter() for k in zusammen}
        for knoten, adjazenz in gewichte.items():
            for anderer, gewicht in adjazenz.items():
                neue_gewichte[zuordnung[knoten]][zuordnung[anderer]] += gewicht
        gruppen, gewichte = zusammen, neue_gewichte


def kraftlayout(anzahl, verbindungen, seed):
    if anzahl == 1:
        return np.zeros((1, 2))
    zufall = np.random.default_rng(seed)
    koordinaten = zufall.normal(size=(anzahl, 2))
    start, ende, gewichte = np.asarray(verbindungen, dtype=float).reshape(-1, 3).T
    start, ende = start.astype(int), ende.astype(int)
    for temperatur in np.linspace(0.24, 0.006, 110):
        diff = koordinaten[:, None, :] - koordinaten[None, :, :]
        quadrat = np.maximum(np.einsum("ijk,ijk->ij", diff, diff), 0.015)
        kraft = np.einsum("ijk,ij->ik", diff, 0.8 / quadrat**1.25)
        kanten_diff = diff[start, ende]
        zug = kanten_diff * (0.65 * np.sqrt(gewichte) * np.linalg.norm(kanten_diff, axis=1))[:, None]
        np.add.at(kraft, start, -zug)
        np.add.at(kraft, ende, zug)
        kraft -= koordinaten * 0.22
        norm = np.maximum(np.linalg.norm(kraft, axis=1), 1e-9)
        koordinaten += kraft * np.minimum(1, temperatur / norm)[:, None]
    return koordinaten - koordinaten.mean(axis=0)


TEILGRUPPEN_AB = 30   # Komponenten ab so vielen Knoten (Personen und Familien) erhalten Teilgruppen


def gruppenzentren(radien, verbindungen, seed):
    """Direkte Nachbarn zusammenziehen und zwischen den Gruppen Platz lassen."""
    kanten = [(a, b, w) for (a, b), w in sorted(verbindungen.items())]
    zentren = kraftlayout(len(radien), kanten, seed) * 44
    if len(radien) < 2:
        return zentren

    a, b = np.triu_indices(len(radien), 1)
    direkt = np.array([(i, j) in verbindungen for i, j in zip(a, b)])
    mindestabstand = radien[a] + radien[b] + np.where(direkt, 9, 46)

    # Beide Zentren verschieben. Am Schluss nur noch zu geringe Abstände
    # korrigieren, damit der Zug entlang der Kanten keine Lücken schließt.
    for runde in range(250):
        zug = 0.13 * max(0, 1 - runde / 100)
        delta = zentren[a] - zentren[b]
        abstand = np.linalg.norm(delta, axis=1)
        fehlt = mindestabstand - abstand
        if not zug and fehlt.max() < 0.01:
            break
        schritt = np.maximum(fehlt, 0) * 0.25 + np.minimum(fehlt, 0) * direkt * zug
        versatz = delta * (schritt / np.maximum(abstand, 1e-9))[:, None]
        np.add.at(zentren, a, versatz)
        np.add.at(zentren, b, -versatz)
    return zentren


def gruppenlayout(teil, nachbarn, seed):
    """Layout einer Komponente: Teilgruppen (Modularität) als Cluster, Cluster per Kraftlayout angeordnet."""
    gruppen = sorted(modularitaet(teil, nachbarn), key=lambda g: (-len(g), min(g)))
    gruppen_id = {k: i for i, g in enumerate(gruppen) for k in g}
    verbindungen = Counter(
        (gruppen_id[k], gruppen_id[n])
        for k in teil for n in nachbarn[k] if gruppen_id[k] < gruppen_id[n]
    )
    radien = np.array([3 * sqrt(len(g)) for g in gruppen])
    zentren = gruppenzentren(radien, verbindungen, seed)
    position = {}
    for i, gruppe in enumerate(gruppen):
        nummer = {k: j for j, k in enumerate(gruppe)}
        lokal = kraftlayout(len(gruppe), [
            (j, nummer[n], 1) for k, j in nummer.items()
            for n in sorted(nachbarn[k]) if n in nummer and j < nummer[n]
        ], i)
        radius = max(np.linalg.norm(lokal, axis=1).max(), 1)
        position.update(zip(gruppe, lokal / radius * radien[i] + zentren[i]))
    return position, gruppen


def layout(teile, nachbarn):
    # Größere Komponenten (ab TEILGRUPPEN_AB Knoten) erhalten ein eigenes Layout mit Teilgruppen und
    # stehen oben in Reihen, die größte zuerst. Kleine Komponenten folgen darunter in einem Raster.
    spalten = max(1, ceil(sqrt(len(teile) - 1) * 1.5))   # eher breit als hoch, passend zum Bildausschnitt
    raster = 40  # auch zwischen unverbundenen Kleingruppen Freiraum lassen
    breite_max = spalten * raster
    position, teilgruppe = {}, {}
    x0 = y0 = zeilenhoehe = 0
    gross = [t for t in teile if len(t) >= TEILGRUPPEN_AB] or teile[:1]
    for nr, teil in enumerate(gross):
        lokal, gruppen = gruppenlayout(teil, nachbarn, 42 if nr == 0 else 1000 + nr)
        if len(gruppen) > 1:
            erste = len(set(teilgruppe.values()))
            teilgruppe.update({k: erste + i for i, g in enumerate(gruppen) for k in g})
        xs = [x for x, _ in lokal.values()]
        ys = [y for _, y in lokal.values()]
        b, h = max(xs) - min(xs), max(ys) - min(ys)
        if x0 and x0 + b > breite_max:
            x0, y0, zeilenhoehe = 0, y0 + zeilenhoehe + 50, 0
        verschiebung = np.array([x0 - min(xs), y0 - min(ys)])
        position.update({k: np.asarray(p) + verschiebung for k, p in lokal.items()})
        x0 += b + 50
        zeilenhoehe = max(zeilenhoehe, h)
    oben = y0 + zeilenhoehe + 50
    for i, teil in enumerate(teile[len(gross):]):
        nummer = {k: j for j, k in enumerate(teil)}
        lokal = kraftlayout(len(teil), [
            (j, nummer[n], 1) for k, j in nummer.items()
            for n in sorted(nachbarn[k]) if j < nummer[n]
        ], i)
        radius = max(np.linalg.norm(lokal, axis=1).max(), 1)
        mitte = np.array([i % spalten * raster, oben + i // spalten * raster])
        position.update(zip(teil, lokal / radius * min(11, sqrt(len(teil)) * 2.2) + mitte))
    return position, teilgruppe


def gexf_schreiben(pfad, knoten, kanten, statistik):
    viz = "http://gexf.net/1.3/viz"
    ET.register_namespace("viz", viz)
    root = ET.Element("gexf", xmlns="http://gexf.net/1.3", version="1.3")
    graph = ET.SubElement(root, "graph", mode="static", defaultedgetype="directed")
    schluessel = [
        ("typ", "Knotentyp", "string"), ("komponente", "Komponente", "integer"),
        ("cluster", "Teilgruppe (Cluster) der Komponente", "integer"),
        ("nachbarfamilien", "Verbundene Familien", "integer"),
    ]
    for klasse, attribute in (("node", schluessel), ("edge", [("rolle", "Rolle", "string")])):
        element = ET.SubElement(graph, "attributes", {"class": klasse})
        for key, titel, typ in attribute:
            ET.SubElement(element, "attribute", id=key, title=titel, type=typ)
    knotenliste = ET.SubElement(graph, "nodes")
    for kennung, name in knoten.items():
        x, y, familie, komponente, cluster, anzahl = statistik[kennung]
        knoten_element = ET.SubElement(knotenliste, "node", id=kennung, label=name)
        werte = ET.SubElement(knoten_element, "attvalues")
        for (key, _, _), wert in zip(schluessel, (
            "Familie" if familie else "Person", komponente, cluster, anzahl,
        )):
            if wert is not None:
                ET.SubElement(werte, "attvalue", {"for": key, "value": str(wert)})
        ET.SubElement(knoten_element, f"{{{viz}}}position", x=str(x), y=str(-y), z="0")
        farbe = FARBEN[cluster - 1] if cluster and cluster < len(FARBEN) else FARBEN[-1]
        rgb = {k: str(int(farbe[i:i+2], 16)) for k, i in zip("rgb", (1, 3, 5))}
        ET.SubElement(knoten_element, f"{{{viz}}}color", rgb)
        ET.SubElement(knoten_element, f"{{{viz}}}size", value="5" if familie else "2")
    kantenliste = ET.SubElement(graph, "edges")
    for nummer, (a, b, rolle) in enumerate(kanten):
        kante = ET.SubElement(kantenliste, "edge", id=str(nummer), source=a, target=b)
        ET.SubElement(ET.SubElement(kante, "attvalues"), "attvalue", {"for": "rolle", "value": rolle})
    ET.ElementTree(root).write(pfad, encoding="utf-8", xml_declaration=True)


def graphml_schreiben(pfad, knoten, kanten, statistik):
    yed = "http://www.yworks.com/xml/graphml"
    ET.register_namespace("y", yed)
    root = ET.Element("graphml", xmlns="http://graphml.graphdrawing.org/xmlns")
    ET.SubElement(root, "key", {"for": "node", "id": "grafik", "yfiles.type": "nodegraphics"})
    ET.SubElement(root, "key", {"for": "edge", "id": "rolle", "attr.name": "Rolle", "attr.type": "string"})
    graph = ET.SubElement(root, "graph", id="Horneburg", edgedefault="directed")
    for kennung, name in knoten.items():
        x, y, familie, _, _, _ = statistik[kennung]
        element = ET.SubElement(graph, "node", id=kennung)
        daten = ET.SubElement(element, "data", key="grafik")
        form = ET.SubElement(daten, f"{{{yed}}}ShapeNode")
        ET.SubElement(form, f"{{{yed}}}Geometry", x=str(x * 5), y=str(y * 5),
                      width="17" if familie else "12", height="17" if familie else "12")
        ET.SubElement(form, f"{{{yed}}}Fill", color="#C45820" if familie else "#4986B6", transparent="false")
        ET.SubElement(form, f"{{{yed}}}BorderStyle", color="#293747", type="line", width="0.5")
        ET.SubElement(form, f"{{{yed}}}NodeLabel", modelName="sides", modelPosition="e").text = name
        ET.SubElement(form, f"{{{yed}}}Shape", type="diamond" if familie else "ellipse")
    for nummer, (a, b, rolle) in enumerate(kanten):
        element = ET.SubElement(graph, "edge", id=f"e{nummer}", source=a, target=b)
        ET.SubElement(element, "data", key="rolle").text = rolle
    ET.ElementTree(root).write(pfad, encoding="utf-8", xml_declaration=True)


def netz_berechnen(datensaetze):
    """Knoten, Kanten, Lage und Gruppen aus Personen (INDI) und Familien (FAM) im Aufbau von gedcom_lesen().
    Wird auch von website/bauen.py für das Ahsener Netz benutzt."""
    knoten, kanten, familien = graph_aufbauen(datensaetze)
    nachbarn = {k: set() for k in sorted(knoten)}
    for a, b, _ in kanten:
        nachbarn[a].add(b)
        nachbarn[b].add(a)
    teile = komponenten(nachbarn, nachbarn)
    position, gruppen = layout(teile, nachbarn)
    familie_id = {k for k, (typ, _) in datensaetze.items() if typ == "FAM"}
    # Auswärtige Personen/Familien (GEDCOM-Tag _AUSW, aus horneburg/auswaertige_eintraege.csv): nur Verbindung,
    # im Netz gekennzeichnet, aber nicht mitgezählt
    auswaertig = {k for k, (_, felder) in datensaetze.items() if felder.get("_AUSW")}
    familiennachbarn = {f: set() for f in familie_id}
    for haushalte in familien.values():
        for a, b in combinations(haushalte, 2):
            familiennachbarn[a].add(b)
            familiennachbarn[b].add(a)
    komponente = {k: i for i, teil in enumerate(teile, 1) for k in teil}
    statistik = {
        k: (round(float(position[k][0]), 1), round(float(position[k][1]), 1),
            k in familie_id, komponente[k], gruppen[k] + 1 if k in gruppen else None,
            len(familiennachbarn[k]) if k in familie_id else None)
        for k in knoten
    }
    nummer = {k: i for i, k in enumerate(knoten)}
    ranking = sorted(familie_id - auswaertig, key=lambda k: (-len(familiennachbarn[k]), k))
    daten = {
        "knoten": [[k, name, *statistik[k], int(k in auswaertig)] for k, name in knoten.items()],
        "kanten": [[nummer[a], nummer[b]] for a, b, _ in kanten],
        "teile": [[sum(k not in familie_id and k not in auswaertig for k in teil),
                   sum(k in familie_id and k not in auswaertig for k in teil)] for teil in teile],
        "auswaertig": [sum(k not in familie_id for k in auswaertig), sum(k in familie_id for k in auswaertig)],
        "ranking": [nummer[k] for k in ranking[:10]],
    }
    return knoten, kanten, statistik, daten


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ausgabe", type=Path, help="Zielverzeichnis")
    parser.add_argument("--quelle", type=Path, default=QUELLE, help="GEDCOM-Datei")
    argumente = parser.parse_args()
    datensaetze = gedcom_lesen(argumente.quelle)
    if not datensaetze:
        parser.error("Keine Personen oder Familien in der GEDCOM-Datei")
    knoten, kanten, statistik, daten = netz_berechnen(datensaetze)
    ausgabe = argumente.ausgabe
    ausgabe.mkdir(parents=True, exist_ok=True)
    gexf_schreiben(ausgabe / "horneburg-gephi.gexf", knoten, kanten, statistik)
    graphml_schreiben(ausgabe / "horneburg-yed.graphml", knoten, kanten, statistik)
    vorlage = Path(__file__).with_name("netzwerk_fragment.html").read_text(encoding="utf-8")
    json_daten = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    # Rohdaten auch einzeln, für die Website (website/bauen.py)
    (ausgabe / "horneburg-familiennetz.json").write_text(json_daten, encoding="utf-8")
    (ausgabe / "horneburg-familiennetz.html").write_text(
        vorlage.replace("__NETZWERKDATEN__", json_daten), encoding="utf-8"
    )
    familienzahl = sum(k[4] for k in daten["knoten"])
    cluster = len({k[6] for k in daten["knoten"] if k[6]})
    print(f"{len(knoten) - familienzahl} Personen, {familienzahl} Familien (davon auswärtig "
          f"{daten['auswaertig'][0]} Personen, {daten['auswaertig'][1]} Familien), "
          f"{len(kanten)} Kanten, {len(daten['teile'])} Komponenten, {cluster} Cluster")
    print(f"Hauptkomponente (Personen, Familien): {daten['teile'][0]}")
    for nr in daten["ranking"][:5]:
        kennung, name, *_, familien, _ = daten["knoten"][nr]
        print(kennung, name, familien)


if __name__ == "__main__":
    main()
