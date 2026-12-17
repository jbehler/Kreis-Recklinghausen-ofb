"""Erzeugt drei Auswertungen aus der Horneburger GEDCOM-Datei."""

import argparse
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import sqrt
from pathlib import Path
import random
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ORDNER = Path(__file__).resolve().parent
QUELLE = ORDNER.parents[1] / "horneburg" / "horneburg_ofb.ged"
FARBEN = ["#2360a4", "#a64b18", "#1a745f", "#a03973", "#6646a3", "#667581"]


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


def layout(teilnetz, nachbarn):
    gruppen = sorted(modularitaet(teilnetz, nachbarn), key=lambda g: (-len(g), min(g)))
    gruppen_id = {k: i for i, g in enumerate(gruppen) for k in g}
    verbindungen = Counter(
        (gruppen_id[k], gruppen_id[n])
        for k in teilnetz for n in nachbarn[k] if gruppen_id[k] < gruppen_id[n]
    )
    zentren = kraftlayout(len(gruppen), [(a, b, w) for (a, b), w in verbindungen.items()], 42)
    position = {}
    for i, gruppe in enumerate(gruppen):
        nummer = {k: j for j, k in enumerate(gruppe)}
        lokal = kraftlayout(len(gruppe), [
            (j, nummer[n], 1) for k, j in nummer.items()
            for n in sorted(nachbarn[k]) if n in nummer and j < nummer[n]
        ], i)
        radius = max(np.linalg.norm(lokal, axis=1).max(), 1)
        position.update(zip(gruppe, lokal / radius * sqrt(len(gruppe)) * 3 + zentren[i] * 44))
    return position, gruppen_id


def csv_schreiben(pfad, spalten, zeilen):
    with pfad.open("w", newline="", encoding="utf-8") as datei:
        writer = csv.writer(datei, delimiter=";", lineterminator="\n")
        writer.writerow(spalten)
        writer.writerows(zeilen)


@lru_cache
def schrift(groesse, fett=False):
    dateien = ("DejaVuSans-Bold.ttf", "segoeuib.ttf") if fett else ("DejaVuSans.ttf", "segoeui.ttf")
    for datei in dateien:
        try:
            return ImageFont.truetype(datei, groesse)
        except OSError:
            pass
    return ImageFont.load_default(size=groesse)


TEXT = "#192b3a"
SEKUNDAER = "#4d606c"
AKZENT = "#2360a4"
HINTERGRUND = "#f4f7f9"


def zahl(wert):
    return f"{wert:,}".replace(",", ".")


def grundbild(hoehe, titel, untertitel):
    bild = Image.new("RGB", (1480, hoehe), "white")
    grafik = ImageDraw.Draw(bild)
    grafik.text((56, 38), titel, fill=TEXT, font=schrift(43, True))
    grafik.text((58, 103), untertitel, fill=SEKUNDAER, font=schrift(24))
    return bild, grafik


def quelle_anzeigen(grafik, hoehe):
    grafik.text((58, hoehe - 54), "Quelle: OFB Horneburg · horneburg/horneburg_ofb.ged",
                fill=SEKUNDAER, font=schrift(19))


def knotensymbol(grafik, x, y, radius, familie, farbe):
    if familie:
        grafik.polygon([(x, y - radius), (x + radius, y), (x, y + radius), (x - radius, y)], fill=farbe)
    else:
        grafik.ellipse((x - radius, y - radius, x + radius, y + radius), fill=farbe)


