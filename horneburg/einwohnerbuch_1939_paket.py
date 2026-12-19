#!/usr/bin/env python3
"""Entscheidungsseite „Einwohnerbuch 1939 → OFB“ nach entscheidungsseite/STANDARD.md.

Liest einwohnerbuch_1939_vorschlaege.csv, schneidet die Einträge aus den Seiten des
Einwohnerbuchs aus (DigiBib CompGen, Public Domain Mark) und baut die Seite mit allen
Paketen bis einschließlich <paket> in <zielordner> (außerhalb des Repositorys).

Aufruf: python3 einwohnerbuch_1939_paket.py <paket> <zielordner> [<bildordner>]
Die Seitenbilder werden nach <bildordner> geladen (Standard: <zielordner>/../adb_bilder).

Je Person von 1939 ein Fall (k = erste ID des Einwohnerverzeichnisses bzw. Straßenverzeichnisses),
je OFB-Kandidat ein Feld (feld = dauerhafter Erwähnungsschlüssel aus Spalte Ziel, z. B. T:HOR_KB007-020-02:K). Paket, k und feld nie ändern, wenn die Seite benutzt wurde.
"""
import csv
import json
import re
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent / "entscheidungsseite"))
from seite import ausschnitt, bauen  # noqa: E402

BILD_URL = "https://www.digibib.genealogy.net/viewer/api/v1/records/88080226X_1939/files/images/{:08d}.tif/full/1370,/0/default.jpg"

# Pakete: zusammenhängende Abschnitte des alphabetischen Einwohnerverzeichnisses (Bild, erste Nr., letzte Nr.)
PAKETE = {
    "1": ("Einwohnerverzeichnis Auverkamp bis Bergforth", 71, 1, 31),
}

HINWEIS = (
    "Je Person aus dem Einwohnerbuch 1939 (oben der Ausschnitt, rot Einwohnerverzeichnis, blau Straßenverzeichnis) "
    "stehen die möglichen Personen aus dem OFB. Für jeden Kandidaten: Ja = diese OFB-Person ist die Person von 1939, "
    "Nein = ist sie nicht, Anders = andere OFB-Person (Schlüssel oder Name) oder Hinweis eintragen, Später = offen lassen.\n"
    "Einschätzung: eindeutig = ein Kandidat mit vollem Vornamen und Adressbeleg 1900–1938, vorschlag = ein Kandidat "
    "ohne diese Belege, mehrdeutig = mehrere Kandidaten (meist Vater und Sohn gleichen Namens oder im OFB nicht "
    "zusammengeführte Väter). Bei mehrdeutig höchstens einen Kandidaten mit Ja wählen.\n"
    "Das OFB reicht bei Sterbefällen bis 1938, Lebende von 1939 haben dort keinen Tod. Ein Adressbeleg über eine "
    "Todesanzeige nennt nur den Namen des Anzeigenden und unterscheidet Vater und Sohn nicht.\n"
    "„Im Haus 1939“ nennt die übrigen Bewohner derselben Adresse laut Einwohnerverzeichnis. „Haushalt 1939 passt“: "
    "ein OFB-Angehöriger des Kandidaten (Ehepartner, Kind, Elternteil, Geschwister) ist Kandidat für eine andere Person "
    "derselben Adresse (+25 Punkte). „Angehörige nur an anderer Adresse“ ist nur ein Vermerk, erwachsene Kinder "
    "wohnen oft getrennt.\n"
    "Die Kennung über jedem Kandidaten (z. B. T:HOR_KB007-027-04:K = Täufling dieser Taufe, H:…:B/F = Bräutigam/Braut) "
    "ist der dauerhafte Schlüssel der OFB-Person, die PIDs ändern sich bei jedem Lauf."
)
LIZENZ = (
    "Einwohnerbuch für den Amtsbezirk Waltrop 1939, Digitalisat DigiBib des Vereins für Computergenealogie "
    "(PID 88080226X_1939), Public Domain Mark. Verlinkte Quellen: Matricula (Bistumsarchiv Münster, CC BY-NC-ND), "
    "Landesarchiv NRW Abt. Ostwestfalen-Lippe, P 9/13 (CC BY-SA 4.0). Bei nur ähnlicher Schreibweise zeigt die Seite "
    "Ausschnitte dieser Quellen (Matricula CC BY-NC-ND, nur auf dieser privaten Arbeitsseite). Private Arbeitsseite, nicht teilen."
)
OPTIONEN = [{"w": "J", "text": "Ja, verknüpfen"}, {"w": "N", "text": "Nein"},
            {"w": "E", "text": "Anders", "eingabe": True}, {"w": "S", "text": "Später"}]


