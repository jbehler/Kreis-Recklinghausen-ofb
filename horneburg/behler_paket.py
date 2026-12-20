#!/usr/bin/env python3
"""Entscheidungsseite „Behler ohne Familienverknüpfung“ (Standard: entscheidungsseite/STANDARD.md).

Liest behler_vorschlaege.csv, lädt die nötigen Scans (Matricula bzw. Landesarchiv NRW) in einen
Zwischenordner, schneidet die Einträge aus und baut die Seite.
Aufruf: python3 behler_paket.py <zielordner außerhalb des Repositorys> [<scanordner>]
"""
import csv, json, os, re, sys, urllib.request
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "entscheidungsseite"))
from seite import ausschnitt, bauen  # noqa: E402

LIZENZ = ("Bilder: Bistumsarchiv Münster, Kirchenbücher Horneburg St. Maria Magdalena, über Matricula "
          "(CC BY-NC-ND 4.0), nur zur privaten Entscheidung. Standesamt Waltrop: Landesarchiv NRW "
          "Abt. Ostwestfalen-Lippe, P 9/13 (CC BY-SA 4.0).")
OPT = {
    "J": [{"w": "J", "text": "Ja, verknüpfen"}, {"w": "N", "text": "Nein"},
          {"w": "E", "text": "Anders", "eingabe": True}, {"w": "S", "text": "Später"}],
    "A": [{"w": "A", "text": "Ja, Kandidat A"}, {"w": "N", "text": "Nein"},
          {"w": "E", "text": "Anders", "eingabe": True}, {"w": "S", "text": "Später"}],
    "AB": [{"w": "A", "text": "Kandidat A"}, {"w": "B", "text": "Kandidat B"}, {"w": "N", "text": "Nein"},
           {"w": "E", "text": "Anders", "eingabe": True}, {"w": "S", "text": "Später"}],
}
HINWEIS = ("Behler-Personen, die im OFB bisher ohne Eltern- und Ehefamilie stehen.\n"
           "Oben (rot) der Eintrag der Person, darunter (blau, grün) der vorgeschlagene Gegeneintrag bzw. das Standesamt.\n"
           "Ja = Verknüpfung wird mit Begründung in verknuepfungen_manuell.csv übernommen. Nein = bleibt getrennt (N wird gespeichert).\n"
           "A/B = welcher Kandidat. Anders = andere Person/ID oder eigene Lesung ins Feld schreiben. Später = offen lassen.\n"
           "Behlert (Maas bzw. Berse gt. Behlert aus Lavesum, Kirchspiel Haltern) ist ein eigener Name und gehört nicht hierher.")


def lies(datei):
    return list(csv.DictReader(open(D / datei, encoding="utf-8-sig"), delimiter=";"))


KOORD = re.compile(r"^~?\d\.\d+ \d\.\d+ \d\.\d+ \d\.\d+$")


def aus(r):
    """Ausschnitt-Spalte, bei verrutschten Spalten (Semikolon im Text) das passende Feld der Zeile."""
    if KOORD.match(r.get("Ausschnitt") or ""):
        return r["Ausschnitt"]
    werte = [v for v in list(r.values()) + (r.get(None) or []) if isinstance(v, str) and KOORD.match(v)]
    return werte[-1] if werte else ""


def eintraege():
    """ID -> (Ordner unter scans/, Bildnummer, Ausschnitt, Linkspalte)"""
    e = {}
    for r in lies("sterbefaelle.csv"):
        e[r["ID"]] = (r["Signatur"], int(r["Bild"]), aus(r), "Sterbebuch")
    for r in lies("heiraten.csv"):
        e[r["ID"]] = (r["Signatur"], int(r["Bild"]), aus(r), "Heiratsbuch")
    for r in lies("taufen.csv"):
        e[r["ID"]] = (r["Signatur"], int(r["Matricula_Bild"]), aus(r), "Taufbuch")
    for r in lies("standesamt_sterbefaelle.csv"):
        e[r["ID"]] = (f"LAV_P9-13_0{r['Band']}", int(r["Bild"]), aus(r), "Standesamt Sterberegister")
    return e


def index(ordner):
    z = list(csv.DictReader(open(D / "scans" / ordner / "index.csv", encoding="utf-8-sig"), delimiter=";"))
    sp = "pg" if "pg" in z[0] else "Bild"
    return {int(r[sp]): r for r in z}


def box(text, rand=0.015):
    if not text:
        return (0, 0, 1, 1)
    v = [float(x) for x in text.replace("~", "").split()]
    return (max(0, v[0] - rand), max(0, v[1] - rand), min(1, v[2] + rand), min(1, v[3] + rand))


def schneide(quelle, b, ziel):
    """Wie ausschnitt(); sehr breite Ausschnitte (Doppelseiten) als linke und rechte Hälfte übereinander."""
    from PIL import Image
    w, h = Image.open(quelle).size
    if (b[2] - b[0]) * w < 6 * (b[3] - b[1]) * h:
        return ausschnitt(quelle, b, ziel)
    m = (b[0] + b[2]) / 2
    teile = [ausschnitt(quelle, (b[0], b[1], m + 0.02, b[3]), str(ziel) + f".{i}.jpg") if i == 0 else
             ausschnitt(quelle, (m - 0.02, b[1], b[2], b[3]), str(ziel) + f".{i}.jpg") for i in (0, 1)]
    bilder = [Image.open(t) for t in teile]
    neu = Image.new("RGB", (1100, sum(i.height for i in bilder) + 8), "white")
    neu.paste(bilder[0], (0, 0)); neu.paste(bilder[1], (0, bilder[0].height + 8))
    neu.save(ziel, "JPEG", quality=80)
    for t in teile:
        os.remove(t)


def main(ziel, scans):
    ziel, scans = Path(ziel).resolve(), Path(scans)
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    E = eintraege()
    farben = "abc"
    pakete = {}
    for r in lies("behler_vorschlaege.csv"):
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
            schneide(lokal, box(aus), ziel / datei)
            lav = ordner.startswith("LAV")
            quelle = (f"LAV NRW OWL, P 9/13 Nr. {ordner[-4:]}, Bild {nr} – {bid}" if lav
                      else f"Matricula {ordner} Bild {nr} ({art}) – {bid}")
            bilder.append({"quelle": quelle, "datei": datei,
                           "link": zeile["DFG_Link"] if lav else zeile["Matricula_Link"],
                           "linktext": "im DFG-Viewer" if lav else "Original bei Matricula",
                           "farbe": farben[min(i, 2)]})
        feld = {"feld": "Verknuepfung",
                "werte": [{"quelle": "Eintrag", "text": r["Person"], "farbe": "a"},
                          {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}],
                "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"], "optionen": OPT[r["Optionen"]]}
        pakete.setdefault(r["Paket"], []).append(
            {"id": r["Quelle"], "k": r["K"], "titel": f"{r['K']}: {r['Typ']} → {r['Ziel']}",
             "bilder": bilder, "felder": [feld]})
    daten = {"titel": "Behler ohne Familienverknüpfung", "kennung": "behlereinzel", "hinweis": HINWEIS,
             "lizenz": LIZENZ, "optionen": OPT["J"],
             "pakete": [{"paket": p, "titel": "Behler-Einzelpersonen 1767–1921",
                         "quelle": "Sterbebücher KB002_3, KB005, KB006_3, KB008_2, KB009_2 und Standesamt",
                         "eintraege": e} for p, e in pakete.items()]}
    bauen(daten, ziel)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).parent / "scans_cache")
