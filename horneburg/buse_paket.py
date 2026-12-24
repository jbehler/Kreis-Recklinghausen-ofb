#!/usr/bin/env python3
"""Entscheidungsseite „Familie Buse in Horneburg“ (Standard: entscheidungsseite/STANDARD.md).

Liest buse_vorschlaege.csv, lädt die nötigen Scans (Matricula Horneburg & Ahsen sowie
Landesarchiv NRW) in einen Zwischenordner, schneidet die Einträge aus und baut die Seite.
Aufruf: python3 buse_paket.py <zielordner außerhalb des Repositorys> [<scanordner>]
"""
import csv, os, sys, urllib.request
from pathlib import Path

from behler_paket import D, OPT, aus, bauen, box, eintraege, index, lies, schneide

LIZENZ = ("Bilder: Bistumsarchiv Münster, Kirchenbücher Horneburg St. Maria Magdalena und "
          "Ahsen St. Marien, über Matricula (CC BY-NC-ND 4.0), nur zur privaten Entscheidung. "
          "Standesamt Waltrop: Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13 (CC BY-SA 4.0).")

HINWEIS = ("Zusammenführung der Familie Buse im OFB Horneburg.\n"
           "B01 ergänzt den Sterbeeintrag von Gisbertina Buse (Hauptnetz, FA0021 / F01081). "
           "B02 bis B11 führen den großen Horneburger Buse-Stamm von Bernardina (1787) über "
           "Johann Georg Joseph (Wollspinner) und Friedrich Wilhelm (Maurermeister/Dachdecker) "
           "bis zu den Söhnen Wilhelm und Johann Heinrich zusammen. "
           "B12 und B13 ordnen die drei Kindersterbefälle von Joseph Volkmann/Vockmann × Elisabeth Buse (F01526) zu.\n"
           "Oben (rot) steht der Eintrag der Person, darunter (blau, grün) der Gegeneintrag und weitere Belege.\n"
           "Ja = Verknüpfung wird mit Begründung in verknuepfungen_manuell.csv übernommen. "
           "Nein = bleibt getrennt (N wird gespeichert). "
           "Anders = andere Person/ID oder eigene Lesung ins Feld schreiben. Später = offen lassen.")

OPT_BUSE = [{"w": "J", "text": "Buse lesen"}, {"w": "N", "text": "Bese? belassen"},
            {"w": "E", "text": "Eigene Lesung", "eingabe": True}, {"w": "S", "text": "Später"}]
OPT_LESUNG = [{"w": "J", "text": "Übernehmen"}, {"w": "N", "text": "Bisherige Lesung belassen"},
              {"w": "E", "text": "Eigene Lesung", "eingabe": True}, {"w": "S", "text": "Später"}]
OPT_MUTTER = [{"w": "J", "text": "Maria lesen"}, {"w": "N", "text": "Anna belassen (Verschreibung)"},
              {"w": "E", "text": "Eigene Lesung", "eingabe": True}, {"w": "S", "text": "Später"}]


