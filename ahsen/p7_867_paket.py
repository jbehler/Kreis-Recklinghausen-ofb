#!/usr/bin/env python3
"""Entscheidungsseite „Ahsen P 7 Nr. 867 unsichere Lesungen“ (Standard: entscheidungsseite/STANDARD.md).

Liest p7_867_vorschlaege.csv und schneidet die Bilder aus den lokalen Scans. Spalte Bilder: je Ausschnitt
„<Signatur> <Bild> <x0> <y0> <x1> <y1>“, mehrere mit „ + “ getrennt. Spalte Optionen (leer = Standardknöpfe): „J=Text|N=Text“.
Ohne Bilder (leere Spalte) erscheint der Fall nur mit Text. Pakete 4–9: Eine Sammelentscheidung (K = 00) gilt für das
ganze Paket, Einzelentscheidungen gehen vor.
Fehlende Scans vorher laden: python3 ahsen/bilder_laden.py KB008 61 bzw. erfassung/paket.py ahsen P7_867 --bild N
Aufruf: python3 ahsen/p7_867_paket.py <zielordner außerhalb des Repositorys>
"""
import csv, itertools, os, sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "entscheidungsseite"))
from seite import ausschnitt, bauen  # noqa: E402

MATRICULA = "https://data.matricula-online.eu/de/deutschland/muenster/ahsen-st-marien/{}/?pg={}"
DFG = ("https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2F"
       "Abt_Ostwestfalen-Lippe%2FP7%2F~008%2F00867%2Fmets.xml&tx_dlf[page]={}")
HINWEIS = ("Paket 1: unsichere Lesungen im Kirchenbuchduplikat des Landesarchivs (P 7 Nr. 867), Sterbefälle 1828–1832.\n"
           "Paket 2: Stellen in den Kirchenbüchern, an denen P 7 eine andere Lesung nahelegt oder ein ? klärt.\n"
           "Rot = Buch, um das es geht (in P 7 oft zwei Bilder, weil der Eintrag über zwei Seiten läuft). Blau = Vergleichsbuch.\n"
           "Vorschlag übernehmen = die vorgeschlagene Lesung gilt. Bisherige behalten = der Eintrag bleibt, wie er ist, auch mit ?. "
           "Eigene Lesung = dein Text gilt.\n"
           "Pakete 1 und 2 sind entschieden und übernommen. Mit dem Filter Offen oben siehst du nur die neuen Fälle.\n"
           "Paket 3: Verknüpfungen, fehlende Nr. 7/1843 und nächste Schritte.\n"
           "Pakete 4 bis 9: Familiennamen, die in mehreren Büchern falsch gelesen wurden (Hölter, Hölken, Timte, Fimbler). "
           "Ganz oben in jedem Paket kannst du alle Vorschläge auf einmal übernehmen und danach nur noch Ausnahmen anklicken.\n"
           "1831 ist eine Abschrift, die erst 1853 beglaubigt wurde. Vergleichseinträge zeigen nicht immer dieselbe Schreibweise.")
OPT = [{"w": "J", "text": "Vorschlag übernehmen"}, {"w": "N", "text": "Bisherige behalten"},
       {"w": "E", "text": "Eigene Lesung", "eingabe": True}]
TITEL = {"1": "P 7, Sterbefälle 1828–1832", "2": "Rückwirkungen auf die Kirchenbücher",
         "3": "Verknüpfungen und nächste Schritte", "4": "Hölter statt Hölker oder Kötter", "5": "Hölken statt Hölker",
         "6": "Timte statt Timbler", "7": "Fimbler statt Timbler, Taufen 1789–1812",
         "8": "Fimbler statt Timbler, Taufen 1814–1832", "9": "Fimbler, Heiraten und Sterbefälle 1793–1830"}
