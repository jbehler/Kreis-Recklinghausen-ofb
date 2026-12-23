#!/usr/bin/env python3
"""Entscheidungsseite „Bergforth genannt Küper“ (Standard: entscheidungsseite/STANDARD.md).

Liest bergforth_vorschlaege.csv, Scans und Ausschnitte wie in behler_paket.py.
Aufruf: python3 bergforth_paket.py <zielordner außerhalb des Repositorys> [<scanordner>]
"""
import os, sys, urllib.request
from pathlib import Path

from behler_paket import D, LIZENZ, OPT, bauen, box, eintraege, index, lies, schneide

HINWEIS = ("Franz Bergforth genannt Küper steht im OFB unter fünf PIDs (Fälle K01 bis K04). "
           "K05 bis K09 sind Sterbefälle seiner Nachkommen, die bisher lose stehen.\n"
           "Oben (rot) der Eintrag der Person, darunter (blau, grün) der Gegeneintrag und weitere Belege. "
           "Die Reihenfolge steht im Hinweis.\n"
           "Ja = Verknüpfung wird mit Begründung in verknuepfungen_manuell.csv übernommen. "
           "Nein = bleibt getrennt (N wird gespeichert).\n"
           "Anders = andere Person/ID oder eigene Lesung ins Feld schreiben. Später = offen lassen.")

GANZE_BREITE = {"STA_S_1899-132"}  # Text der Totgeburt steht am Rand neben dem Formular


def main(ziel, scans):
    ziel, scans = Path(ziel).resolve(), Path(scans)
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    E, pakete = eintraege(), {}
    for r in lies("bergforth_vorschlaege.csv"):
        bilder = []
        for i, bid in enumerate(r["Bilder"].split(",")):
            ordner, nr, aus, art = E[bid]
            zeile = index(ordner)[nr]
            lokal = scans / ordner / f"{nr:03d}.jpg"
            if not lokal.exists():
                lokal.parent.mkdir(parents=True, exist_ok=True)
                req = urllib.request.Request(zeile["Bild_URL"], headers={"User-Agent": "ofb-entscheidungsseite"})
                lokal.write_bytes(urllib.request.urlopen(req, timeout=120).read())
            datei = f"img/{r['K']}_{i}.jpg"
            b = box(aus, 0.025)
            if bid in GANZE_BREITE:
                b = (0, b[1], 1, b[3])
            schneide(lokal, b, ziel / datei)
            lav = ordner.startswith("LAV")
            bilder.append({"quelle": f"LAV NRW OWL, P 9/13 Nr. {ordner[-4:]}, Bild {nr} – {bid}" if lav
                           else f"Matricula {ordner} Bild {nr} ({art}) – {bid}",
                           "datei": datei, "link": zeile["DFG_Link"] if lav else zeile["Matricula_Link"],
                           "linktext": "im DFG-Viewer" if lav else "Original bei Matricula", "farbe": "abc"[i]})
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["Quelle"], "k": r["K"], "titel": f"{r['K']}: {r['Typ']} → {r['Ziel']}", "bilder": bilder,
             "felder": [{"feld": "Verknuepfung",
                         "werte": [{"quelle": "Eintrag", "text": r["Person"], "farbe": "a"},
                                   {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}],
                         "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"], "optionen": OPT[r["Optionen"]]}]})
    bauen({"titel": "Bergforth genannt Küper", "kennung": "bergforth", "hinweis": HINWEIS, "lizenz": LIZENZ,
           "optionen": OPT["J"],
           "pakete": [{"paket": p, "titel": "Bergforth genannt Küper 1827–1923",
                       "quelle": "Kirchenbücher Horneburg KB003 bis KB009_2 und Standesamt Waltrop", "eintraege": e}
                      for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).parent / "scans_cache")