def ahsen_eintraege():
    e = {}
    with open(D.parent / "ahsen" / "taufen_ahsen.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            e[r["ID"]] = ("AHS_" + r["Signatur"], int(r["Matricula_Bild"]), aus(r), "Taufbuch Ahsen")
    return e


def index_ort(ordner):
    if ordner.startswith("AHS_"):
        z = list(csv.DictReader(
            open(D.parent / "ahsen" / "scans" / ordner[4:] / "index.csv", encoding="utf-8-sig"),
            delimiter=";"))
        sp = "pg" if "pg" in z[0] else "Bild"
        return {int(r[sp]): r for r in z}
    return index(ordner)


def zusatzfelder(k):
    if k == "B07":
        return [{
            "feld": "Lesung_NN_KB",
            "werte": [{"quelle": "bisher (KB006_3-043-05)", "text": "Gertrud Falweiher?", "farbe": "a"},
                      {"quelle": "Heirat 1843 (KB006_2-007-08)", "text": "Gertrud Scheimann gen. Jochem", "farbe": "b"}],
            "ergebnis": "abweichend",
            "hinweis": "Bitte im obersten Bild (KB006_3-043-05) prüfen, wie der Nachname von Gertrud tatsächlich lautet (ggf. eigene Lesung eintragen).",
            "optionen": OPT_LESUNG,
        }]
    if k == "B08":
        return [{
            "feld": "Lesung_Ehefrau_KB",
            "werte": [{"quelle": "bisher (KB008_2-006-03)", "text": "Gertrud Falwecher?", "farbe": "a"},
                      {"quelle": "Heirat 1843 (KB006_2-007-08)", "text": "Gertrud Scheimann gen. Jochem", "farbe": "b"}],
            "ergebnis": "abweichend",
            "hinweis": "Bitte im obersten Bild (KB008_2-006-03) prüfen, wie der Name der Ehefrau lautet (ggf. eigene Lesung eintragen).",
            "optionen": OPT_LESUNG,
        }]
    if k == "B10":
        return [{
            "feld": "Lesung_NN_KB",
            "werte": [{"quelle": "bisher (KB008_1-005-01)", "text": "Wilhelm Bese? (Vater Friedrich Bese?)", "farbe": "a"},
                      {"quelle": "Ahsen / Standesamt", "text": "Wilhelm Buse (Vater Friedrich Buse)", "farbe": "b"}],
            "ergebnis": "abweichend",
            "hinweis": "Bitte im obersten Bild (KB008_1-005-01) prüfen, ob „Buse“ statt „Bese?“ gelesen werden kann.",
            "optionen": OPT_BUSE,
        }]
    if k == "B11":
        return [
            {
                "feld": "Lesung_NN_Heirat",
                "werte": [{"quelle": "bisher (KB008_1-010-04)", "text": "Johann Heinrich Bese? (Vater Friedrich Bese?)", "farbe": "a"},
                          {"quelle": "Taufe 1868 / 1888", "text": "Johann Heinrich Buse (Vater Friedrich Buse)", "farbe": "b"}],
                "ergebnis": "abweichend",
                "hinweis": "Bitte im mittleren Bild (KB008_1-010-04) prüfen, ob „Buse“ statt „Bese?“ gelesen werden kann.",
                "optionen": OPT_BUSE,
            },
            {
                "feld": "Lesung_Mutter_VN",
                "werte": [{"quelle": "bisher (KB007-047-08)", "text": "Anna Krimpmann", "farbe": "a"},
                          {"quelle": "Heirat 14.8.1888 (KB008_1-010-04)", "text": "Maria Krimpmann", "farbe": "b"}],
                "ergebnis": "abweichend",
                "hinweis": "Bitte im obersten Bild (KB007-047-08) prüfen, ob bei der Mutter tatsächlich „Anna“ (Verschreibung des Pfarrers) oder „Maria“ steht.",
                "optionen": OPT_MUTTER,
            },
        ]
    return []


def main(ziel, scans):
    ziel, scans = Path(ziel).resolve(), Path(scans)
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    E = eintraege()
    E.update(ahsen_eintraege())
    pakete = {}
    for r in lies("buse_vorschlaege.csv"):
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
            ahs = ordner.startswith("AHS_")
            if lav:
                quelle = f"LAV NRW OWL, P 9/13 Nr. {ordner[-4:]}, Bild {nr} – {bid}"
            elif ahs:
                quelle = f"Matricula Ahsen {ordner[4:]} Bild {nr} ({art}) – {bid}"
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
        felder.extend(zusatzfelder(r["K"]))
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["Quelle"], "k": r["K"], "titel": f"{r['K']}: {r['Typ']} → {r['Ziel']}",
             "bilder": bilder, "felder": felder})
    bauen({"titel": "Familie Buse in Horneburg", "kennung": "buse", "hinweis": HINWEIS, "lizenz": LIZENZ,
           "optionen": OPT["J"],
           "pakete": [{"paket": p, "titel": "Familie Buse Zusammenführungen 1787–1888",
                       "quelle": "Kirchenbücher Horneburg KB003 bis KB008_2, Ahsen KB015 und Standesamt Waltrop",
                       "eintraege": e}
                      for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).parent / "scans_cache")
