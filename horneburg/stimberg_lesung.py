#!/usr/bin/env python3
"""Korrekturlese-Seite für alle Einträge mit Stimberg/Steinberg-Schreibweisen (Horneburg).

Aufruf:  python3 horneburg/stimberg_lesung.py [zielordner]     (Standard ~/entscheidungen/stimberg)
Lädt die nötigen Matricula-Bilder (einzeln, mit Pause) in <ziel>/scans, schneidet die Ausschnitte
und baut <ziel>/index.html nach entscheidungsseite/STANDARD.md. Der Zielordner liegt außerhalb des
Repositorys (Bildlizenz CC BY-NC-ND). Die Seite ändert keine Daten: Jörgs Antworten werden
anschließend von Hand in taufen.csv/heiraten.csv/sterbefaelle.csv übernommen.
"""
import csv, re, sys, time, urllib.request
from pathlib import Path

HOR = Path(__file__).resolve().parent
sys.path.insert(0, str(HOR.parent / "entscheidungsseite"))
from seite import ausschnitt, bauen  # noqa: E402

RX = re.compile(r"(steinberg|steinburg|stimberg|stimmberg|stinberg|stirnberg|sternberg|sterneberg|weinberg)", re.I)
BUCH = {"taufen": ("Matricula_Bild", ["Vater_Nachname", "Mutter_Nachname", "Pate1", "Pate2", "Pate3", "Bemerkung"]),
        "heiraten": ("Bild", ["Br_NN", "Br_Eltern", "Braut_NN", "Braut_Eltern", "Zeuge1", "Zeuge2", "Zeuge3", "Bemerkung"]),
        "sterbefaelle": ("Bild", ["NN", "Eltern", "Ehepartner", "Stand_Beruf_Ort", "Bemerkung"])}
OPTIONEN = [{"w": "J", "text": "Lesung stimmt"},
            {"w": "N", "text": "Falsch gelesen → Stimberg"},
            {"w": "E", "text": "Eigene Lesung", "eingabe": True}]


def lade(ziel, sig, bild):
    idx = {int(r["pg"]): r for r in csv.DictReader(open(HOR / "scans" / sig / "index.csv", encoding="utf-8"), delimiter=";")}
    pfad = ziel / "scans" / f"{sig}_{bild:03d}.jpg"
    if not pfad.exists():
        pfad.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(idx[bild]["Bild_URL"], headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            pfad.write_bytes(r.read())
        time.sleep(2)
    return pfad, idx[bild]["Matricula_Link"]


def main():
    ziel = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "entscheidungen" / "stimberg")
    eintraege = []
    for art, (bildspalte, felder) in BUCH.items():
        for r in csv.DictReader(open(HOR / f"{art}.csv", encoding="utf-8-sig"), delimiter=";"):
            treffer = [f for f in felder if RX.search(r.get(f) or "")]
            if not treffer:
                continue
            bild = int(r[bildspalte])
            pfad, link = lade(ziel, r["Signatur"], bild)
            box = [float(v) for v in re.sub(r"[~]", "", r.get("Ausschnitt") or "").split()]
            if len(box) != 4:
                box = [0, 0, 1, 1]
            else:   # etwas Rand, damit nichts abgeschnitten wird
                box = [max(0, box[0] - .02), max(0, box[1] - .02), min(1, box[2] + .02), min(1, box[3] + .02)]
            datei = f"img/{r['ID']}.jpg"
            ausschnitt(pfad, box, ziel / datei, breite=1100, grau=True)
            wert = lambda f: (r.get(f) or "").strip()
            eintraege.append({
                "id": r["ID"], "k": r["ID"].split("_", 1)[1],
                "titel": f"{r['Datum_Quelle'][:60]} (KB-Seite {r['KB_Seite']})",
                "text": "Eintrag: " + "; ".join(f"{f}: {wert(f)}" for f in felder[:-1] if wert(f))
                        + (f" — Unsicher: {wert('Unsicher')}" if wert("Unsicher") else ""),
                "bilder": [{"quelle": f"Matricula {r['Signatur']} Bild {bild}", "datei": datei, "link": link,
                            "linktext": "Original bei Matricula", "farbe": "a"}],
                "felder": [{"feld": f, "werte": [{"quelle": "bisherige Lesung", "text": wert(f), "farbe": "a"}],
                            "ergebnis": "prüfen",
                            "hinweis": "Steht im Original Stimberg (Stimmberg, Stinberg …)?"} for f in treffer]})
    daten = {
        "titel": "Stimberg / Steinberg – Korrekturlesen Horneburg", "kennung": "stimberg",
        "hinweis": "Alle Horneburger Kirchenbuch-Einträge, in denen Stimberg, Steinberg, Weinberg u. ä. vorkommt.\n"
                   "„Lesung stimmt“ = so im Original, „Falsch gelesen → Stimberg“ = Korrektur in der CSV auf Stimberg, "
                   "„Eigene Lesung“ = deine Schreibweise eintragen. Bei Unsicherheit Kommentar schreiben.\n"
                   "Stimberg ist die Schreibweise der Familie in den Taufen 1858–1897 (KB006_1, KB007).",
        "lizenz": "Bilder: Matricula Online, Bistumsarchiv Münster (CC BY-NC-ND), nicht weitergeben.",
        "optionen": OPTIONEN,
        "pakete": [{"paket": "1", "titel": "Alle Treffer", "quelle": "Horneburg Kirchenbücher",
                    "eintraege": sorted(eintraege, key=lambda e: e["id"])}]}
    bauen(daten, ziel)


if __name__ == "__main__":
    main()