def netzwerk_schreiben(ausgabe, hauptteil, kanten, nachbarn, namen, familien):
    anzahl_familien = sum(k in familien for k in hauptteil)
    position, gruppen = layout(hauptteil, nachbarn)
    koordinaten = {k: (round(float(x), 2), round(float(y), 2)) for k, (x, y) in position.items()}
    csv_schreiben(
        ausgabe / "familiennetz.csv",
        ("Zeilentyp", "ID", "Knotentyp", "Name", "Cluster", "X", "Y", "Von_ID", "Nach_ID", "Rolle"),
        [("Knoten", k, "Familie" if k in familien else "Person", namen[k], gruppen[k] + 1,
          *koordinaten[k], "", "", "") for k in sorted(hauptteil)] +
        [("Kante", "", "", "", "", "", "", a, b, rolle) for a, b, rolle in kanten],
    )
    hoehe = 1050
    untertitel = (f"{zahl(len(hauptteil) - anzahl_familien)} Personen · {zahl(anzahl_familien)} Familien · "
                  f"{zahl(len(kanten))} Beziehungen")
    bild, grafik = grundbild(hoehe, "Horneburg · Größte zusammenhängende Gruppe", untertitel)
    links, oben, rechts, unten = 56, 199, 1424, 967
    grafik.rounded_rectangle((links, oben, rechts, unten), radius=18, fill=HINTERGRUND)
    knotensymbol(grafik, 65, 160, 5, False, TEXT)
    grafik.text((81, 160), "Person", fill=TEXT, font=schrift(21), anchor="lm")
    knotensymbol(grafik, 190, 160, 7, True, TEXT)
    grafik.text((206, 160), "Familie", fill=TEXT, font=schrift(21), anchor="lm")
    grafik.text((326, 160), "Farben heben die fünf größten Cluster hervor.",
                fill=SEKUNDAER, font=schrift(21), anchor="lm")
    x_werte, y_werte = zip(*koordinaten.values())
    faktor = min((rechts - links - 94) / max(max(x_werte) - min(x_werte), 1),
                 (unten - oben - 94) / max(max(y_werte) - min(y_werte), 1))
    x_mitte = (max(x_werte) + min(x_werte)) / 2
    y_mitte = (max(y_werte) + min(y_werte)) / 2
    punkte = {
        k: ((x - x_mitte) * faktor + (links + rechts) / 2, (y - y_mitte) * faktor + (oben + unten) / 2)
        for k, (x, y) in koordinaten.items()
    }
    for a, b, _ in kanten:
        grafik.line((punkte[a], punkte[b]), fill="#a9b8c2", width=2)
    for k, (x, y) in punkte.items():
        familie = k in familien
        knotensymbol(grafik, x, y, 5 if familie else 3, familie, FARBEN[min(gruppen[k], 5)])
    quelle_anzeigen(grafik, hoehe)
    bild.save(ausgabe / "familiennetz.png", optimize=True)


