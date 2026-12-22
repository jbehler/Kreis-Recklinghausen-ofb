#!/usr/bin/env python3
"""Entscheidungsseite „Ahsen KB011 unsichere Lesungen“ (Standard: entscheidungsseite/STANDARD.md).

Liest kb011_vorschlaege.csv, schneidet die Einträge aus den lokalen Scans (ahsen/scans/KB011) und baut die Seite.
Fehlende Scans vorher laden: python3 -X utf8 erfassung/paket.py ahsen KB011 --bild N
Aufruf: python3 ahsen/kb011_paket.py <zielordner außerhalb des Repositorys>
"""
import csv, os, sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "entscheidungsseite"))
from seite import ausschnitt, bauen  # noqa: E402

BASIS = "https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/KB011/?pg="
HINWEIS = ("Unsichere Lesungen (mit ?) im Ahsener Sterbebuch KB011, 1833–1845.\n"
           "Oben die linke, darunter die rechte Buchseite des Eintrags.\n"
           "Vorschlag übernehmen = die vorgeschlagene Lesung gilt, das ? fällt weg. ? stehen lassen = Eintrag bleibt, wie er ist. "
           "Eigene Lesung = dein Text gilt.\n"
           "Taufen und Heiraten im Hinweis sind nur Vergleich. Sie sind selbst Lesungen und zeigen nicht immer dieselbe Schreibweise.")
OPT = [{"w": "J", "text": "Vorschlag übernehmen"}, {"w": "N", "text": "? stehen lassen"},
       {"w": "E", "text": "Eigene Lesung", "eingabe": True}]


def main(ziel):
    ziel = Path(ziel).resolve()
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    pakete, faelle = {}, {}
    for r in csv.DictReader(open(D / "kb011_vorschlaege.csv", encoding="utf-8-sig"), delimiter=";"):
        nr = int(r["ID"].split("-")[1])
        e = faelle.get(r["K"])
        if not e:
            scan = next((D / "scans" / "KB011").glob(f"KB011_{nr:03d}_*.jpg"))
            y0, y1 = (float(x) for x in r["Hoehe"].split())
            y0, y1 = max(0, y0 - .012), min(1, y1 + .012)
            datei = ziel / "img" / f"{r['K']}.jpg"
            teile = [ausschnitt(scan, (x0, y0, x1, y1), f"{datei}.{i}.jpg")
                     for i, (x0, x1) in enumerate([(.02, .53), (.49, .98)])]
            b = [Image.open(t).convert("RGB") for t in teile]
            neu = Image.new("RGB", (1100, b[0].height + b[1].height + 8), "white")
            neu.paste(b[0], (0, 0)); neu.paste(b[1], (0, b[0].height + 8)); neu.save(datei, "JPEG", quality=80)
            for t in teile:
                os.remove(t)
            e = faelle[r["K"]] = {
                "id": r["ID"], "k": r["K"], "titel": r["Person"], "felder": [],
                "bilder": [{"quelle": f"Matricula KB011 Bild {nr}", "datei": f"img/{r['K']}.jpg",
                            "link": f"{BASIS}{nr}", "linktext": "Original bei Matricula", "farbe": "a"}]}
            pakete.setdefault(r["Paket"], []).append(e)
        e["felder"].append({"feld": r["Feld"], "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"],
                            "werte": [{"quelle": "bisher", "text": r["Bisher"], "farbe": "a"},
                                      {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}]})
    titel = {"1": "Sterbefälle 1833–1839", "2": "Sterbefälle 1840–1845"}
    bauen({"titel": "Ahsen KB011 unsichere Lesungen", "kennung": "ahsenkb011", "hinweis": HINWEIS, "optionen": OPT,
           "lizenz": "Bilder: Bistumsarchiv Münster, Kirchenbücher Ahsen St. Marien, über Matricula (CC BY-NC-ND 4.0), "
                     "nur zur privaten Entscheidung.",
           "pakete": [{"paket": p, "titel": titel[p], "quelle": "KB011 Bild " + e[0]["id"].split("-")[1].lstrip("0")
                       + "–" + e[-1]["id"].split("-")[1].lstrip("0"), "eintraege": e} for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
