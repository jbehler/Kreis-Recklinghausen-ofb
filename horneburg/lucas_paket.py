#!/usr/bin/env python3
"""Entscheidungsseite „Lucas / Lukas in Horneburg“ (Standard: entscheidungsseite/STANDARD.md).

Liest lucas_vorschlaege.csv, lädt die nötigen Scans (Matricula Horneburg & Datteln sowie
Landesarchiv NRW) in einen Zwischenordner, schneidet die Einträge aus und baut die Seite.
Aufruf: python3 lucas_paket.py <zielordner außerhalb des Repositorys> [<scanordner>]
"""
import csv, os, sys, urllib.request
from pathlib import Path

from behler_paket import D, OPT, aus, bauen, box, eintraege, index, lies, schneide

LIZENZ = ("Bilder: Bistumsarchiv Münster, Kirchenbücher Horneburg St. Maria Magdalena und "
          "Datteln St. Amandus, über Matricula (CC BY-NC-ND 4.0), nur zur privaten Entscheidung. "
          "Standesamt Waltrop: Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13 (CC BY-SA 4.0).")

HINWEIS = ("Zusammenführung der Lucas/Lukas-Familien und -Personen im OFB Horneburg.\n"
           "L01 bis L07 betreffen die Familie Wilhelm Lucas × Auguste Großhonnacke (F01688), "
           "L08 die Familie Johannes (Ferdinand) Luckas × Anna Maria Albert (F01593). "
           "L09 bis L11 sind unsichere bzw. konfliktbehaftete Fälle (bei L11 wird empfohlen, "
           "den unpassenden Auto-Vorschlag mit Nein abzuweisen).\n"
           "Oben (rot) steht der Eintrag der Person, darunter (blau, grün) der Gegeneintrag und weitere Belege.\n"
           "Ja = Verknüpfung wird mit Begründung in verknuepfungen_manuell.csv übernommen. "
           "Nein = bleibt getrennt (N wird gespeichert). "
           "Anders = andere Person/ID oder eigene Lesung ins Feld schreiben. Später = offen lassen.")

OPT_LESUNG = [{"w": "J", "text": "Bernard lesen"}, {"w": "N", "text": "Leonard belassen"},
              {"w": "E", "text": "Eigene Lesung", "eingabe": True}, {"w": "S", "text": "Später"}]


def datteln_eintraege():
    e = {}
    with open(D.parent / "datteln" / "taufen_datteln.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            e[r["ID"]] = ("DAT_" + r["Signatur"], int(r["Matricula_Bild"]), aus(r), "Taufbuch Datteln")
    return e


def index_ort(ordner):
    if ordner.startswith("DAT_"):
        z = list(csv.DictReader(
            open(D.parent / "datteln" / "scans" / ordner[4:] / "index.csv", encoding="utf-8-sig"),
            delimiter=";"))
        sp = "pg" if "pg" in z[0] else "Bild"
        return {int(r[sp]): r for r in z}
    return index(ordner)


def main(ziel, scans):
    ziel, scans = Path(ziel).resolve(), Path(scans)
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    E = eintraege()
    E.update(datteln_eintraege())
    pakete = {}
    for r in lies("lucas_vorschlaege.csv"):
        bilder = []
        for i, bid in enumerate(r["Bilder"].split(",")):
            ordner, nr, ausschn, art = E[bid]
            zeile = index_ort(ordner)[nr]
            lokal = scans / ordner / f"{nr:03d}.jpg"
            if not lokal.exists():
                lokal.parent.mkdir(parents=True, exist_ok=True)
                req = urllib.request.Request(zeile["Bild_URL"], headers={"User-Agent": "ofb-entscheidungsseite"})
                lokal.write_bytes(urllib.request.urlopen(req, timeout=120).read())
            datei = f"img/{r['K']}_{i}.jpg"
            schneide(lokal, box(ausschn, 0.025), ziel / datei)
            lav = ordner.startswith("LAV")
            dat = ordner.startswith("DAT_")
            if lav:
                quelle = f"LAV NRW OWL, P 9/13 Nr. {ordner[-4:]}, Bild {nr} – {bid}"
            elif dat:
                quelle = f"Matricula Datteln {ordner[4:]} Bild {nr} ({art}) – {bid}"
            else:
                quelle = f"Matricula {ordner} Bild {nr} ({art}) – {bid}"
            bilder.append({"quelle": quelle, "datei": datei,
                           "link": zeile["DFG_Link"] if lav else zeile["Matricula_Link"],
                           "linktext": "im DFG-Viewer" if lav else "Original bei Matricula",
                           "farbe": "abc"[min(i, 2)]})
        felder = [{"feld": "Verknuepfung",
                   "werte": [{"quelle": "Eintrag", "text": r["Person"], "farbe": "a"},
                             {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}],
                   "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"], "optionen": OPT[r["Optionen"]]}]
        if r["K"] == "L05":
            felder.append({
                "feld": "Lesung_VN_KB",
                "werte": [{"quelle": "bisher (KB008_2)", "text": "Leonard", "farbe": "a"},
                          {"quelle": "Standesamt / Taufe", "text": "Bernard", "farbe": "b"}],
                "ergebnis": "abweichend",
                "hinweis": "Bitte im obersten Bild (KB008_2-056-13) prüfen, ob der Anfangsbuchstabe tatsächlich L (Leonard) oder B (Bernard) ist.",
                "optionen": OPT_LESUNG,
            })
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["Quelle"], "k": r["K"], "titel": f"{r['K']}: {r['Typ']} → {r['Ziel']}",
             "bilder": bilder, "felder": felder})
    bauen({"titel": "Lucas / Lukas in Horneburg", "kennung": "lucas", "hinweis": HINWEIS, "lizenz": LIZENZ,
           "optionen": OPT["J"],
           "pakete": [{"paket": p, "titel": "Lucas / Lukas Zusammenführungen 1859–1923",
                       "quelle": "Kirchenbücher Horneburg KB006_1 bis KB009_2, Datteln KB024/KB028 und Standesamt Waltrop",
                       "eintraege": e}
                      for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).parent / "scans_cache")