QUELLE = {"1": "LAV NRW OWL, P 7 Nr. 867 Bild 104–141", "2": "KB004, KB006, KB008",
          "3": "KB001, KB004, KB007, KB010, KB011, KB013, P 7 Nr. 867 Bild 277", "4": "KB003, KB004, KB005_1, KB009",
          "5": "KB003, KB004, KB005_1", "6": "KB003, KB004, KB005_1", "7": "KB003, KB004, KB005_1",
          "8": "KB003, KB004, KB005_1", "9": "KB006, KB007, KB008"}

NR = itertools.count(1)  # laufende Bildnummer ab Paket 3


def scan(sig, nr):
    ordner = D / "scans" / ("LAV_P7_00867" if sig == "P7_867" else sig)
    for r in csv.DictReader(open(ordner / "index.csv", encoding="utf-8-sig"), delimiter=";"):
        if int(r.get("pg") or r.get("Bild") or 0) == nr and (ordner / r["Datei"]).exists():
            return ordner / r["Datei"]
    sys.exit(f"Scan fehlt: {sig} Bild {nr}")


def rand(x0, y0, x1, y1, d=.012):
    return x0, max(0, y0 - d), x1, min(1, y1 + d)


def bilder(r, ziel):
    aus, farben = [], []
    if not r["Bilder"]:
        return aus
    for i, teil in enumerate(r["Bilder"].split(" + ")):
        sig, nr, *box = teil.split()
        nr, p7 = int(nr), sig == "P7_867"
        datei = f"img/{r['K']}_{i + 1}.jpg" if int(r["Paket"]) < 3 else f"img/{r['Paket']}-{next(NR)}.jpg"
        ausschnitt(scan(sig, nr), rand(*map(float, box)), ziel / datei)
        if sig not in farben:
            farben.append(sig)
        aus.append({"quelle": f"LAV NRW OWL, P 7 Nr. 867 Bild {nr}" if p7 else f"Matricula {sig} Bild {nr}", "datei": datei,
                    "link": DFG.format(nr) if p7 else MATRICULA.format(sig, nr),
                    "linktext": "im DFG-Viewer" if p7 else "Original bei Matricula", "farbe": "abc"[farben.index(sig)]})
    return aus


def main(ziel):
    ziel = Path(ziel).resolve()
    if os.path.commonpath([ziel, D.parent]) == str(D.parent):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    pakete, faelle = {}, {}
    for r in csv.DictReader(open(D / "p7_867_vorschlaege.csv", encoding="utf-8-sig"), delimiter=";"):
        s = (r["Paket"], r["K"])
        if s not in faelle:
            faelle[s] = {"id": r["ID"], "k": r["K"], "titel": r["Person"], "felder": [], "bilder": bilder(r, ziel)}
            pakete.setdefault(r["Paket"], []).append(faelle[s])
        f = {"feld": r["Feld"], "ergebnis": r["Einschaetzung"], "hinweis": r["Hinweis"],
             "werte": [{"quelle": "bisher", "text": r["Bisher"], "farbe": "a"},
                       {"quelle": "Vorschlag", "text": r["Vorschlag"], "farbe": "b"}]}
        if r["Optionen"]:
            f["optionen"] = [{"w": w, "text": t, **({"eingabe": True} if w == "E" else {})}
                             for w, t in (o.split("=", 1) for o in r["Optionen"].split("|"))]
        faelle[s]["felder"].append(f)
    bauen({"titel": "Ahsen P 7 Nr. 867 unsichere Lesungen", "kennung": "ahsenp7867", "hinweis": HINWEIS,
           "untertitel": "Pakete 1 und 2 entschieden, Pakete 3 bis 9 neu", "optionen": OPT,
           "lizenz": "Bilder: Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 7 Nr. 867 (CC BY-SA 4.0), Ausschnitte. "
                     "Bistumsarchiv Münster, Kirchenbücher Ahsen St. Marien, über Matricula (CC BY-NC-ND 4.0), "
                     "nur zur privaten Entscheidung.",
           "pakete": [{"paket": p, "titel": TITEL[p], "quelle": QUELLE[p], "eintraege": e} for p, e in pakete.items()]}, ziel)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