def lies(name):
    with open(HIER / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def links():
    """ID → Link aus den Quelldateien des OFB."""
    m = {}
    for name in ("taufen.csv", "sterbefaelle.csv", "heiraten.csv", "standesamt_heiraten.csv",
                 "standesamt_sterbefaelle.csv"):
        for r in lies(name):
            if r.get("ID") and r.get("Link"):
                m[r["ID"]] = r["Link"]
    return m


def quellen():
    """ID → Angaben zum Bildausschnitt der OFB-Quelle (Kirchenbuch über Matricula, Standesamt über LAV NRW)."""
    index = {}

    def bild_url(ordner, nr):
        if ordner not in index:
            pfad = HIER / "scans" / ordner / "index.csv"
            index[ordner] = {}
            if pfad.exists():
                for r in lies(pfad.relative_to(HIER).as_posix()):
                    index[ordner][int(r.get("pg") or r.get("Bild"))] = r["Bild_URL"]
        return index[ordner].get(nr)

    m = {}
    for name, art in (("taufen.csv", "Taufe"), ("sterbefaelle.csv", "Sterbefall"), ("heiraten.csv", "Heirat"),
                      ("standesamt_heiraten.csv", "Standesamt Heirat"),
                      ("standesamt_sterbefaelle.csv", "Standesamt Sterbefall")):
        for r in lies(name):
            if not r.get("ID") or not r.get("Ausschnitt"):
                continue
            if r.get("Band"):
                ordner, nr = f"LAV_P9-13_0{r['Band']}", int(re.match(r"\d+", r["Bild"]).group())
                titel = f"LAV NRW OWL, P 9/13 Nr. {r['Band']}, Bild {nr}"
            else:
                ordner, nr = r["Signatur"], int(re.match(r"\d+", r.get("Matricula_Bild") or r.get("Bild")).group())
                titel = f"Matricula Horneburg {r['Signatur']}, Bild {nr}"
            url = bild_url(ordner, nr)
            if url:
                datum = r.get("Datum_ISO") or r.get("Datum_Tod_ISO") or r.get("Datum_Tod") or ""
                m[r["ID"]] = {"url": url, "datei": f"{ordner}_{nr:03d}.jpg", "box": r["Ausschnitt"].lstrip("~"),
                              "link": r.get("Link", ""), "titel": f"{art}, {titel}", "datum": datum}
    return m


def scan(q, ordner):
    ziel = Path(ordner) / q["datei"]
    if not ziel.exists():
        ziel.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(q["url"], headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
        with urllib.request.urlopen(req, timeout=90) as r:
            daten = r.read()
        if not daten.startswith(b"\xff\xd8"):
            raise SystemExit(f"{q['url']}: keine JPEG-Datei erhalten")
        ziel.write_bytes(daten)
        time.sleep(2)
    return ziel


def bild(nr, ordner):
    ziel = Path(ordner) / f"{nr:08d}.jpg"
    if not ziel.exists():
        ziel.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(BILD_URL.format(nr), headers={"User-Agent": "ofb-entscheidungsseite"})
        with urllib.request.urlopen(req, timeout=60) as r:
            daten = r.read()
        if not daten.startswith(b"\xff\xd8"):
            raise SystemExit(f"Bild {nr}: keine JPEG-Datei erhalten")
        ziel.write_bytes(daten)
        time.sleep(1)
    return ziel


def box(ausschnitt_text, rand=0.006):
    x0, y0, x1, y1 = (float(v) for v in ausschnitt_text.split())
    return (max(0.0, x0), max(0.0, y0 - rand), min(1.0, x1), min(1.0, y1 + rand))


def nr_alpha(quelle):
    m = re.search(r"ADB1939_0(\d\d)-(\d\d)", quelle)
    return (int(m.group(1)), int(m.group(2))) if m else None


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    bis, ziel = sys.argv[1], Path(sys.argv[2])
    bildordner = Path(sys.argv[3]) if len(sys.argv) == 4 else ziel.parent / "adb_bilder"
    vorschlaege = lies("einwohnerbuch_1939_vorschlaege.csv")
    eintraege = {r["ID"]: r for r in lies("einwohnerbuch_1939.csv") + lies("einwohnerbuch_1939_einwohner.csv")}
    alpha = lies("einwohnerbuch_1939_einwohner.csv")
    haus = defaultdict(list)
    for r in alpha:
        if r["Strasse"]:
            haus[(r["Strasse"], r["Hausnr"].lower())].append(r)
    ofb = {r["PID"]: r for r in lies("ofb_personen.csv")}
    lk = links()
    qu = quellen()
    scanordner = bildordner.parent / "ofb_scans"

    je_person = defaultdict(list)
    for r in vorschlaege:
        je_person[r["Quelle"]].append(r)

    pakete = []
    for pnr, (titel, bnr, von, bis_nr) in PAKETE.items():
        if int(pnr) > int(bis):
            continue
        faelle = []
        for quelle, kand in je_person.items():
            a = nr_alpha(quelle)
            if not a or a[0] != bnr or not von <= a[1] <= bis_nr:
                continue
            faelle.append((a, quelle, kand))
        faelle.sort()
        eintr = []
        for _, quelle, kand in faelle:
            ids = [i.strip() for i in quelle.split("+")]
            k = next((i for i in ids if i.startswith("ADB1939_07")), ids[0]).replace("ADB1939_", "")
            bilder = []
            for i in sorted(ids, key=lambda i: not i.startswith("ADB1939_07")):
                e = eintraege[i]
                nr = int(e["Bild"])
                datei = f"img/{i}.jpg"
                ausschnitt(bild(nr, bildordner), box(e["Ausschnitt"]), ziel / datei)
                verz = "Einwohnerverzeichnis" if i.startswith("ADB1939_07") else "Straßenverzeichnis"
                bilder.append({"quelle": f"Einwohnerbuch 1939, {verz}, Bild {nr} (S. {e['Seite']}), {i}",
                               "datei": datei, "link": e["Link"], "linktext": "Seite in der DigiBib",
                               "farbe": "a" if verz == "Einwohnerverzeichnis" else "b"})
            mitbewohner = []
            for e in (eintraege[i] for i in ids):
                for m in haus.get((e["Strasse"], e["Hausnr"].lower()), []):
                    if m["ID"] not in ids:
                        mitbewohner.append(f"{m['Vorname']} {m['Nachname']} ({m['Beruf_Stand']})")
            mitbewohner = list(dict.fromkeys(mitbewohner))
            text = f"1939: {kand[0]['Name_1939']}, {kand[0]['Beruf_1939']}, {kand[0]['Adresse_1939']}."
            if mitbewohner:
                text += " Im Haus 1939: " + ", ".join(mitbewohner) + "."
            felder = []
            for c in kand:
                o = ofb.get(c["PID_Stand"], {})
                belege = [c["Ziel"].split(":")[1], o.get("Taufe_ID", "")] + re.findall(r"\(([A-Z]{3}_[^)]+|STA_[HS]_\d{4}-\d+)\)", c["OFB_Geburt"])
                belege += re.findall(r"\(((?:HOR|STA)_[^)]+)\)", o.get("Heiraten", ""))
                belege += re.findall(r"\[\[([^\]]+)\]\]", c["Grund"])[:3]
                belege = [b for b in dict.fromkeys(belege) if b and not b.startswith("ADB1939")]
                if c["Grund"].startswith("Nachname ähnlich"):
                    # Schreibweise prüfen: Ausschnitte der Kirchenbuch-/Standesamtsstellen der OFB-Person
                    anker = c["Ziel"].split(":")[1]
                    weitere = [x.strip() for x in c.get("OFB_Quellen", "").split(",") if x.strip() in qu and x.strip() != anker]
                    weitere.sort(key=lambda x: qu[x]["datum"], reverse=True)
                    for b in ([anker] if anker in qu else []) + weitere[:3 - (anker in qu)]:
                        q = qu[b]
                        datei = f"img/q_{b}.jpg"
                        ausschnitt(scan(q, scanordner), box(q["box"], rand=0.01), ziel / datei)
                        bilder.append({"quelle": f"Schreibweise prüfen, {c['OFB_Name']}: {q['titel']}, {b}",
                                       "datei": datei, "link": q["link"] or lk.get(b, ""), "linktext": "Original",
                                       "farbe": "c"})
                for b in belege:
                    if lk.get(b) and not any(x["link"] == lk[b] for x in bilder):
                        bilder.append({"quelle": f"Beleg zu {c['OFB_Name']}: {b}", "link": lk[b],
                                       "linktext": "Original", "farbe": "c"})
                ofb_text = c["OFB_Name"]
                if c["OFB_Geburt"]:
                    ofb_text += f", geb. {c['OFB_Geburt']}"
                ofb_text += f", im OFB {c['OFB_Lebensdaten']}"
                if c["OFB_Ehepartner"]:
                    ofb_text += f", ⚭ {c['OFB_Ehepartner']}"
                if c["OFB_Eltern"]:
                    ofb_text += f", Eltern {c['OFB_Eltern']}"
                felder.append({
                    "feld": c["Ziel"],
                    "werte": [{"quelle": "Einwohnerbuch 1939", "text": f"{c['Name_1939']}, {c['Beruf_1939']}, {c['Adresse_1939']}", "farbe": "a"},
                              {"quelle": f"OFB {c['Ziel']}", "text": ofb_text, "farbe": "c"}],
                    "ergebnis": c["Einschaetzung"],
                    "hinweis": f"{c['Grund']} ({c['Punkte']} Punkte)" + (f". Belege: {', '.join(belege)}" if belege else ""),
                })
            eintr.append({"id": quelle, "k": k, "titel": kand[0]["Name_1939"], "text": text,
                          "bilder": bilder, "felder": felder})
        pakete.append({"paket": pnr, "titel": titel, "quelle": f"Einwohnerbuch 1939 Bild {bnr} Nr. {von}–{bis_nr}",
                       "eintraege": eintr})
    daten = {"titel": "Einwohnerbuch 1939 → OFB Horneburg", "kennung": "einwohnerbuch1939",
             "hinweis": HINWEIS, "lizenz": LIZENZ, "optionen": OPTIONEN, "pakete": pakete}
    bauen(daten, ziel)


if __name__ == "__main__":
    main()
