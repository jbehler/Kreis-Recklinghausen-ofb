#!/usr/bin/env python3
"""Gegenlesung Einwohnerbuch 1939: Straßenverzeichnis gegen alphabetisches Einwohnerverzeichnis.

Liest einwohnerbuch_1939.csv (Straßenverzeichnis, Bilder 110-111) und
einwohnerbuch_1939_einwohner.csv (Einwohnerverzeichnis, Bilder 71-74) und schreibt
einwohnerbuch_1939_abgleich.csv mit jedem Eintrag des Straßenverzeichnisses, seinem
Gegenstück im Einwohnerverzeichnis und den Abweichungen. Das Einwohnerverzeichnis nennt
mehr Personen (auch Haustöchter, Hausangestellte), diese zählen nicht als Abweichung.
Die Zuordnung ist ein Abgleich zweier Drucke, keine Lesungskorrektur: beide Dateien
bleiben quellengetreu.
"""
import csv
import difflib
from pathlib import Path

HIER = Path(__file__).resolve().parent


def lies(name):
    with open(HIER / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def norm(s):
    s = s.lower().replace("?", "").replace("ß", "ss").replace(",", "")
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue")):
        s = s.replace(a, b)
    return " ".join(s.split())


def vorname_passt(a, b):
    """Ein Vorname gleich oder Abkürzung/Kurzform des anderen (Frz. = Franz, Toni = Antonia, Josef = Bernhard Josef)."""
    kurz = {("toni", "antonia"), ("fritz", "friedrich"), ("frz", "franz"), ("elfriede", "frieda"), ("max", "maximilian"),
            ("fritz", "friedr"), ("antonette", "antonia")}
    for x in norm(a).replace(".", " ").split():
        for y in norm(b).replace(".", " ").split():
            if x == y or x.startswith(y) or y.startswith(x) or (x, y) in kurz or (y, x) in kurz:
                return True
            if difflib.SequenceMatcher(None, x, y).ratio() >= 0.75:
                return True
    return False


def adresse(r):
    return (r["Strasse"], r["Hausnr"].lower())


def main():
    strasse = lies("einwohnerbuch_1939.csv")
    alpha = lies("einwohnerbuch_1939_einwohner.csv")
    benutzt = set()
    paar = {}

    def kandidat(s, gleiche_adresse):
        best, bestwert = None, 0.0
        for a in alpha:
            if a["ID"] in benutzt or not vorname_passt(s["Vorname"], a["Vorname"]):
                continue
            if gleiche_adresse and adresse(s) != adresse(a):
                continue
            nn = difflib.SequenceMatcher(None, norm(s["Nachname"]), norm(a["Nachname"])).ratio()
            if nn < 0.6:
                continue
            wert = nn + (0.2 if s["Strasse"] == a["Strasse"] else 0)
            if wert > bestwert:
                best, bestwert = a, wert
        return best if bestwert >= 0.7 else None

    # erst Paare mit gleicher Adresse, dann die übrigen (Name allein)
    for gleich in (True, False):
        for s in strasse:
            if s["ID"] in paar or not s["Vorname"]:
                continue
            a = kandidat(s, gleich)
            if a is not None and (gleich or difflib.SequenceMatcher(
                    None, norm(s["Nachname"]), norm(a["Nachname"])).ratio() >= 0.8):
                paar[s["ID"]] = a
                benutzt.add(a["ID"])
    aus = []
    for s in strasse:
        if not s["Vorname"]:  # Einrichtung (Landw.-Lehranstalten)
            aus.append({"ID_Strassenverz": s["ID"], "Strasse": s["Strasse"], "Hausnr": s["Hausnr"],
                        "Name_Strassenverz": s["Nachname"], "ID_Einwohnerverz": "", "Name_Einwohnerverz": "",
                        "Abweichung": "Einrichtung, keine Person", "Link_Strassenverz": s["Link"], "Link_Einwohnerverz": ""})
            continue
        best = paar.get(s["ID"])
        abw = []
        if best is None:
            abw.append("nicht im Einwohnerverzeichnis gefunden")
        else:
            if s["Nachname"] != best["Nachname"]:
                abw.append(f"Nachname {s['Nachname']} / {best['Nachname']}")
            if s["Vorname"] != best["Vorname"]:
                abw.append(f"Vorname {s['Vorname']} / {best['Vorname']}")
            if adresse(s) != adresse(best):
                abw.append(f"Adresse {s['Strasse']} {s['Hausnr']} / {best['Strasse']} {best['Hausnr']}")
            if norm(s["Beruf_Stand"]).rstrip(".") != norm(best["Beruf_Stand"]).rstrip("."):
                abw.append(f"Beruf {s['Beruf_Stand']} / {best['Beruf_Stand']}")
        aus.append({"ID_Strassenverz": s["ID"], "Strasse": s["Strasse"], "Hausnr": s["Hausnr"],
                    "Name_Strassenverz": f"{s['Nachname']}, {s['Vorname']}",
                    "ID_Einwohnerverz": best["ID"] if best else "",
                    "Name_Einwohnerverz": f"{best['Nachname']}, {best['Vorname']}" if best else "",
                    "Abweichung": ", ".join(abw), "Link_Strassenverz": s["Link"],
                    "Link_Einwohnerverz": best["Link"] if best else ""})
    for r in aus:
        for v in r.values():
            assert ";" not in v, r
    with open(HIER / "einwohnerbuch_1939_abgleich.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(aus[0]), delimiter=";")
        w.writeheader()
        w.writerows(aus)
    gleich = sum(1 for r in aus if not r["Abweichung"])
    print(f"{len(aus)} Einträge Straßenverzeichnis: {gleich} ohne Abweichung, "
          f"{sum(1 for r in aus if 'nicht im' in r['Abweichung'])} nicht gefunden, "
          f"{len(alpha) - len(benutzt)} Einträge nur im Einwohnerverzeichnis")


if __name__ == "__main__":
    main()