def groessen_schreiben(ausgabe, teile, familien):
    personen = sum(k not in familien for teil in teile for k in teil)
    einzeln = sum(len(teil) == 1 and teil[0] not in familien for teil in teile)
    groesste = sum(k not in familien for k in teile[0]) if len(teile[0]) > 1 else 0
    daten = [
        ("Größte Komponente", groesste),
        ("Andere verbundene Gruppen", personen - einzeln - groesste),
        ("Ohne Familienkante", einzeln),
    ]
    csv_schreiben(ausgabe / "personen_nach_netzgroesse.csv", ("Kategorie", "Anzahl_Personen"), daten)
    hoehe = 532
    bild, grafik = grundbild(hoehe, "Horneburg · Personen nach Netzgröße",
                             f"{zahl(personen)} Personen · {zahl(len(teile))} getrennte Komponenten im OFB")
    for i, (name, wert) in enumerate(daten):
        y = 180 + i * 87
        grafik.text((58, y), name, fill=TEXT, font=schrift(27), anchor="lm")
        grafik.rounded_rectangle((538, y - 14, 1285, y + 14), radius=7, fill=HINTERGRUND)
        breite = round(747 * wert / personen) if personen else 0
        if breite:
            grafik.rounded_rectangle((538, y - 14, 538 + breite, y + 14), radius=min(7, breite // 2), fill=AKZENT)
        grafik.text((1422, y), zahl(wert), fill=TEXT, font=schrift(27, True), anchor="rm")
    grafik.text((58, 423), "Ohne Familienkante: Personen ohne Zuordnung zu einem Familienknoten im GEDCOM.",
                fill=SEKUNDAER, font=schrift(21))
    quelle_anzeigen(grafik, hoehe)
    bild.save(ausgabe / "personen_nach_netzgroesse.png", optimize=True)


def rangliste_schreiben(ausgabe, namen, familien, familien_pro_person, auswaertig=frozenset()):
    verbundene = {f: set() for f in familien}
    for familiensatz in familien_pro_person.values():
        for a, b in combinations(familiensatz, 2):
            verbundene[a].add(b)
            verbundene[b].add(a)
    auswahl = sorted(familien - auswaertig, key=lambda f: (-len(verbundene[f]), f))[:10]
    daten = [(i, f, namen[f], len(verbundene[f]), " ".join(sorted(verbundene[f])))
             for i, f in enumerate(auswahl, 1)]
    csv_schreiben(
        ausgabe / "familienverbindungen.csv",
        ("Position", "Familien_ID", "Familie", "Anzahl_Verbundener_Familien", "Verbundene_Familien_IDs"), daten,
    )
    hoehe = 245 + len(daten) * 81
    bild, grafik = grundbild(hoehe, "Horneburg · Die am stärksten verknüpften Familien",
                             "Zahl weiterer Familien, mit denen mindestens eine Person geteilt wird")
    maximum = max((zeile[3] for zeile in daten), default=0)
    for i, f, name, anzahl, _ in daten:
        y = 182 + (i - 1) * 81
        grafik.text((58, y), f"{i:02}", fill=SEKUNDAER, font=schrift(20, True))
        name_zeilen = textwrap.wrap(name, width=59)
        grafik.multiline_text((113, y), "\n".join(name_zeilen), fill=TEXT, font=schrift(23), spacing=2)
        grafik.text((113, y + len(name_zeilen) * 24 + 3), f, fill=SEKUNDAER, font=schrift(17))
        breite = round(435 * anzahl / maximum) if maximum else 0
        if breite:
            grafik.rounded_rectangle((891, y + 4, 891 + breite, y + 27),
                                     radius=min(5, breite // 2), fill=AKZENT)
        grafik.text((1420, y + 15), zahl(anzahl), fill=TEXT, font=schrift(27, True), anchor="rm")
        grafik.line((58, y + 73, 1422, y + 73), fill="#e1e8ec")
    quelle_anzeigen(grafik, hoehe)
    bild.save(ausgabe / "familienverbindungen.png", optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quelle", type=Path, default=QUELLE, help="GEDCOM-Datei")
    parser.add_argument("--ausgabe", type=Path, default=ORDNER, help="Zielordner für CSV- und PNG-Dateien")
    args = parser.parse_args()
    datensaetze = gedcom_lesen(args.quelle)
    namen, kanten, familien_pro_person = graph_aufbauen(datensaetze)
    if not namen:
        parser.error("Keine Personen oder Familien in der GEDCOM-Datei")
    familien = {k for k, (typ, _) in datensaetze.items() if typ == "FAM"}
    # auswärtige Personen/Familien (GEDCOM-Tag _AUSW, aus horneburg/auswaertige_eintraege.csv) verbinden nur
    # Teilbäume und zählen in keiner Auswertung
    auswaertig = {k for k, (_, felder) in datensaetze.items() if felder.get("_AUSW")}
    nachbarn = {k: set() for k in sorted(namen)}
    for a, b, _ in kanten:
        nachbarn[a].add(b)
        nachbarn[b].add(a)
    teile = komponenten(nachbarn, nachbarn)
    hauptteil = set(teile[0])
    hauptkanten = [(a, b, rolle) for a, b, rolle in kanten if a in hauptteil]
    args.ausgabe.mkdir(parents=True, exist_ok=True)
    netzwerk_schreiben(args.ausgabe, teile[0], hauptkanten, nachbarn, namen, familien)
    groessen_schreiben(args.ausgabe, teile, familien | auswaertig)
    rangliste_schreiben(args.ausgabe, namen, familien, familien_pro_person, auswaertig)


if __name__ == "__main__":
    main()
