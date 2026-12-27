#!/usr/bin/env python3
"""Entscheidungsseite „Datteln Heiraten KB025“ (Standard: entscheidungsseite/STANDARD.md).

Paket 1: Dattelner Aufgebot = Horneburger Trauung. Paket 2: Dattelner Trauung = Taufe oder Familie in Horneburg.
Paket 3: unsichere Lesungen in KB025. Liest datteln/kb025_vorschlaege.csv, lädt fehlende Scans nach (index.csv),
schneidet die Einträge aus (Funktionen aus oer/entscheidung_paket.py) und baut die Seite.
Aufruf: python3 datteln/kb025_paket.py <zielordner außerhalb des Repositorys>
"""
import csv
import os
import sys
import time
import urllib.request
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "oer"))
import entscheidung_paket as basis  # noqa: E402  (oer/entscheidung_paket.py)
from entscheidung_paket import bauen, bild  # noqa: E402

basis.ORT["HOR"], basis.NAME["HOR"] = "horneburg", "Horneburg"
TABELLEN = ["datteln/heiraten_datteln.csv", "datteln/taufen_datteln.csv", "horneburg/heiraten.csv", "horneburg/taufen.csv"]
TITEL = {"1": "Aufgebot in Datteln, Trauung in Horneburg", "2": "Trauung in Datteln, Taufe oder Familie in Horneburg",
         "3": "Unsichere Lesungen in KB025"}
HINWEIS = ("Rot ist der Eintrag aus dem Dattelner Heiratsbuch KB025, blau der Vergleichseintrag. Die linke Buchseite steht "
           "über der rechten.\n"
           "Paket 1 und 2: Ja = ich verknüpfe die Personen. Nein = es bleibt getrennt. Später = bleibt offen.\n"
           "Paket 3: Vorschlag übernehmen = der Vorschlag gilt, das ? fällt weg. So lassen = der Eintrag bleibt, wie er ist. "
           "Eigene Lesung = dein Text gilt.\n"
           "Der errechnete Geburtstag ergibt sich aus dem Alter im Dattelner Eintrag.")
LESUNG = [{"w": "J", "text": "Vorschlag übernehmen"}, {"w": "N", "text": "So lassen"},
          {"w": "E", "text": "Eigene Lesung", "eingabe": True}]
VERKNUEPFUNG = [{"w": "J", "text": "Ja, verknüpfen"}, {"w": "N", "text": "Nein"}, {"w": "S", "text": "Später"},
                {"w": "E", "text": "Anders", "eingabe": True}]


def lies(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def laden(eintrag):
    """Lädt den Scan eines Eintrags, falls er lokal fehlt."""
    ort, rest = eintrag["ID"].split("_", 1)
    sig, nr = rest.rsplit("-", 2)[:2]
    ordner = R / basis.ORT[ort] / "scans" / sig
    z = next(z for z in lies(ordner / "index.csv") if int(z["pg"]) == int(nr))
    ziel = ordner / z["Datei"]
    if ziel.exists() and ziel.stat().st_size > 1000:
        return
    anfrage = urllib.request.Request(z["Bild_URL"], headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
    daten = urllib.request.urlopen(anfrage, timeout=60).read()
    if daten[:2] != b"\xff\xd8":
        sys.exit(f"Kein Bild: {z['Bild_URL']}")
    ziel.write_bytes(daten)
    time.sleep(.4)


def main(ziel):
    ziel = Path(ziel).resolve()
    if os.path.commonpath([ziel, R]) == str(R):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    alle = {r["ID"]: r for t in TABELLEN for r in lies(R / t)}
    auswaertig = {r["ID"]: r for r in lies(R / "horneburg/auswaertige_eintraege.csv") if r["ID"] not in alle}
    pakete = {}
    for r in lies(R / "datteln/kb025_vorschlaege.csv"):
        bilder = []
        for n, i in enumerate([r["ID"], *r["Vergleich"].split()]):
            if i in auswaertig:  # Buch nicht im Projekt erfasst, nur Link
                a = auswaertig[i]
                bilder.append({"quelle": f"Matricula {a['Ort']} {a['Signatur']} Bild {a['Bild']}, Eintrag {a['Nr']} auf dem Bild",
                               "link": a["Link"], "linktext": "Original bei Matricula", "farbe": "b"})
                continue
            e = {**alle[i], "Ausschnitt": alle[i]["Ausschnitt"].replace("~", "")}
            laden(e)
            bilder.append(bild(e, "a" if n == 0 else "b", ziel))
        lesung = r["Typ"] == "Lesung"
        feld = {"feld": r["Feld"], "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"],
                "optionen": LESUNG if lesung else VERKNUEPFUNG,
                "werte": [{"quelle": "bisher", "text": r["Bisher"], "farbe": "a"},
                          {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}]}
        if r["Vorschlag"] == "?":  # kein Vorschlag möglich
            feld["werte"] = feld["werte"][:1]
            feld["optionen"] = LESUNG[1:]
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["ID"], "k": r["K"], "titel": r["Person"], "bilder": bilder, "felder": [feld]})
    bauen({"titel": "Datteln Heiraten KB025", "kennung": "dattelnkb025", "hinweis": HINWEIS, "optionen": LESUNG,
           "lizenz": "Bilder: Bistumsarchiv Münster, Kirchenbücher Datteln St. Amandus und Horneburg St. Maria Magdalena, "
                     "über Matricula (CC BY-NC-ND 4.0), nur zur privaten Entscheidung.",
           "pakete": [{"paket": p, "titel": TITEL[p], "eintraege": e} for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
