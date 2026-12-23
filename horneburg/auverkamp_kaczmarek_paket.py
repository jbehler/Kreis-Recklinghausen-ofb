#!/usr/bin/env python3
"""Entscheidungsseite „Auverkamp / Kaczmarek“ (Standard: entscheidungsseite/STANDARD.md).

Liest auverkamp_kaczmarek_vorschlaege.csv, Scans und Ausschnitte wie in behler_paket.py.
Aufruf: python3 auverkamp_kaczmarek_paket.py <zielordner außerhalb des Repositorys> [<scanordner>]
"""
import os, sys, urllib.request
from pathlib import Path

from behler_paket import D, LIZENZ, OPT, bauen, box, eintraege, index, lies, schneide

HINWEIS = ("Prüfung der Familie Stephan Kaczmarek/Auverkamp × Luise Theodora Auverkamp (I05991) "
           "und ihrer Mutter Maria Agnes Maas gt. Behlert (I05709).\n"
           "A01 betrifft die Lesung Auwerkamp/Auverkamp in der Heirat 1903. "
           "A02–A07 sind fünf verstorbene Kinder (1906–1916), die noch ohne Elternfamilie im OFB stehen. "
           "A08–A09 betreffen den Sterbeeintrag der Mutter Agnes (31.12.1913).\n"
           "Oben (rot) steht die Hauptquelle (meist Standesamt), darunter (blau) der Vergleichsbeleg (Kirchenbuch).\n"
           "Ja = Vorschlag wird mit Begründung übernommen. Nein = bleibt unverändert (N wird gespeichert).\n"
           "Anders = andere ID oder eigene Lesung ins Feld schreiben. Später = offen lassen.")


def main(ziel, scans):
    ziel, scans = Path(ziel).resolve(), Path(scans)
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    E, pakete = eintraege(), {}
    for r in lies("auverkamp_kaczmarek_vorschlaege.csv"):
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
            schneide(lokal, b, ziel / datei)
            lav = ordner.startswith("LAV")
            bilder.append({"quelle": f"LAV NRW OWL, P 9/13 Nr. {ordner[-4:]}, Bild {nr} – {bid}" if lav
                           else f"Matricula {ordner} Bild {nr} ({art}) – {bid}",
                           "datei": datei, "link": zeile["DFG_Link"] if lav else zeile["Matricula_Link"],
                           "linktext": "im DFG-Viewer" if lav else "Original bei Matricula", "farbe": "abc"[i]})
        feldname = "Lesung" if r["Typ"] == "Lesung" else "Verknuepfung"
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["Quelle"], "k": r["K"], "titel": f"{r['K']}: {r['Typ']} → {r['Ziel']}", "bilder": bilder,
             "felder": [{"feld": feldname,
                         "werte": [{"quelle": "Eintrag", "text": r["Person"], "farbe": "a"},
                                   {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}],
                         "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"], "optionen": OPT[r["Optionen"]]}]})
    bauen({"titel": "Auverkamp / Kaczmarek (Horneburg)", "kennung": "auverkamp_kaczmarek", "hinweis": HINWEIS,
           "lizenz": LIZENZ, "optionen": OPT["J"],
           "pakete": [{"paket": p, "titel": "Familie Stephan Kaczmarek/Auverkamp × Luise Auverkamp (1903–1916)",
                       "quelle": "Kirchenbücher Horneburg KB006_2, KB008_1, KB009_2 und Standesamt Waltrop",
                       "eintraege": e}
                      for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).parent / "scans_cache")
