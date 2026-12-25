#!/usr/bin/env python3
"""Entscheidungsseite „Oer und Berenbrock offene Punkte“ (Standard: entscheidungsseite/STANDARD.md).

Liest oer/oer_vorschlaege.csv, holt Ausschnitt und Link jedes Eintrags (Spalte ID, dazu die Vergleichseinträge
in Spalte Vergleich) aus den CSV-Tabellen, schneidet aus den lokalen Scans aus und baut die Seite.
Fehlende Scans vorher laden, z. B.: python3 oer/bilder_laden.py KB009 76
Aufruf: python3 oer/entscheidung_paket.py <zielordner außerhalb des Repositorys>
"""
import csv
import os
import re
import sys
from pathlib import Path

from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "entscheidungsseite"))
from seite import ausschnitt, bauen  # noqa: E402

TABELLEN = ["oer/taufen_oer.csv", "oer/heiraten_oer.csv", "oer/sterbefaelle_oer.csv",
            "datteln/taufen_datteln.csv", "ahsen/heiraten_ahsen.csv"]
ORT = {"OER": "oer", "DAT": "datteln", "AHS": "ahsen"}
NAME = {"OER": "Oer", "DAT": "Datteln", "AHS": "Ahsen"}
TITEL = {"1": "Familie Uphoff gt. Berenbrock", "2": "Oer, Namen und Daten 1821–1854",
         "3": "Oer, ältere Einträge 1730–1789"}
HINWEIS = ("Rot ist der Eintrag, um den es geht, blau ein Vergleichseintrag. Bei breiten Tabellen steht die linke "
           "Buchseite über der rechten.\n"
           "Vorschlag übernehmen = der Vorschlag gilt, das ? fällt weg. So lassen = der Eintrag bleibt, wie er ist. "
           "Eigene Lesung = dein Text gilt.\n"
           "Der Vergleichseintrag ist nur ein Hinweis. Er ist selbst eine Lesung.")
OPT = [{"w": "J", "text": "Vorschlag übernehmen"}, {"w": "N", "text": "So lassen"},
       {"w": "E", "text": "Eigene Lesung", "eingabe": True}]
OPT_FAMILIE = [{"w": "J", "text": "Ja, bestätigen"}, {"w": "N", "text": "Nein"},
               {"w": "E", "text": "Anders", "eingabe": True}]


def scan(ort, sig, nr):
    ordner = R / ort / "scans" / sig
    treffer = sorted(p for p in ordner.glob("*.jpg") if re.match(rf"{re.escape(sig)}_{nr:03d}(_|\.)", p.name))
    if not treffer:
        sys.exit(f"Scan fehlt: {ort} {sig} Bild {nr}")
    return treffer[0]


def bild(eintrag, farbe, ziel):
    ort, rest = eintrag["ID"].split("_", 1)
    sig, nr = rest.rsplit("-", 2)[0], int(rest.rsplit("-", 2)[1])
    x0, y0, x1, y1 = (float(v) for v in eintrag["Ausschnitt"].split())
    y0, y1 = max(0, y0 - .012), min(1, y1 + .012)
    s, datei = scan(ORT[ort], sig, nr), ziel / "img" / f"{rest}.jpg"
    if x1 - x0 > .7:  # Tabelle über beide Buchseiten: links über rechts
        teile = [ausschnitt(s, k, f"{datei}.{i}.jpg", grau=True)
                 for i, k in enumerate([(x0, y0, .53, y1), (.47, y0, x1, y1)])]
        b = [Image.open(t).convert("RGB") for t in teile]
        neu = Image.new("RGB", (1100, b[0].height + b[1].height + 8), "white")
        neu.paste(b[0], (0, 0))
        neu.paste(b[1], (0, b[0].height + 8))
        neu.save(datei, "JPEG", quality=80)
        for t in teile:
            os.remove(t)
    else:
        ausschnitt(s, (x0, y0, x1, y1), datei, grau=True)
    lav = sig.startswith("LA")
    return {"quelle": f"{'Landesarchiv' if lav else 'Matricula'} {NAME[ort]} {sig} Bild {nr} ({rest})",
            "datei": f"img/{rest}.jpg", "link": eintrag["Link"],
            "linktext": "im DFG-Viewer" if lav else "Original bei Matricula", "farbe": farbe}


def main(ziel):
    ziel = Path(ziel).resolve()
    if os.path.commonpath([ziel, R]) == str(R):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    alle = {}
    for t in TABELLEN:
        for r in csv.DictReader(open(R / t, encoding="utf-8-sig"), delimiter=";"):
            alle[r["ID"]] = r
    pakete = {}
    for r in csv.DictReader(open(R / "oer/oer_vorschlaege.csv", encoding="utf-8-sig"), delimiter=";"):
        ids = [r["ID"]] + [i if i[:4] in ("AHS_", "DAT_") else "OER_" + i for i in r["Vergleich"].split()]
        bilder = [bild(alle[i], "a" if n == 0 else "b", ziel) for n, i in enumerate(ids)]
        feld = {"feld": r["Feld"], "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"],
                "werte": [{"quelle": "bisher", "text": r["Bisher"], "farbe": "a"},
                          {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}]}
        if r["Paket"] == "1":
            feld["optionen"] = OPT_FAMILIE
        elif r["Vorschlag"] == "?":  # kein Vorschlag möglich
            feld["werte"] = feld["werte"][:1]
            feld["optionen"] = OPT[1:]
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["ID"], "k": r["K"], "titel": r["Person"], "bilder": bilder, "felder": [feld]})
    bauen({"titel": "Oer und Berenbrock offene Punkte", "kennung": "oeroffen", "hinweis": HINWEIS, "optionen": OPT,
           "lizenz": "Bilder: Bistumsarchiv Münster, Kirchenbücher Oer St. Peter und Paul, Datteln St. Amandus und "
                     "Ahsen St. Marien, Zivilstandsregister Oer, über Matricula (CC BY-NC-ND 4.0), nur zur privaten Entscheidung. "
                     "Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 7 Nr. 873 (CC BY-SA 4.0).",
           "pakete": [{"paket": p, "titel": TITEL[p], "eintraege": e} for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
