#!/usr/bin/env python3
"""Entscheidungsseite „Schulte / Schenke (1684–1722) ans Hauptnetz“ (Standard: entscheidungsseite/STANDARD.md).

Liest schulte_schenke_vorschlaege.csv, lädt die nötigen Matricula-Scans in einen Zwischenordner,
schneidet die Einträge aus und baut die Entscheidungsseite.
Aufruf: python3 schulte_schenke_paket.py <zielordner außerhalb des Repositorys> [<scanordner>]
"""
import os, sys, urllib.request
from pathlib import Path

from behler_paket import D, OPT, bauen, box, eintraege, index, lies, schneide

LIZENZ = ("Bilder: Bistumsarchiv Münster, Kirchenbücher Horneburg St. Maria Magdalena "
          "(KB001_1, KB001_2, KB002_1, KB002_2), über Matricula (CC BY-NC-ND 4.0), "
          "nur zur privaten Entscheidung.")

HINWEIS = ("Verbindung der 7-Personen-Gruppe Schulte/Schenke (1684–1722) mit dem Horneburger Hauptnetz (1.758 Personen).\n"
           "S01 bis S03 prüfen Weg 1 über die Schencke-Vätergeneration (Anton Schencke × Plankerman und Theodorus Schencke als Brüder, Söhne des Vincent Schenck → Anna Margaretha Schencke I00758 im Hauptnetz).\n"
           "S04 prüft Weg 2 über die Tochter Maria Catharina Margaretha Schulte (* 1717) → Maria Catharina Schülte (⚭ 1747 Behler, I02519 im Hauptnetz).\n"
           "S05 und S06 prüfen Weg 3 über Jodocus Schulte (* 1709 → ⚭ 1736 Elisabeth Hölken, I02244 im Hauptnetz), der zugleich S04 stützt.\n"
           "Oben (rot) steht der Haupteintrag, darunter (blau, grün) die Vergleichseinträge bzw. Belege.\n"
           "Ja = Verknüpfung wird mit Begründung in verknuepfungen_manuell.csv übernommen. "
           "Nein = bleibt getrennt (N wird gespeichert). "
           "A/B = welcher Kandidat. Anders = andere Person/ID oder eigene Lesung. Später = offen lassen.")


def main(ziel, scans):
    ziel, scans = Path(ziel).resolve(), Path(scans)
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    E, pakete = eintraege(), {}
    for r in lies("schulte_schenke_vorschlaege.csv"):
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
            rand = 0.04 if aus.startswith("~") else 0.025
            schneide(lokal, box(aus, rand), ziel / datei)
            bilder.append({
                "quelle": f"Matricula {ordner} Bild {nr} ({art}) – {bid}",
                "datei": datei,
                "link": zeile["Matricula_Link"],
                "linktext": "Original bei Matricula",
                "farbe": "abc"[min(i, 2)],
            })
        pakete.setdefault(r["Paket"], []).append({
            "id": r["Quelle"],
            "k": r["K"],
            "titel": f"{r['K']}: {r['Typ']} → {r['Ziel']}",
            "bilder": bilder,
            "felder": [{
                "feld": "Verknuepfung",
                "werte": [
                    {"quelle": "Eintrag", "text": r["Person"], "farbe": "a"},
                    {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"},
                ],
                "ergebnis": r["Einschaetzung"],
                "hinweis": r["Hinweis"],
                "optionen": OPT[r["Optionen"]],
            }],
        })
    bauen({
        "titel": "Schulte / Schenke (1684–1722) ans Hauptnetz",
        "kennung": "schulte_schenke",
        "hinweis": HINWEIS,
        "lizenz": LIZENZ,
        "optionen": OPT["J"],
        "pakete": [{
            "paket": p,
            "titel": "Schencke-Vätergeneration (S01–S03), Maria Catharina Schulte (S04), Jodocus Schulte (S05–S06)",
            "quelle": "Kirchenbücher Horneburg KB001_1, KB001_2, KB002_1 und KB002_2 (1652–1747)",
            "eintraege": e,
        } for p, e in pakete.items()],
    }, ziel)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).parent / "scans_cache")
