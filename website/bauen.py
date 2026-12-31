#!/usr/bin/env python3
"""Baut die Website zu allen OFBs (Horneburg, Datteln, Waltrop, Ahsen, Oer) aus den CSV-Dateien des Repositorys.

    python3 website/bauen.py            -> website/_site/ (Seite + Daten + Bilder)
    python3 website/bauen.py --ohne-netz   Familiennetz überspringen (schneller, braucht kein numpy)

Die Seite selbst (HTML/JS/CSS) liegt in website/seite/ und wird unverändert kopiert.
Datensätze, Wortwolken und PDF-Tafeln entstehen in _site/.
_site/ wird nicht eingecheckt; GitHub Actions baut und veröffentlicht sie bei jedem Push auf main.

Namen bleiben in den Quelldaten quellengetreu. Nur hier, für die Auswertung, werden
Schreibvarianten zusammengefasst (Funktion namensschluessel + website/namensgruppen.csv).
"""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
WEB = WURZEL / "website"
HOR = WURZEL / "horneburg"
DAT = WURZEL / "datteln"
WAL = WURZEL / "waltrop"
AHS = WURZEL / "ahsen"
OER = WURZEL / "oer"
ORTE = ["Horneburg", "Datteln", "Waltrop", "Ahsen", "Oer"]
ANSICHTEN = [*ORTE, "Kreis"]
MIN_JAHRZEHNT = 5   # Jahrzehnte mit weniger Einträgen fehlen in den Jahrzehnt-Grafiken (verzerren sonst die Anteile)


def lies(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def hor_ofb(datei):
    """ofb_personen.csv bzw. ofb_familien.csv von Horneburg ohne auswärtige Personen/Familien (Spalte Auswaertig = J,
    aus horneburg/auswaertige_eintraege.csv). Diese verbinden nur Teilbäume im Familiennetz und zählen in keiner
    Statistik (mit Jörg abgestimmt 12/2026)."""
    return [z for z in lies(HOR / datei) if z.get("Auswaertig") != "J"]


def schreib(pfad, kopf, zeilen):
    with open(pfad, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        w.writerows(zeilen)


def jahr(d):
    d = (d or "").strip()
    return int(d[:4]) if re.match(r"^\d{4}", d) else None


def monat(d):
    m = re.match(r"^\d{4}-(\d{2})", (d or "").strip())
    return int(m.group(1)) if m and 1 <= int(m.group(1)) <= 12 else None


def datum(d):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", (d or "").strip())
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


# ---------------------------------------------------------------- Familiennamen
def name_sauber(n):
    n = re.sub(r"\s+", " ", (n or "").replace("?", "").replace("()", "")).strip(" ,;")   # „Muller(?)“ -> Muller
    if not n or n in {"N.N.", "NN", "-", "–"} or not re.search(r"[A-Za-zÄÖÜäöüß]", n):
        return ""
    return n


def namensschluessel(n):
    """Grober Lautschlüssel nur für die Auswertung: fasst z. B. Behler/Behlers/Belers,
    Fleitman/Fleitmann, Schulte/Schülte, Wulf/Wulff, Wiegmann/Wigman, Niehus/Niehaus,
    Drüinck/Drüing, Beerenbroick/Beerenbrock zusammen. Nicht für die Daten selbst!"""
    s = n.lower().replace("ß", "ss")
    s = re.sub(
        r"\b(?:gt|gen|genannt|zugenannt|zugen|modo|alias|condict[ae]?s?|cond|dict[ae]?s?|vulgo|vgo|nunc|sive|jetzt|jtz|jam)\b\.?",
        " gen ",
        s,
    )   # Beiname-Zusatz einheitlich
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ae", "a"), ("oe", "o"), ("ue", "u"), ("ÿ", "y"),
                 ("y", "i"), ("ck", "k"), ("c", "k"), ("th", "t"), ("dt", "t"), ("ph", "f")):
        s = s.replace(a, b)
    s = s.replace("ie", "i")                 # Dehnungs-e nach i: Wiegmann/Wigman, Pieper/Piper, Niehaus/Nihaus
    s = re.sub(r"([aeiou])h", r"\1", s)      # Dehnungs-h
    s = re.sub(r"(.)\1+", r"\1", s)          # Doppelbuchstaben
    s = re.sub(r"[^a-z ]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    # Westfälische Standard-Varianten (vor Genitiv-s, damit -hus/-haus erhalten bleibt)
    s = re.sub(r"(haues|hues|hus)\b", "haus", s)
    s = re.sub(r"(hues|hus)(man)\b", r"haus\2", s)
    if len(s) > 4 and s.endswith("s") and not s.endswith(("ss", "haus")):
        s = s[:-1]                           # Genitiv-s: Behlers -> Behler
    s = re.sub(r"broik\b", "brok", s)
    s = re.sub(r"ink\b", "ing", s)
    s = re.sub(r"kamb\b", "kamp", s)
    s = re.sub(r"d\b", "t", s)
    return s


class Namen:
    """Fasst Schreibweisen je Ort zusammen. Anzeigename = häufigste Schreibweise in den Nennungen
    (Einträgen), außer namensgruppen.csv legt einen Hauptnamen fest."""

    def __init__(self):
        self.anzeige = {}   # (ort, schluessel) -> Anzeigename nach Nennungen (gesetzt von ds_familien)
        self.gruppen = {}   # (ort, schluessel) -> hauptname
        for z in lies(WEB / "namensgruppen.csv"):
            for v in [z["Hauptname"], *z["Varianten"].split("|")]:
                if v.strip():
                    self.gruppen[(z["Ort"], namensschluessel(v.strip()))] = z["Hauptname"]

    def schluessel(self, ort, n):
        k = namensschluessel(n)
        haupt = self.gruppen.get((ort, k)) or self.gruppen.get(("*", k))
        return "=" + haupt if haupt else k

    def hauptname(self, schluessel, schreibweisen):
        if schluessel.startswith("="):
            return schluessel[1:]
        return sorted(schreibweisen.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


# ---------------------------------------------------------------- Rufnamen
ZUSATZ = {"johann", "johan", "johannes", "joannes", "joan", "joann", "joes", "jois", "jo", "joh",
          "johanna", "joanna", "maria", "anna", "marie", "anna maria"}


def vornamen_formen():
    """website/vornamen_formen.csv: lateinische/abgekürzte Formen -> eine Rufnamen-Form (nur Auswertung)."""
    m = {}
    for z in lies(WEB / "vornamen_formen.csv"):
        m[z["Rufname"].lower()] = z["Rufname"]
        for f in z["Formen"].split("|"):
            if f.strip():
                m[f.strip().lower()] = z["Rufname"]
    return m


def rufname(vn):
    teile = [t for t in re.split(r"\s+", (vn or "").replace("?", "").strip()) if t and re.search(r"[A-Za-zÄÖÜäöü]", t)]
    if not teile:
        return ""
    while len(teile) > 1 and teile[0].lower().strip(".") in ZUSATZ:
        teile = teile[1:]
    return teile[0].strip(".,;")


# ---------------------------------------------------------------- Daten laden
def ereignisse():
    """Liefert je Ort Listen von Ereignissen: (art, datum, Quellzeile)."""
    erg = defaultdict(list)
    # Horneburg Kirchenbücher
    for z in lies(HOR / "taufen.csv"):
        erg["Horneburg"].append(("Taufen", z["Datum_ISO"], z))
    for z in lies(HOR / "heiraten.csv"):
        erg["Horneburg"].append(("Heiraten", z["Datum_ISO"], z))
    for z in lies(HOR / "sterbefaelle.csv"):
        erg["Horneburg"].append(("Sterbefälle", sterbedatum(z), z))
    # Standesamt: nur Einträge, die keinem Kirchenbucheintrag zugeordnet sind (keine Doppelzählung)
    gleich = set()
    nein = {(z["Quelle"], z["Ziel"]) for z in lies(HOR / "verknuepfungen_manuell.csv") if z["Entscheidung"] in ("N", "VERBOTEN")}
    for datei in ("verknuepfungen_auto.csv", "verknuepfungen_manuell.csv"):
        for z in lies(HOR / datei):
            if z["Typ"] in ("STA-Tod=Tod", "STA-Heirat=Heirat") and z["Entscheidung"] in ("", "J") \
                    and (z["Quelle"], z["Ziel"]) not in nein:
                gleich.add(z["Quelle"])
    for z in lies(HOR / "standesamt_heiraten.csv"):
        if z["ID"] not in gleich:
            erg["Horneburg"].append(("Heiraten", z["Datum_ISO"], z))
    for z in lies(HOR / "standesamt_sterbefaelle.csv"):
        if z["ID"] not in gleich:
            erg["Horneburg"].append(("Sterbefälle", z["Datum_Tod_ISO"], z))
    # Kirchenbücher von Datteln, Waltrop, Ahsen und Oer; Zweitschriften der Oerer Zivilstandsregister zählen nicht mit
    zweit = oer_zweitschriften()
    for ort, pfad in (("Datteln", DAT / "taufen_datteln.csv"), ("Waltrop", WAL / "taufen_waltrop.csv"),
                      ("Ahsen", AHS / "taufen_ahsen.csv"), ("Oer", OER / "taufen_oer.csv")):
        if pfad.exists():
            for z in lies(pfad):
                if z["ID"] not in zweit:
                    erg[ort].append(("Taufen", z["Datum_ISO"], z))
    for ort, pfad in (("Datteln", DAT / "heiraten_datteln.csv"),
                      ("Ahsen", AHS / "heiraten_ahsen.csv"),   # jede Heirat einmal, siehe ahsen/heiraten2csv.py
                      ("Oer", OER / "heiraten_oer.csv")):
        if pfad.exists():
            for z in lies(pfad):
                if z.get("ID") not in zweit:
                    erg[ort].append(("Heiraten", z["Datum_ISO"], z))
    # Derselbe Sterbefall in zwei Büchern zählt nur einmal (Haupteinträge: Ahsen KB008 und KB011, Oer KB009)
    dublette = {z["ID"] for p in (AHS / "sterbefaelle_ahsen_dubletten.csv", OER / "sterbefaelle_oer_dubletten.csv")
                for z in lies(p)}
    for ort, pfad in (("Waltrop", WAL / "sterbefaelle_waltrop.csv"),
                      ("Ahsen", AHS / "sterbefaelle_ahsen.csv"), ("Oer", OER / "sterbefaelle_oer.csv")):
        if pfad.exists():
            for z in lies(pfad):
                if z["ID"] not in dublette:
                    erg[ort].append(("Sterbefälle", sterbedatum(z), z))
    return erg


TOTGEB = re.compile(r"\bto(?:dt|d|t)[ -]?geb|\btotgeburt", re.I)


def ist_totgeburt(z):
    """Totgeburt laut Alter, Todesursache, Stand, Vorname oder einem Teil der Bemerkung, der damit beginnt.
    Unsichere Angaben („totgeboren?“, „totgeboren bzw. …“) und Hinweise bei der Mutter zählen nicht."""
    for f in ("Alter", "Todesursache", "Stand_Beruf_Ort", "Stand_Beruf", "VN"):
        if TOTGEB.search(z.get(f) or ""):
            return True
    return any(re.match(r"(?:to(?:dt|t)geboren|totgeburt)\b(?!\?| bzw)", t.strip(), re.I)
               for t in (z.get("Bemerkung") or "").split(";"))


def sterbedatum(z):
    return z["Datum_Tod"] or z["Datum_Begraebnis"]


def oer_zweitschriften():
    """IDs der Taufen und Heiraten in Oer, die nur die zweite Ausfertigung einer Urkunde sind."""
    return {z["ID"] for p in (OER / "taufen_oer_dubletten.csv", OER / "heiraten_oer_dubletten.csv") if p.exists() for z in lies(p)}


def taufen_je_ort():
    t = {"Horneburg": lies(HOR / "taufen.csv")}
    for ort, pfad in (("Datteln", DAT / "taufen_datteln.csv"), ("Waltrop", WAL / "taufen_waltrop.csv"),
                      ("Ahsen", AHS / "taufen_ahsen.csv"), ("Oer", OER / "taufen_oer.csv")):
        t[ort] = lies(pfad) if pfad.exists() else []
    zweit = oer_zweitschriften()
    t["Oer"] = [z for z in t["Oer"] if z["ID"] not in zweit]
    return t


# ---------------------------------------------------------------- Datensätze
def mit_kreis(daten):
    """Die Kreisreihen entstehen vor Ranglisten und Mindestfallzahlen aus den Ortsdaten."""
    return {**daten, "Kreis": [eintrag for ort in ORTE for eintrag in daten[ort]]}


# Ganze Jahre ohne überlieferte Quelle: in der Zeitreihe leer (Lücke) statt 0.
OHNE_QUELLE = {("Oer", "Heiraten"): {*range(1782, 1809), 1812, 1813, 1814, 1829, 1850}, ("Oer", "Sterbefälle"): {1747, 1748, 1813, 1814}}


def ds_jahre(erg, ziel):
    zeilen = []
    for ort in ANSICHTEN:
        n = defaultdict(Counter)
        for art, d, z in erg[ort]:
            j = jahr(d)
            if j:
                n[j][art] += 1
                if art == "Sterbefälle" and ist_totgeburt(z):
                    n[j]["Totgeburten"] += 1
        if not n:
            continue
        nur_taufen = ort != "Horneburg"
        for j in range(min(n), max(n) + 1):
            c = n.get(j, Counter())
            tauf = c["Taufen"] if (c["Taufen"] or not nur_taufen) else ""
            heir, sterb = (c[a] if c[a] or j not in OHNE_QUELLE.get((ort, a), ()) else "" for a in ("Heiraten", "Sterbefälle"))
            zeilen.append([ort, j, tauf, heir, sterb, c["Totgeburten"]])
    schreib(ziel / "jahre.csv", ["Ort", "Jahr", "Taufen", "Heiraten", "Sterbefaelle", "Totgeburten"], zeilen)


def ds_monate(erg, ziel):
    n = Counter()
    for ort in ANSICHTEN:
        for art, d, _ in erg[ort]:
            j, m = jahr(d), monat(d)
            if j and m:
                n[(ort, art, j // 10 * 10, m)] += 1
    summe = Counter()
    for (ort, art, dz, _), v in n.items():
        summe[(ort, art, dz)] += v
    schreib(ziel / "monate.csv", ["Ort", "Art", "Jahrzehnt", "Monat", "Anzahl"],
            [[*k, v] for k, v in sorted(n.items()) if summe[k[:3]] >= MIN_JAHRZEHNT])


FAMILIEN_MAX = 200   # so viele Namen je Ort stehen in familien.csv (Auswahl auf der Seite: 25 bis 200)


def rollen_ids(personen):
    """Eindeutige OFB-Zuordnungen über Eintrag und Rolle, unabhängig von der Schreibweise."""
    familien = {f["FID"]: f for f in hor_ofb("ofb_familien.csv")}
    ids = defaultdict(set)
    for f in familien.values():
        for eintrag in re.findall(r"\(([^)]+)\)", f["Heirat"]):
            ids[eintrag, "Bräutigam"].add(f["Mann"])
            ids[eintrag, "Braut"].add(f["Frau"])
    for p in personen:
        if p["Taufe_ID"] and p["Eltern_Familie"] in familien:
            f = familien[p["Eltern_Familie"]]
            ids[p["Taufe_ID"], "Vater"].add(f["Mann"])
            ids[p["Taufe_ID"], "Mutter"].add(f["Frau"])
        if p["Tod_ID"]:
            for eintrag in p["Tod_ID"].split(", "):
                ids[eintrag, "Tod"].add(p["PID"])
    bekannt = {p["PID"] for p in personen}
    return {k: next(iter(v)) for k, v in ids.items() if len(v) == 1 and v <= bekannt}


def ahsen_pids():
    """Erwähnung (T:<Taufe>:K, H:<Heirat>:B/F) -> feste Personen-ID AHS00001 …, vergeben von ahsen/ofb_link.py."""
    return {z["Erwaehnung"]: z["PID"] for z in lies(AHS / "pid_register.csv")}


def familienrollen_ahsen():
    """Nur bereits verknüpfte Trauungen und Kindertaufen aus dem Ahsener OFB."""
    pfad = AHS / "ofb_familien.csv"
    rollen = defaultdict(set)
    if pfad.exists():
        pids = ahsen_pids()
        for f in lies(pfad):
            for partner, rolle, elternteil in (("Mann", "Bräutigam", "Vater"), ("Frau", "Braut", "Mutter")):
                bezug = pids[f"H:{f['Heirat_ID']}:{'B' if partner == 'Mann' else 'F'}"]
                rollen[f["Heirat_ID"], rolle].add(bezug)
                for taufe in f["Kinder_Taufe_IDs"].split(","):
                    if taufe.strip():
                        rollen[taufe.strip(), elternteil].add(bezug)
    return {k: next(iter(v)) for k, v in rollen.items() if len(v) == 1}


def familienrollen_oer():
    """Eltern, Brautleute und Verstorbene aus Oer, die im Familiennetz stehen."""
    if not (OER / "pid_register.csv").exists():
        return {}
    rolle = {"V": "Vater", "M": "Mutter", "B": "Bräutigam", "F": "Braut", "T": "Tod"}
    teile = ((z["Erwaehnung"].split(":"), z["PID"]) for z in lies(OER / "pid_register.csv"))
    return {(t[1], rolle[t[2]]): pid for t, pid in teile if len(t) == 3 and t[2] in rolle}


def familienrollen_datteln():
    """Eltern, Brautleute und Verstorbene aus Datteln, die im Familiennetz stehen."""
    if not (DAT / "pid_register.csv").exists():
        return {}
    rolle = {"V": "Vater", "M": "Mutter", "B": "Bräutigam", "F": "Braut", "T": "Tod"}
    teile = ((z["Erwaehnung"].split(":"), z["PID"]) for z in lies(DAT / "pid_register.csv"))
    return {(t[1], rolle[t[2]]): pid for t, pid in teile if len(t) == 3 and t[2] in rolle}


ROLLEN = {
    "Taufen": [("Vater", "Vater_Vorname", "Vater_Nachname"), ("Mutter", "Mutter_Vorname", "Mutter_Nachname")],
    "Heiraten": [("Bräutigam", "Br_VN", "Br_NN"), ("Braut", "Braut_VN", "Braut_NN")],
    "Sterbefälle": [("Tod", "VN", "NN")],
}


def ds_familien(erg, ziel, namen, alias):
    personen = hor_ofb("ofb_personen.csv")
    fam, jz, wolke = [], [], []
    zuordnung = rollen_ids(personen)
    ofb_namen = {p["PID"]: (p["Vorname"] + " " + p["Familienname"]).strip() for p in personen}
    netzrollen = {"Datteln": familienrollen_datteln(), "Ahsen": familienrollen_ahsen(), "Oer": familienrollen_oer()}
    netznamen = {"Horneburg": {}, "Kreis": {}}
    herkunft = {z["ID"]: ort for ort in ORTE for _, _, z in erg[ort]}
    ordner = ziel / "nennungen"
    ordner.mkdir()
    for ort in ANSICHTEN:
        schreibw = defaultdict(Counter)    # schluessel -> Schreibweise -> Anzahl
        geschrieben = defaultdict(Counter)  # schluessel -> Schreibweise -> Nennungen (für den Tooltip)
        nennung = Counter()
        jahre_n = defaultdict(list)
        dekaden = defaultdict(Counter)
        belege = defaultdict(list)
        traeger = defaultdict(dict)
        for art, d, z in erg[ort]:
            quelle = herkunft[z["ID"]] if ort == "Kreis" else ort
            if quelle == "Horneburg" and z.get("Signatur", "").startswith("KB014"):
                continue  # Aldekerk gehört nicht zum OFB Horneburg.
            j = jahr(d)
            for rolle, vn, nn in ROLLEN[art]:
                n = name_sauber(z[nn])
                if not n:
                    continue
                k = namen.schluessel(ort, n)
                bezug = netzrollen.get(quelle, {}).get((z["ID"], rolle), "")
                pid = zuordnung.get((z["ID"], rolle), "") if quelle == "Horneburg" else ""
                if ort == "Kreis":
                    pid = alias.get(pid or bezug, pid or bezug)
                typ = "Begräbnis" if rolle == "Tod" and not z.get("Datum_Tod") and z.get("Datum_Begraebnis") else rolle
                beleg = dict(datum=d, rolle=typ, name=(z[vn] + " " + z[nn]).strip(), id=z["ID"],
                             pid=pid, link=(z.get(None) or [z["Link"]])[-1], band=z.get("Band", ""))
                if ort == "Kreis":
                    beleg["ort"] = quelle
                    if pid:
                        ofb_namen.setdefault(pid, beleg["name"])
                elif bezug:
                    beleg["bezug"] = bezug
                belege[k].append(beleg)
                nennung[k] += 1
                geschrieben[k][n] += 1
                if ort != "Horneburg":
                    schreibw[k][n] += 1
                if j:
                    jahre_n[k].append(j)
                    dekaden[k][j // 10 * 10] += 1
        if ort == "Horneburg":
            anzahl = Counter()
            for p in personen:
                n = name_sauber(p["Familienname"])
                if n:
                    k = namen.schluessel(ort, n)
                    traeger[k][p["PID"]] = ofb_namen[p["PID"]]
                    anzahl[k] += 1
                    schreibw[k][n] += 1
        else:
            anzahl = nennung
        # Anzeigename nach der häufigsten Schreibweise in den Nennungen (auch in Horneburg, nicht nach Personen)
        anzeige = {k: namen.hauptname(k, geschrieben[k] or schreibw[k]) for k in anzahl}
        namen.anzeige.update({(ort, k): v for k, v in anzeige.items()})
        rang = sorted(anzahl, key=lambda k: (-anzahl[k], anzeige[k]))
        for k in rang[:FAMILIEN_MAX]:
            jj = jahre_n.get(k) or [None]
            sw = "|".join(f"{w}={c}" for w, c in sorted(geschrieben[k].items(), key=lambda kv: (-kv[1], kv[0])))
            fam.append([ort, anzeige[k], anzahl[k], nennung[k], min(jj) if jj[0] else "", max(jj) if jj[0] else "", sw])
            for dz, v in sorted(dekaden[k].items()):
                jz.append([ort, anzeige[k], dz, v])
        for k in rang[:250]:
            zeilen = sorted(belege[k], key=lambda b: (b["datum"] or "9999", b["id"]))
            genannt = {b["pid"] for b in zeilen if b["pid"]}
            weitere = {pid: name for pid, name in traeger[k].items() if pid not in genannt}
            if ort in netznamen:
                netznamen[ort][anzeige[k]] = sorted(genannt.union(weitere))
            inhalt = dict(ort=ort, familienname=anzeige[k], belege=zeilen, weitere=weitere,
                          personen={pid: ofb_namen[pid] for pid in sorted(genannt)})
            daten = json.dumps(inhalt, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            # Bei Rangverschiebungen darf ein alter Link nie auf einen anderen Namen zeigen.
            datei = f"{ort.lower()}_{hashlib.sha256(daten).hexdigest()[:20]}.json"
            (ordner / datei).write_bytes(daten)
            andere = sorted(set(geschrieben[k] or schreibw[k]) - {anzeige[k]})
            wolke.append([ort, anzeige[k], anzahl[k], " / ".join(andere), datei])
    schreib(ziel / "familien.csv", ["Ort", "Familienname", "Personen", "Nennungen", "Von", "Bis", "Schreibweisen"], fam)
    schreib(ziel / "familien_jahrzehnte.csv", ["Ort", "Familienname", "Jahrzehnt", "Nennungen"], jz)
    schreib(ziel / "nachnamen.csv", ["Ort", "Familienname", "Personen", "Schreibweisen", "Datei"], wolke)
    return wolke, netznamen


def ds_vornamen(taufen, ziel):
    formen = vornamen_formen()
    zeilen = []
    for ort in ANSICHTEN:
        for g, gname in (("m", "Jungen"), ("w", "Mädchen")):
            getauft = Counter()
            je = defaultdict(Counter)
            gesamt = Counter()
            for z in taufen[ort]:
                j = jahr(z["Datum_ISO"])
                if not j or z["Geschlecht"] != g:
                    continue
                dz = j // 10 * 10
                getauft[dz] += 1
                r = rufname(z["Kind_Vorname"])
                r = formen.get(r.lower(), r) if len(r) > 1 else ""
                if r:
                    je[r][dz] += 1
                    gesamt[r] += 1
            for name, _ in sorted(gesamt.items(), key=lambda kv: (-kv[1], kv[0]))[:15]:
                for dz in sorted(d for d in getauft if getauft[d] >= MIN_JAHRZEHNT):
                    zeilen.append([ort, gname, name, dz, je[name][dz], getauft[dz]])
    schreib(ziel / "vornamen.csv", ["Ort", "Geschlecht", "Name", "Jahrzehnt", "Anzahl", "Getauft"], zeilen)


def ds_kindersterblichkeit(ziel):
    n = defaultdict(lambda: [0, 0, 0])
    for p in hor_ofb("ofb_personen.csv"):
        t = datum(p["Taufe"])
        if not t:
            continue
        z = n[t.year // 10 * 10]
        z[0] += 1
        tod = datum(p["Tod"])
        if tod and tod >= t:
            tage = (tod - t).days
            z[1] += tage < 365.25
            z[2] += tage < 5 * 365.25
    schreib(ziel / "kindersterblichkeit.csv", ["Ort", "Jahrzehnt", "Getauft", "Tod_unter_1", "Tod_unter_5"],
            [["Horneburg", dz, *v] for dz, v in sorted(n.items()) if v[0] >= MIN_JAHRZEHNT])


GEB_DATUM = re.compile(r"geb(?:oren|\.)\s*(?:am\s*)?(?:(\d{4})-(\d{1,2})-(\d{1,2})|(\d{1,2})\.\s*(\d{1,2})\.(?:\s*(\d{4}))?)")


def geburt_aus_bemerkung(bemerkung, taufe):
    """Geburtsdatum aus der Bemerkung einer Taufe ('geb. 16.1.1833', 'geb. 1839-12-13', 'geb. 13.1.').
    Nur übernommen, wenn eindeutig lesbar (kein '?' im Datum) und höchstens 60 Tage vor der Taufe."""
    m = GEB_DATUM.search(bemerkung or "")
    if not m or "?" in bemerkung[m.start():m.end() + 1]:
        return None
    try:
        if m.group(1):
            g = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        else:
            j = int(m.group(6)) if m.group(6) else taufe.year
            g = date(j, int(m.group(5)), int(m.group(4)))
            if not m.group(6) and g > taufe:          # 'geb. 30.12.' bei Taufe im Januar
                g = date(j - 1, g.month, g.day)
    except ValueError:
        return None
    return g if 0 <= (taufe - g).days <= 60 else None


def ds_erstes_kind(ziel):
    """Je Familie mit genauem Heiratsdatum: Abstand Hochzeit -> erstes bekanntes Kind (Geburt, sonst Taufe)."""
    personen = {p["PID"]: p for p in hor_ofb("ofb_personen.csv")}
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    zeilen = []
    for f in hor_ofb("ofb_familien.csv"):
        heirat = datum(f["Heirat"][:10])
        if not heirat:
            continue
        kinder = []
        for pid in f["Kinder"].split(","):
            k = personen.get(pid.strip())
            t = datum(k["Taufe"]) if k else None
            if t:
                g = geburt_aus_bemerkung(taufen.get(k["Taufe_ID"], {}).get("Bemerkung", ""), t)
                kinder.append((g or t, "Geburt" if g else "Taufe", k["Taufe_ID"]))
        if not kinder:
            continue
        tag, art, tid = min(kinder)
        zeilen.append(["Horneburg", f["FID"], heirat.isoformat(), tag.isoformat(), art,
                       round((tag - heirat).days / 30.4375, 1), tid])
    # Ahsen: verknüpfte Familien aus ahsen/ofb_familien.csv
    if (AHS / "ofb_familien.csv").exists() and (AHS / "taufen_ahsen.csv").exists():
        ahs_taufen = {t["ID"]: t for t in lies(AHS / "taufen_ahsen.csv")}
        for f in lies(AHS / "ofb_familien.csv"):
            heirat = datum(f["Heirat"][:10])
            if not heirat or not f.get("Kinder_Taufe_IDs"):
                continue
            kinder = []
            for tid in f["Kinder_Taufe_IDs"].split(","):
                t_row = ahs_taufen.get(tid.strip())
                t = datum(t_row["Datum_ISO"]) if t_row else None
                if t:
                    g = geburt_aus_bemerkung(t_row.get("Bemerkung", ""), t)
                    kinder.append((g or t, "Geburt" if g else "Taufe", t_row["ID"]))
            if not kinder:
                continue
            tag, art, tid = min(kinder)
            zeilen.append(["Ahsen", f["FID"], heirat.isoformat(), tag.isoformat(), art,
                           round((tag - heirat).days / 30.4375, 1), tid])
    schreib(ziel / "erstes_kind.csv", ["Ort", "Familie", "Heirat", "Erstes_Kind", "Datum_Art", "Monate", "Taufe_ID"], zeilen)


# ---------------------------------------------------------------- Lebensalter und Heiratsalter (Horneburg)
ALTER_EINHEIT = [(r"J(?:ahre?n?)?\b\.?|ann", 1.0), (r"Mon(?:ate?)?\b\.?|M\b\.?", 1 / 12), (r"Woch(?:en?)?\b|W\b\.?", 7 / 365.25),
                 (r"Tag(?:e|en)?\b|T\b\.?", 1 / 365.25), (r"Stund(?:en?)?\b", 1 / 8766), (r"Minut(?:en?)?\b", 1 / 525960)]
BRUCH = {"½": 0.5, "¼": 0.25, "¾": 0.75}
TEIL = re.compile(r"(\d+)?\s*(?:(\d)/(\d)|([½¼¾]))?\s*(" + "|".join(f"(?:{e})" for e, _ in ALTER_EINHEIT) + ")")
GEB_IN_ANGABE = re.compile(r"geb\.\s*(\d{1,2})\.(\d{1,2})\.(\d{4})")


def alter_aus_angabe(text):
    """Altersangabe einer Quelle in Jahren: '75 J. 3 M.', '8 Monate', '23½ J.', '1/2 Stunde', 'ca. 70 J.'.
    Keine Zahl ('infans', 'alt'), unsichere Lesung ('?'), Spannen ('bis 60 J.'), 'Lebensjahr' und
    Totgeburten ergeben None. 'Neugeborenes' zählt als 0."""
    t = (text or "").strip()
    if not t or "?" in t or re.search(r"to(?:dt|d|t)[ -]?geb|bis\s+\d|Lebensjahr|bei der Geburt", t, re.I):
        return None
    if re.search(r"Neugeboren", t, re.I):
        return 0.0
    summe, gefunden = 0.0, False
    for m in TEIL.finditer(t):
        zahl = float(m.group(1)) if m.group(1) else 0.0
        if m.group(2):
            zahl += int(m.group(2)) / int(m.group(3))
        elif m.group(4):
            zahl += BRUCH[m.group(4)]
        if not (m.group(1) or m.group(2) or m.group(4)):
            continue
        faktor = next(f for e, f in ALTER_EINHEIT if re.fullmatch(e, m.group(5)))
        summe += zahl * faktor
        gefunden = True
        if faktor == 1.0 and "(" in t[m.end():]:      # '87 J. (aetatis 87)': Klammer nicht doppelt zählen
            break
    return round(summe, 3) if gefunden else None


def geburt_in_angabe(text):
    m = GEB_IN_ANGABE.search(text or "")
    if not m or "?" in text[m.start():m.end() + 1]:
        return None
    try:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def jahre_zwischen(a, b):
    return round((b - a).days / 365.25, 2)


def geburt_der_person(p, taufen):
    t = datum(p["Taufe"])
    if not t:
        return None, None
    g = geburt_aus_bemerkung(taufen.get(p["Taufe_ID"], {}).get("Bemerkung", ""), t)
    return (g, "Geburt") if g else (t, "Taufe")


def alter_aus_eintrag(p, saetze, tod, geschlecht, zeilen):
    """Ohne Taufe: Geburtstag oder Alter aus dem Sterbeeintrag (Standesamt vor Kirchenbuch)."""
    for s in saetze:
        g = geburt_in_angabe(s.get("Alter", "")) or geburt_in_angabe(s.get("Geburtsdatum_Geburtsort", ""))
        if g and g <= tod:
            zeilen.append(["Horneburg", p["PID"], geschlecht, g.isoformat(), "Sterbeeintrag (Geburtstag)",
                           tod.isoformat(), jahre_zwischen(g, tod), s["ID"]])
            return
        a = alter_aus_angabe(s.get("Alter", ""))
        if a is not None:
            geb = date.fromordinal(tod.toordinal() - round(a * 365.25))   # zurückgerechnet, nur für das Jahrzehnt
            zeilen.append(["Horneburg", p["PID"], geschlecht, geb.isoformat(), "Sterbeeintrag (Alter)",
                           tod.isoformat(), round(a, 2), s["ID"]])
            return


def ds_lebensalter(ziel):
    """Erreichtes Alter je verstorbener Person (Horneburg). Geburt aus der Taufe (bzw. dem dort vermerkten
    Geburtstag), sonst aus der Altersangabe im Sterbeeintrag zurückgerechnet. Standesamt- und Kirchenbuch-
    eintrag desselben Todesfalls, die im OFB nicht verknüpft sind, werden nur einmal gezählt."""
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    kb = {s["ID"]: s for s in lies(HOR / "sterbefaelle.csv")}
    sta = {s["ID"]: s for s in lies(HOR / "standesamt_sterbefaelle.csv")}
    personen = [p for p in hor_ofb("ofb_personen.csv") if p["Tod_ID"]]

    def erster_vorname(p):
        return (p["Vorname"].split() or [""])[0].lower()

    # gleicher Todesfall doppelt (nur Standesamt / nur Kirchenbuch, beide unverknüpft)
    nur_sta = [p for p in personen if "HOR_" not in p["Tod_ID"]]
    nur_kb = [p for p in personen if "STA_" not in p["Tod_ID"] and datum(p["Tod"]) and datum(p["Tod"]).year >= 1874]
    weg = set()
    for s in nur_sta:
        ds = datum(s["Tod"])
        if not ds:
            continue
        for k in nur_kb:
            if k["PID"] in weg or k["Geschlecht"] != s["Geschlecht"] or erster_vorname(k) != erster_vorname(s):
                continue
            if abs((datum(k["Tod"]) - ds).days) <= 3:
                weg.add(k["PID"] if not k["Taufe"] or s["Taufe"] else s["PID"])
                break

    zeilen, ohne = [], 0
    abdeckung = defaultdict(lambda: [0, 0])
    for p in personen:
        if p["PID"] in weg:
            continue
        vorher = len(zeilen)
        ids = [i.strip() for i in p["Tod_ID"].split(",")]
        saetze = [sta[i] for i in ids if i in sta] + [kb[i] for i in ids if i in kb]
        if any(ist_totgeburt(s) for s in saetze):
            continue
        geschlecht = p["Geschlecht"] if p["Geschlecht"] in ("m", "w") else next(
            (s["Geschl"] for s in saetze if s.get("Geschl") in ("m", "w")), "")
        tod = datum(p["Tod"])
        geburt, art = geburt_der_person(p, taufen)
        if not tod:
            ohne += 1
            continue
        if geburt and tod >= geburt:
            zeilen.append(["Horneburg", p["PID"], geschlecht, geburt.isoformat(), art, tod.isoformat(),
                           jahre_zwischen(geburt, tod), ids[0]])
        else:
            alter_aus_eintrag(p, saetze, tod, geschlecht, zeilen)
        z = abdeckung[tod.year // 10 * 10]
        z[0] += 1
        z[1] += len(zeilen) > vorher
        ohne += len(zeilen) == vorher
    schreib(ziel / "sterbealter_abdeckung.csv", ["Ort", "Jahrzehnt", "Verstorbene", "Mit_Alter"],
            [["Horneburg", dz, *v] for dz, v in sorted(abdeckung.items())])
    schreib(ziel / "lebensalter.csv", ["Ort", "PID", "Geschlecht", "Geburt", "Geburt_Art", "Tod", "Alter", "Quelle_ID"], zeilen)
    print(f"Lebensalter: {len(zeilen)} Verstorbene, {ohne} ohne verwertbares Alter, {len(weg)} doppelte Todesfälle zusammengefasst")


def heiratsalter_datteln():
    """Alter aus dem Heiratseintrag ('Alter Br. 26, Braut 22', auch 'Alter Br. 27 J. 6 M. 11 T., Braut …').
    Es gibt noch keine Verknüpfung mit den Taufen. Unsichere Angaben ('56?', '(26) 29 J.', 'Braut Witwe?') zählen nicht."""
    zeilen = []
    pfad = DAT / "heiraten_datteln.csv"
    for h in sorted(lies(pfad) if pfad.exists() else [], key=lambda x: (x["Datum_ISO"], x["ID"])):
        d = datum(h["Datum_ISO"])
        m = re.search(r"Alter Br\.\s*([^,;]+),\s*Braut\s*([^,;]+)", h["Bemerkung"])
        if not d or not m:
            continue
        stand = h["Witwenstand"]
        for rolle, geschl, txt, witw in (("B", "m", m.group(1), r"beide|Bräutigam"), ("F", "w", m.group(2), r"beide|Braut\b")):
            txt = txt.strip()
            verwitwet = re.search(witw, stand, re.I)
            if "(" in txt or (verwitwet and "?" in stand):
                continue
            alter = float(txt) if re.fullmatch(r"\d{2}", txt) else alter_aus_angabe(txt)
            if alter is not None and 12 <= alter <= 90:
                zeilen.append(["Datteln", h["ID"], d.isoformat(), f"{h['ID']}:{rolle}", geschl,
                               "wieder" if verwitwet else "erste", round(alter, 2), "Heiratseintrag (Alter)"])
    return zeilen


def ds_heiratsalter(ziel):
    """Alter bei der Heirat (Horneburg, Ahsen, Datteln siehe heiratsalter_datteln): aus der Taufe, sonst aus der Angabe im Heiratseintrag.
    Ehe = 'wieder', wenn der Eintrag Witwer/Witwe nennt oder die Person im OFB schon früher geheiratet hat."""
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    kb = {h["ID"]: h for h in lies(HOR / "heiraten.csv")}
    sta = {h["ID"]: h for h in lies(HOR / "standesamt_heiraten.csv")}
    zeilen = []
    for p in hor_ofb("ofb_personen.csv"):
        if p["Geschlecht"] not in ("m", "w"):
            continue
        ehen = []
        for hid in re.findall(r"\(([^)]+)\)", p["Heiraten"]):
            h = kb.get(hid) or sta.get(hid)
            d = datum(h["Datum_ISO"]) if h else None
            if d:
                ehen.append((d, hid, h))
        ehen.sort(key=lambda e: (e[0], e[1] not in sta))      # bei gleicher Hochzeit zuerst das Standesamt
        einmal = []
        for e in ehen:                                          # kirchliche und standesamtliche Trauung = eine Ehe
            if not einmal or (e[0] - einmal[-1][0]).days > 60:
                einmal.append(e)
        ehen = einmal
        geburt, art = geburt_der_person(p, taufen)
        for n, (d, hid, h) in enumerate(ehen):
            mann = p["Geschlecht"] == "m"
            if hid in sta:
                angabe = h["Br_Alter_Geb" if mann else "Braut_Alter_Geb"]
                stand = h["Br_Stand" if mann else "Braut_Stand"]
            else:
                angabe = h["Br_Herkunft_Stand" if mann else "Braut_Herkunft_Stand"]
                stand = angabe + "; " + "; ".join(x for x in h["Witwenstand"].split(";")
                                                  if x.strip().startswith("Br " if mann else "Braut "))
            witw = re.search(r"Witwer|schon verheiratet gewesen \(ja\)|vidu" if mann else r"Witwe(?!r)|vidu", stand, re.I)
            ehe = "wieder" if n > 0 or witw else "erste"
            alter, quelle = None, ""
            if geburt and 12 <= (d - geburt).days / 365.25 <= 90:
                alter, quelle = jahre_zwischen(geburt, d), art
            else:
                g = geburt_in_angabe(angabe)
                if g and 12 <= (d - g).days / 365.25 <= 90:
                    alter, quelle = jahre_zwischen(g, d), "Heiratseintrag (Geburtstag)"
                else:
                    teil = angabe.split(";")[-1]
                    a = alter_aus_angabe(teil) if re.search(r"\d", teil) and not re.search(r"seit|vor\s+\d", teil) else None
                    if a is not None and 12 <= a <= 90:
                        alter, quelle = round(a, 2), "Heiratseintrag (Alter)"
            if alter is not None:
                zeilen.append(["Horneburg", hid, d.isoformat(), p["PID"], p["Geschlecht"], ehe, alter, quelle])
    # Ahsen: aus verknüpfter Taufe (ofb_familien.csv), sonst aus geb./Alter in Bemerkung
    if (AHS / "heiraten_ahsen.csv").exists():
        ahs_taufen = {t["ID"]: t for t in lies(AHS / "taufen_ahsen.csv")} if (AHS / "taufen_ahsen.csv").exists() else {}
        ahs_fam = {f["Heirat_ID"]: f for f in lies(AHS / "ofb_familien.csv")} if (AHS / "ofb_familien.csv").exists() else {}
        gesehene_taufen = set()
        for h in sorted(lies(AHS / "heiraten_ahsen.csv"), key=lambda x: (x["Datum_ISO"], x["ID"])):
            d = datum(h["Datum_ISO"])
            if not d:
                continue
            fam = ahs_fam.get(h["ID"], {})
            bem = h.get("Bemerkung", "")
            witw_txt = h.get("Witwenstand", "")
            for rolle, geschl, tfeld in (("B", "m", "Mann_Taufe_ID"), ("F", "w", "Frau_Taufe_ID")):
                mann = rolle == "B"
                tid = fam.get(tfeld, "").strip()
                witw = bool(re.search(
                    r"beide|Bräutigam|Witwer" if mann else r"beide|Braut|Witt?we", witw_txt, re.I
                )) or (tid and tid in gesehene_taufen)
                if tid:
                    gesehene_taufen.add(tid)
                ehe = "wieder" if witw else "erste"
                alter, quelle = None, ""
                if tid and tid in ahs_taufen:
                    td = datum(ahs_taufen[tid]["Datum_ISO"])
                    if td:
                        g = geburt_aus_bemerkung(ahs_taufen[tid].get("Bemerkung", ""), td)
                        ref = g or td
                        if 12 <= (d - ref).days / 365.25 <= 90:
                            alter, quelle = jahre_zwischen(ref, d), ("Geburt" if g else "Taufe")
                if alter is None:
                    mg = re.search(r"geb\.\s*Br:\s*(\d{4}-\d{2}-\d{2})" if mann else r"geb\.\s*(?:Br:[^;,]*,\s*)?Braut:\s*(\d{4}-\d{2}-\d{2})", bem)
                    g = datum(mg.group(1)) if mg else None
                    if g and 12 <= (d - g).days / 365.25 <= 90:
                        alter, quelle = jahre_zwischen(g, d), "Heiratseintrag (Geburtstag)"
                if alter is None:
                    ma = re.search(r"Alter\s+Br:\s*([^,;]+)" if mann else r"Alter\s+(?:Br:[^,;]*,\s*)?Braut:\s*([^,;]+)", bem)
                    if ma and "?" not in ma.group(1):
                        txt = ma.group(1).strip()
                        a = alter_aus_angabe(txt)
                        if a is None and re.fullmatch(r"\d{2}", txt):
                            a = float(txt)
                        if a is not None and 12 <= a <= 90:
                            alter, quelle = round(a, 2), "Heiratseintrag (Alter)"
                if alter is not None:
                    zeilen.append(["Ahsen", h["ID"], d.isoformat(), tid or f"{h['ID']}:{rolle}", geschl, ehe, alter, quelle])
    zeilen += heiratsalter_datteln()
    schreib(ziel / "heiratsalter.csv", ["Ort", "Heirat_ID", "Heirat", "PID", "Geschlecht", "Ehe", "Alter", "Alter_Art"], zeilen)
    print(f"Heiratsalter: {len(zeilen)} Eheschließungen mit Alter")


# ---------------------------------------------------------------- Todesursachen (Horneburg)
ALTERSKLASSEN = [(1, "unter 1 Jahr"), (5, "1–4 Jahre"), (15, "5–14 Jahre"), (50, "15–49 Jahre"), (70, "50–69 Jahre"),
                 (999, "70 Jahre und älter")]
MIN_URSACHEN = 40   # Jahrzehnte mit weniger Einträgen mit Todesursache fehlen (vor 1810 und ab 1910 kaum Angaben)


def altersklasse(a):
    if a is None:
        return "Alter unbekannt"
    return next(n for g, n in ALTERSKLASSEN if a < g)


def ds_todesursachen(ziel):
    """Todesursachen aus den Horneburger Sterbebüchern (ganze Pfarrei, ohne KB014 Aldekerk), zusammengefasst
    nach website/todesursachen_gruppen.csv. Das Standesamt nennt keine Ursache. Alter aus dem Eintrag, sonst
    aus der zugeordneten Taufe, sonst aus dem Standesamtseintrag desselben Todesfalls. „Schwäche“ wird nach
    dem Alter geteilt (unter 1 Jahr: Lebensschwäche, ab 50: Altersschwäche). Totgeburten zählen nicht."""
    gruppen = {z["Ursache"]: z["Gruppe"] for z in lies(WEB / "todesursachen_gruppen.csv")}
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    sta = {s["ID"]: s for s in lies(HOR / "standesamt_sterbefaelle.csv")}
    person = {}
    for p in hor_ofb("ofb_personen.csv"):
        for i in p["Tod_ID"].split(","):
            if i.strip():
                person[i.strip()] = p
    zaehl, abdeckung, gesehen, fehlt = Counter(), defaultdict(lambda: [0, 0]), set(), Counter()
    for s in lies(HOR / "sterbefaelle.csv"):
        if s["Signatur"].startswith("KB014") or ist_totgeburt(s):
            continue
        d = s["Datum_Tod"] or s["Datum_Begraebnis"]
        j = jahr(d)
        schluessel = (d, s["NN"].lower(), s["VN"].lower())
        if not j or schluessel in gesehen:      # 1.2.1866 steht in KB006_3 und KB008_2
            continue
        gesehen.add(schluessel)
        dz = j // 10 * 10
        ursache = s["Todesursache"].strip()
        abdeckung[dz][0] += 1
        if not ursache:
            continue
        abdeckung[dz][1] += 1
        gruppe = gruppen.get(ursache)
        if not gruppe:
            fehlt[ursache] += 1
            gruppe = "noch nicht zugeordnet"
        if gruppe == "Totgeburt":
            continue
        alter = alter_aus_angabe(s["Alter"])
        tod = datum(d)
        if alter is None and tod:
            g = geburt_in_angabe(s["Alter"])
            p = person.get(s["ID"])
            if not g and p:
                g, _ = geburt_der_person(p, taufen)
            if g and g <= tod:
                alter = jahre_zwischen(g, tod)
            elif p:
                alter = next((a for i in p["Tod_ID"].split(",") if i.strip() in sta
                              for a in [alter_aus_angabe(sta[i.strip()]["Alter"])] if a is not None), None)
        if gruppe == "Schwäche":
            gruppe = ("Lebensschwäche (unter 1 Jahr)" if alter is not None and alter < 1 else
                      "Altersschwäche, Alter" if alter is not None and alter >= 50 else "Schwäche (übrige)")
        zaehl[(dz, altersklasse(alter), gruppe)] += 1
    gut = {dz for dz, (_, n) in abdeckung.items() if n >= MIN_URSACHEN}
    schreib(ziel / "todesursachen.csv", ["Ort", "Jahrzehnt", "Altersklasse", "Gruppe", "Anzahl"],
            [["Horneburg", dz, k, g, n] for (dz, k, g), n in sorted(zaehl.items()) if dz in gut])
    schreib(ziel / "todesursachen_abdeckung.csv", ["Ort", "Jahrzehnt", "Sterbeeintraege", "Mit_Ursache"],
            [["Horneburg", dz, *v] for dz, v in sorted(abdeckung.items())])
    for u, n in fehlt.most_common():
        print(f"  Todesursache ohne Gruppe in todesursachen_gruppen.csv: {u} ({n}x)")
    print(f"Todesursachen: {sum(n for (dz, _, _), n in zaehl.items() if dz in gut)} Einträge, "
          f"Jahrzehnte {min(gut)}–{max(gut)}, {sum(fehlt.values())} ohne Gruppe")


def ds_mutter_kind(ziel):
    """Mütter, die kurz vor oder nach ihrem neugeborenen Kind starben (horneburg/mutter_kind_tod.py, jedes Mal
    neu aus den aktuellen Verknüpfungen und Jörgs Entscheidungen berechnet). Überschneidet sich mit den
    Todesursachen (Kindbett, Schwindsucht usw.) und wird dort als eigene Zeile gezeigt."""
    sys.path.insert(0, str(HOR))
    import mutter_kind_tod as mk
    gruppen = {z["Ursache"]: z["Gruppe"] for z in lies(WEB / "todesursachen_gruppen.csv")}
    zaehl = Counter()
    for z in mk.muetter(mk.faelle()):
        ursache = z["Frau_Ursache"].split(" / ")[0].strip()
        gruppe = gruppen.get(ursache, "ohne Angabe") if ursache else "ohne Angabe"
        alter = alter_aus_angabe(z["Frau_Alter"].split(" / ")[0])
        zaehl[(int(z["Frau_Tod"][:4]) // 10 * 10, altersklasse(alter), gruppe, z["Status"])] += 1
    schreib(ziel / "mutter_kind.csv", ["Ort", "Jahrzehnt", "Altersklasse", "Gruppe", "Status", "Anzahl"],
            [["Horneburg", *k, n] for k, n in sorted(zaehl.items())])
    print(f"Mütter um eine Geburt gestorben: {sum(zaehl.values())}")


def ds_berufe(ziel):
    """Berufe nach Jahrzehnt und Geschlecht (horneburg/berufe.py, Zuordnung der Schreibweisen in
    berufe_gruppen.csv). Jede Person zählt je Jahrzehnt einmal mit dem dort am häufigsten genannten Beruf."""
    sys.path.insert(0, str(HOR))
    import berufe
    nennungen = berufe.nennungen()
    pj = berufe.personen_je_jahrzehnt(nennungen)
    zaehl = Counter((r["Jahrzehnt"], r["Geschlecht"], r["Berufsfeld"], r["Beruf"]) for r in pj)
    schreib(ziel / "berufe.csv", ["Ort", "Jahrzehnt", "Geschlecht", "Berufsfeld", "Beruf", "Personen"],
            [["Horneburg", *k, n] for k, n in sorted(zaehl.items())])
    print(f"Berufe: {len(pj)} Person-Jahrzehnte, davon Frauen {sum(1 for r in pj if r['Geschlecht'] == 'w')}")
    return nennungen


def ds_entscheidungen(ziel):
    zeilen = []
    kreis = defaultdict(Counter)
    for ort, ordner in (("Horneburg", HOR), ("Datteln", DAT), ("Ahsen", AHS), ("Oer", OER)):
        n = defaultdict(Counter)
        for datei in ("verknuepfung_vorschlaege.csv", "verknuepfungen_manuell.csv"):
            pfad = ordner / datei
            if not pfad.exists():
                continue
            for z in lies(pfad):
                e = z["Entscheidung"].strip()
                n[z["Typ"]]["Ja" if e == "J" else "Nein" if e in ("N", "VERBOTEN") else "Offen"] += 1
        for t, c in sorted(n.items()):
            kreis[t].update(c)
            zeilen.append([ort, t, c["Offen"], c["Ja"], c["Nein"]])
    for t, c in sorted(kreis.items()):
        zeilen.append(["Kreis", t, c["Offen"], c["Ja"], c["Nein"]])
    schreib(ziel / "entscheidungen.csv", ["Ort", "Typ", "Offen", "Ja", "Nein"], zeilen)


def fortschritt(ordner):
    fertig = defaultdict(set)
    for rel in (Path("agenten/fortschritt.txt"), Path("agenten/heiraten/fortschritt.txt"), Path("agenten/sterbefaelle/fortschritt.txt")):
        p = ordner / rel
        if p.exists():
            for z in p.read_text(encoding="utf-8").splitlines():
                t = z.split()
                if len(t) >= 3 and t[2] == "fertig" and t[1].isdigit():
                    fertig[t[0]].add(int(t[1]))
    return fertig


def bildzahl(ordner, sig):
    p = ordner / "scans" / sig / "index.csv"
    return len(lies(p)) if p.exists() else None


def ds_quellen(ziel):
    eintr = defaultdict(list)    # (ort, signatur) -> Jahre
    for ort, datei, dfeld in (("Horneburg", "taufen.csv", "Datum_ISO"), ("Horneburg", "heiraten.csv", "Datum_ISO"),
                              ("Horneburg", "sterbefaelle.csv", "Datum_Tod")):
        for z in lies(HOR / datei):
            eintr[(ort, z["Signatur"])].append(jahr(z[dfeld]) or jahr(z.get("Datum_Begraebnis")))
    for ort, pfad in (("Datteln", DAT / "taufen_datteln.csv"), ("Datteln", DAT / "heiraten_datteln.csv"),
                      ("Waltrop", WAL / "taufen_waltrop.csv"),
                      ("Ahsen", AHS / "taufen_ahsen.csv"), ("Ahsen", AHS / "heiraten_ahsen_alle.csv"),
                      ("Oer", OER / "taufen_oer.csv"), ("Oer", OER / "heiraten_oer.csv")):
        if pfad.exists():
            for z in lies(pfad):
                eintr[(ort, z["Signatur"])].append(jahr(z["Datum_ISO"]))
    for ort, pfad in (("Waltrop", WAL / "sterbefaelle_waltrop.csv"),
                      ("Ahsen", AHS / "sterbefaelle_ahsen.csv"), ("Oer", OER / "sterbefaelle_oer.csv")):
        if pfad.exists():
            for z in lies(pfad):
                eintr[(ort, z["Signatur"])].append(jahr(sterbedatum(z)))
    sta = {"Sterbefälle": [jahr(z["Datum_Tod_ISO"]) for z in lies(HOR / "standesamt_sterbefaelle.csv")],
           "Heiraten": [jahr(z["Datum_ISO"]) for z in lies(HOR / "standesamt_heiraten.csv")]}
    ordner = {"Horneburg": HOR, "Datteln": DAT, "Waltrop": WAL, "Ahsen": AHS, "Oer": OER}
    fs = {o: fortschritt(p) for o, p in ordner.items()}
    zeilen = []
    for z in lies(WEB / "quellen_stamm.csv"):
        ort, sig = z["Ort"], z["Signatur"]
        jj = sta[z["Art"]] if sig.startswith("Standesamt") else eintr.get((ort, sig), [])
        jj = [j for j in jj if j]
        bilder = z["Bilder"] or (bildzahl(ordner[ort], sig) or "")
        stand = z["Stand"]
        fertig = fs[ort].get(sig, set())
        if stand == "offen" and fertig:
            stand = f"in Arbeit ({len(fertig)} von {bilder} Bildern)" if bilder else f"in Arbeit ({len(fertig)} Bilder)"
        anzahl = len(eintr.get((ort, sig), [])) if not sig.startswith("Standesamt") else len(sta[z["Art"]])
        zeilen.append([ort, sig, z["Art"], z["Zeitraum"], bilder, anzahl or "",
                       min(jj) if jj else "", max(jj) if jj else "", stand, z["Bemerkung"], z["Link"]])
    schreib(ziel / "quellen.csv",
            ["Ort", "Signatur", "Art", "Zeitraum", "Bilder", "Eintraege", "Von", "Bis", "Stand", "Bemerkung", "Link"], zeilen)
    return zeilen


def spannen(zeitraum):
    """Zeitraum laut Matricula als Jahresspannen, z. B. "1734 - 1762 1769 - 1779" -> "1734-1762,1769-1779",
    "1739, 1754" -> "1739-1739,1754-1754"; "ohne Datum" -> ""."""
    return ",".join(f"{a}-{b or a}" for a, b in re.findall(r"(\d{4})(?:\s*-\s*(\d{4}))?", zeitraum or ""))


def ds_quellen_zeit(ziel, quellen):
    """Zeitleiste der Quellen für die Übersicht: nur erfasste Bücher und Bücher in Arbeit (Wunsch Jörg 12/2026),
    gegliedert nach Quellenart -> Band -> Teil. Mischbücher (KB001_1, KB001_2 …) bilden einen Band KB001.
    Spannen = Zeitraum laut Matricula bzw. Register, Von/Bis = Jahre der erfassten Einträge."""
    zeilen = []
    for ort, sig, art, zeitraum, _bilder, anzahl, von, bis, stand, _bem, link in quellen:
        if not (stand == "erfasst" or stand.startswith("in Arbeit")):
            continue
        if sig.startswith("Standesamt"):
            kat, band = "Standesamt", sig
        else:
            kat = ("Abschriften" if sig.startswith("AS") else "Zivilstandsregister" if sig.startswith("ZR")
                   else "Register" if sig.startswith("R") else "Kirchenbücher")
            band = re.sub(r"_\d+$", "", sig)
        zeilen.append([ort, kat, band, sig, art, zeitraum, spannen(zeitraum), von, bis, anzahl, stand, link])
    # Einzelne Einträge aus Kirchenbüchern anderer Pfarreien, die Horneburger Teilbäume verbinden.
    ausw = defaultdict(list)
    for z in lies(HOR / "auswaertige_eintraege.csv"):
        ausw[(f"{z['Ort']} {z['Pfarrei']}", z["Signatur"])].append(z)
    for (pfarrei, sig), ee in sorted(ausw.items()):
        jj = [j for j in (jahr(e["Datum_ISO"]) for e in ee) if j]
        arten = ", ".join(dict.fromkeys({"Taufe": "Taufen", "Heirat": "Heiraten"}.get(e["Art"], e["Art"]) for e in ee))
        link = ee[0]["Link"].split("?")[0]
        zeilen.append(["Horneburg", "Auswärtige Kirchenbücher", pfarrei, sig, arten, "", "",
                       min(jj) if jj else "", max(jj) if jj else "", len(ee), "erfasst", link])
    # Entnazifizierungs- und NS-Akten. Zeitraum der Entnazifizierung = erstes bis letztes Verfahrensdatum in den
    # Texten (Fragebogen bzw. Bescheid „vom …“), gilt für alle Entnazifizierungsakten. NSDAP-Mitgliederkartei (NARA):
    # Zeitraum 1927–1945 laut Jörg 12/2026. Kräftiger Balken = Jahre der datierten Vorgänge in der jeweiligen Akte.
    datiert = re.compile(r"(?:Fragebogen|Bescheid|Antrag)\w* vom \d{1,2}\. \w+ (\d{4})")
    akten = defaultdict(list)
    for z in lies(HOR / "entnazifizierung.csv"):
        akten[z["Signatur"]].append(z)
    def vorgaenge(ee):
        return sorted({int(j) for e in ee for j in datiert.findall(e["Text"])})
    verfahren = [j for sig, ee in akten.items() if not sig.startswith("NARA") for j in vorgaenge(ee)]
    for sig, ee in akten.items():
        if sig.startswith("NARA"):
            art, zeitraum = "NSDAP-Mitgliederkartei", "1927 - 1945"
        else:
            art, zeitraum = "Entnazifizierung", f"{min(verfahren)} - {max(verfahren)}" if verfahren else ""
        jj = vorgaenge(ee)
        zeilen.append(["Horneburg", "Entnazifizierungs- und NS-Akten", sig, sig, art, zeitraum, spannen(zeitraum),
                       min(jj) if jj else "", max(jj) if jj else "", len({e["Taufe_ID"] for e in ee}), "erfasst",
                       ee[0]["Link"]])
    schreib(ziel / "quellen_zeit.csv", ["Ort", "Kategorie", "Band", "Signatur", "Art", "Zeitraum", "Spannen",
                                        "Von", "Bis", "Eintraege", "Stand", "Link"], zeilen)


NETZ_MIN_PERSONEN = 5   # kleinere getrennte Gruppen stehen nicht in der Auswahlliste (nur über die Suche)


def ds_wikitree(ziel):
    """Profildaten nur aus den OFB-Namen und den dort hinterlegten WikiTree-IDs erzeugen."""
    personen = []
    nach_pid = {}
    for p in lies(HOR / "ofb_personen.csv"):
        ids = list(dict.fromkeys(i.strip() for i in p["WikiTree_ID"].split(",") if i.strip()))
        if ids:
            nach_pid[p["PID"]] = ids
            personen.append(dict(nachname=p["Familienname"], vorname=p["Vorname"], profile=ids))
    (ziel / "wikitree.json").write_text(json.dumps(personen, ensure_ascii=False), encoding="utf-8")
    return nach_pid


def netz_speichern(pfad, ort, daten, personen, stamm):
    for pid, person in personen.items():
        stamm[pid] = dict(PID=pid, **{k: person[k] for k in ("Vorname", "Familienname", "Taufe", "Tod", "Heiraten")})
    from ortsstammbaum import erzeugen
    katalog = erzeugen(pfad.parent.parent, ort, daten, personen)
    daten["ortsstammbaeume"] = [g["id"] for g in katalog]
    pfad.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return katalog


def familiennetz(ziel, namen, netznamen, wikitree, stamm):
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, str(HOR / "netzwerk.py"), tmp], capture_output=True, text=True)
        if r.returncode:
            sys.exit("netzwerk.py fehlgeschlagen:\n" + r.stderr)
        daten = json.loads((Path(tmp) / "horneburg-familiennetz.json").read_text(encoding="utf-8"))
    daten["netznamen"] = netznamen
    daten["gruppen"] = netz_gruppen(daten["knoten"], namen, "Horneburg", hor_ofb("ofb_personen.csv"))
    daten["kurz"] = netz_kurznamen(daten["knoten"], lies(HOR / "ofb_personen.csv"), lies(HOR / "ofb_familien.csv"))
    # Ohne Traueintrag belegt ein gemeinsames Kind nur die Elternschaft.
    daten["heiraten"] = {}
    for f in lies(HOR / "ofb_familien.csv"):
        if f["Heirat"]:
            jahr = re.match(r"\d{4}", f["Heirat"])
            daten["heiraten"][f["FID"]] = jahr[0] if jahr else "?"
    daten["lebensdaten"] = netz_lebensdaten()
    daten["lebensjahre"], daten["quellenanzahl"] = personenbelege(ziel, daten["lebensdaten"], wikitree)
    daten["wikitree"] = wikitree
    daten["geschlecht"] = {p["PID"]: p["Geschlecht"] for p in lies(HOR / "ofb_personen.csv")
                           if p["Geschlecht"] in ("m", "w")}
    return netz_speichern(ziel / "familiennetz.json", "Horneburg", daten,
                          {p["PID"]: p for p in lies(HOR / "ofb_personen.csv")}, stamm)


def familiennetz_ahsen(ziel, namen, stamm):
    """Familiennetz für Ahsen aus ahsen/ofb_familien.csv im Aufbau von familiennetz.json.

    Enthalten sind alle Heiraten mit den zugeordneten Kindern. Taufen ohne zugeordnete Heirat der Eltern und
    Sterbefälle fehlen, solange sie nicht verknüpft sind. Beim Aufbau heißen Personen nach ihrer Taufe
    (AHS_KB009-031-03), ohne bekannte Taufe nach Heirat und Rolle (AHS_KB013-032-05:B Bräutigam, :F Braut),
    Familien nach der Heirat. Ausgegeben wird die feste Personen-ID (AHS00001) aus ahsen/pid_register.csv."""
    pfad = AHS / "ofb_familien.csv"
    if not pfad.exists():
        return []
    taufen = {t["ID"]: t for t in lies(AHS / "taufen_ahsen.csv")}
    heiraten = {h["ID"]: h for h in lies(AHS / "heiraten_ahsen.csv")}
    links = {z["ID"]: z["Link"] for datei in ("taufen_ahsen_alle.csv", "heiraten_ahsen_alle.csv")
             for z in lies(AHS / datei)}
    gruende = {(z["Quelle"], z["Ziel"]): z["Grund"] for z in lies(AHS / "verknuepfungen_auto.csv")}
    for z in lies(AHS / "verknuepfungen_manuell.csv"):
        if z["Entscheidung"] == "J":
            gruende[z["Quelle"], z["Ziel"]] = "; ".join(filter(None, (
                z["Grund"], re.sub(r"\[\[([^\]]+)\]\]", r"\1", z["Begruendung"]) or "von Hand bestätigt")))
    personen, familien = {}, []

    def person(pid, geschlecht):
        t = taufen.get(pid)
        return personen.setdefault(pid, dict(
            PID=pid, Taufe=t["Datum_ISO"] if t else "", Tod="", Heiraten="",
            Vorname=t["Kind_Vorname"] if t else "", Familienname=t["Vater_Nachname"] or t["Mutter_Nachname"] if t else "",
            Geschlecht=t["Geschlecht"] if t and t["Geschlecht"] in ("m", "w") else geschlecht,
            namen=[], eltern=None, ehen=[], texte=[]))

    for f in lies(pfad):
        hid = f["Heirat_ID"]
        familie = dict(FID=hid, Heirat_ID=hid, Heirat=f["Heirat"], kinder=[])
        for partner, kuerzel, geschlecht in (("Mann", "B", "m"), ("Frau", "F", "w")):
            quelle = f"{hid}:{kuerzel}"
            pid = f[partner + "_Taufe_ID"] or quelle
            p = person(pid, geschlecht)
            if pid == quelle:
                p["Vorname"], p["Familienname"] = f[partner + "_VN"], f[partner + "_NN"]
            else:
                p["namen"].append((f[partner + "_VN"] + " " + f[partner + "_NN"]).strip())
                p["texte"].append(f"Taufe ({pid}) und Heirat ({hid}) einander zugeordnet: "
                                  + gruende.get((quelle, pid), "ohne Angabe"))
            p["ehen"].append(familie)
            p["Heiraten"] = ", ".join(filter(None, (p["Heiraten"], f["Heirat"])))
            familie[partner] = pid
        for kind in filter(None, (k.strip() for k in f["Kinder_Taufe_IDs"].split(","))):
            p = person(kind, "")
            p["eltern"] = familie
            p["texte"].append(f"Taufe ({kind}) dem Elternpaar der Heirat ({hid}) zugeordnet: "
                              + gruende.get((kind, hid), "ohne Angabe"))
            familie["kinder"].append(kind)
        familien.append(familie)

    # Familien anderer Pfarreien (ahsen/auswaertige_familien.csv): Eltern und Geschwister eines Ahsener Brautpartners,
    # nur zur Verbindung, gestrichelt und nicht mitgezählt. Die Taufe gehört zum Brautpartner in Spalte Person.
    auswaertige, eigene_taufe, ausw_taufen = set(), {}, {}
    if (AHS / "auswaertige_familien.csv").exists():
        alle = {t["ID"]: t for t in lies(DAT / "taufen_datteln.csv")}
        ausw_familien = {}
        for z in lies(AHS / "auswaertige_familien.csv"):
            f = ausw_familien.setdefault(z["FID"], dict(FID=z["FID"], Heirat_ID="", Heirat="", kinder=[]))
            if z["Rolle"] in ("Mann", "Frau"):
                pid = f"{z['FID']}:{'B' if z['Rolle'] == 'Mann' else 'F'}"
                p = person(pid, "m" if z["Rolle"] == "Mann" else "w")
                p["Vorname"], p["Familienname"] = z["VN"], z["NN"]
                p["ehen"].append(f)
                f[z["Rolle"]] = pid
                auswaertige.add(pid)
            else:
                t = ausw_taufen[z["Taufe_ID"]] = alle[z["Taufe_ID"]]
                pid = z["Person"] or z["Taufe_ID"]
                if z["Person"]:
                    p = personen[pid]
                    p["namen"].append(f"{t['Kind_Vorname']} {t['Vater_Nachname']}")
                else:
                    p = person(pid, t["Geschlecht"])
                    p["Vorname"], p["Familienname"] = t["Kind_Vorname"], t["Vater_Nachname"]
                    auswaertige.add(pid)
                p["Taufe"] = t["Datum_ISO"]
                p["eltern"] = f
                eigene_taufe[pid] = t["ID"]
                f["kinder"].append(pid)
            stand = "Vorschlag, noch nicht bestätigt: " if z["Status"] == "vorschlag" else ""
            p["texte"].append(stand + re.sub(r"\[\[([^\]]+)\]\]", r"(\1)", z["Begruendung"]))
        familien += ausw_familien.values()
        auswaertige |= set(ausw_familien)

    # WikiTree-IDs von Hand, Erwaehnung wie in Horneburg: T:<Taufe>:K, H:<Heirat>:B/:F. Andere Rollen (z. B.
    # H:<Heirat>:F:Mutter) und noch nicht verknüpfte Taufen haben im Netz keine eigene Person und fehlen hier.
    rollen = {f"H:{f['FID']}:{k}": f[partner] for f in familien for partner, k in (("Mann", "B"), ("Frau", "F"))}
    rollen |= {f"T:{pid}:K": pid for pid in personen if pid in taufen}
    wikitree = defaultdict(list)
    if (AHS / "wikitree_ids_manuell.csv").exists():
        for z in lies(AHS / "wikitree_ids_manuell.csv"):
            pid = rollen.get(z["Erwaehnung"])
            if pid and z["WikiTree_ID"] not in wikitree[pid]:
                wikitree[pid].append(z["WikiTree_ID"])

    taufe_von = {pid: pid for pid in personen if pid in taufen}
    lebensdaten = {}
    for pid, p in personen.items():
        if pid in taufen:
            bemerkung, tag = taufen[pid]["Bemerkung"], datum(p["Taufe"])
            geburt = geburt_aus_bemerkung(bemerkung, tag) if tag else geburt_in_angabe(bemerkung)
            lebensdaten[pid] = [geburt.isoformat() if geburt else "", p["Taufe"], ""]
        elif pid in eigene_taufe:
            lebensdaten[pid] = ["", p["Taufe"], ""]
    register = ahsen_pids()
    feste_id = {pid: register[f"T:{pid}:K" if pid in taufen or pid in ausw_taufen else f"H:{pid}"] for pid in personen}
    return ortsnetz_ausgeben(ziel, namen, stamm, "Ahsen", personen, familien, taufen=taufen, heiraten=heiraten, links=links,
                             taufe_von=taufe_von, lebensdaten=lebensdaten, feste_id=feste_id, register=register,
                             wikitree=wikitree, auswaertige=auswaertige, eigene_taufe=eigene_taufe, ausw_taufen=ausw_taufen)


def familiennetz_oer(ziel, namen, stamm):
    """Familiennetz für Oer aus oer/ofb_personen.csv und oer/ofb_familien.csv (oer/ofb_link.py).

    Anders als in Ahsen gibt es auch Familien ohne Heiratseintrag (Geschwistertaufen mit gleichen Eltern) und Kinder,
    deren Taufe fehlt, weil ihr Heiratseintrag die Eltern nennt. Sterbefälle stehen bei der Person,
    wenn oer/tod_link.py sie zugeordnet hat."""
    pfad = OER / "ofb_personen.csv"
    if not pfad.exists():
        return []
    taufen = {t["ID"]: t for t in lies(OER / "taufen_oer.csv")}
    heiraten = {h["ID"]: h for h in lies(OER / "heiraten_oer.csv")}
    tote = {s["ID"]: s for s in lies(OER / "sterbefaelle_oer.csv")}
    links = {i: z["Link"] for q in (taufen, heiraten, tote) for i, z in q.items()}
    for datei, quelle in (("taufen", taufen), ("heiraten", heiraten), ("sterbefaelle", tote)):   # zweite Ausfertigungen am Haupteintrag nennen
        for z in lies(OER / f"{datei}_oer_dubletten.csv"):
            haupt = quelle[z["Haupteintrag"]]
            haupt["Weitere_Quellen"] = ",".join(filter(None, (haupt.get("Weitere_Quellen"), z["ID"])))
    register = {z["Erwaehnung"]: z["PID"] for z in lies(OER / "pid_register.csv")}
    personen, taufe_von, lebensdaten, tod_von = {}, {}, {}, {}
    for z in lies(pfad):
        pid = z["PID"]
        personen[pid] = dict(PID=pid, Taufe=z["Taufe"], Tod=z["Tod"], Heiraten="", Vorname=z["Vorname"], Familienname=z["Familienname"],
                             Geschlecht=z["Geschlecht"], namen=[n for n in z["Weitere_Namen"].split(" | ") if n],
                             eltern=None, ehen=[], texte=[])
        if z["Taufe_ID"]:
            taufe_von[pid] = z["Taufe_ID"]
            tag = z["Taufe"] if datum(z["Taufe"]) else ""
            lebensdaten[pid] = [z["Geburt"], tag, ""]
        if z["Tod_ID"]:
            tod_von[pid] = tote[z["Tod_ID"]]
            lebensdaten[pid] = lebensdaten.get(pid, ["", "", ""])[:2] + [tod_von[pid]["Datum_Tod"] if datum(tod_von[pid]["Datum_Tod"]) else ""]
    familien = []
    for z in lies(OER / "ofb_familien.csv"):
        kinder = [k for k in z["Kinder_PIDs"].split(",") if k]
        familie = dict(FID=z["FID"], Heirat_ID=z["Heirat_ID"], Heirat=z["Heirat"], Mann=z["Mann_PID"], Frau=z["Frau_PID"], kinder=kinder)
        familien.append(familie)
        for pid in (z["Mann_PID"], z["Frau_PID"]):
            p = personen[pid]
            p["ehen"].append(familie)
            p["Heiraten"] = ", ".join(filter(None, (p["Heiraten"], z["Heirat"])))
        for k in kinder:
            personen[k]["eltern"] = familie
    text = {"Heirat->Taufe": "Heirat ({q}) und Taufe ({z}) einander zugeordnet", "Taufe->Heirat": "Taufe ({q}) dem Elternpaar der Heirat ({z}) zugeordnet",
            "Eltern->Heirat": "Die im Heiratseintrag ({q}) genannten Eltern sind das Brautpaar der Heirat ({z})",
            "Geschwister": "Geschwister nach den Einträgen {q} und {z}", "Heirat->Heirat": "Mehrere Ehen derselben Person ({z} und {q})",
            "Tod->Person": "Sterbefall ({q}) dieser Person zugeordnet"}
    zuordnungen = [(z, z["Grund"]) for z in lies(OER / "verknuepfungen_auto.csv")]
    zuordnungen += [(z, z["Begruendung"] or "von Hand bestätigt") for z in lies(OER / "verknuepfungen_manuell.csv") if z["Entscheidung"] == "J"]
    for z, grund in zuordnungen:
        q, ziel_id = z["Quelle"], z["Ziel"]
        pid = register.get(f"H:{q}" if re.search(r":[BF]$", q) else f"S:{q}:T" if z["Typ"] == "Tod->Person" else f"T:{q}:K")
        if pid in personen:
            personen[pid]["texte"].append(text[z["Typ"]].format(q=q.split(":")[0], z=ziel_id.split(":")[0]) + ": "
                                          + re.sub(r"\[\[([^\]]+)\]\]", r"\1", grund))
    return ortsnetz_ausgeben(ziel, namen, stamm, "Oer", personen, familien, taufen=taufen, heiraten=heiraten, links=links,
                             taufe_von=taufe_von, lebensdaten=lebensdaten, feste_id={p: p for p in personen}, register=register, tod_von=tod_von)


def familiennetz_datteln(ziel, namen, stamm):
    """Familiennetz für Datteln aus datteln/ofb_personen.csv und datteln/ofb_familien.csv (datteln/ofb_link.py)."""
    pfad = DAT / "ofb_personen.csv"
    if not pfad.exists():
        return []
    taufen = {t["ID"]: t for t in lies(DAT / "taufen_datteln.csv")}
    heiraten = {h["ID"]: h for h in lies(DAT / "heiraten_datteln.csv")} if (DAT / "heiraten_datteln.csv").exists() else {}
    tote = {s["ID"]: s for s in lies(DAT / "sterbefaelle_datteln.csv")} if (DAT / "sterbefaelle_datteln.csv").exists() else {}
    links = {i: z["Link"] for q in (taufen, heiraten, tote) for i, z in q.items()}
    for datei in ("taufen_datteln_alle.csv", "heiraten_datteln_alle.csv"):
        if (DAT / datei).exists():
            for z in lies(DAT / datei):
                links.setdefault(z["ID"], z["Link"])
    for datei, quelle in (("taufen", taufen), ("heiraten", heiraten), ("sterbefaelle", tote)):
        dub = DAT / f"{datei}_datteln_dubletten.csv"
        if dub.exists():
            for z in lies(dub):
                haupt = quelle[z["Haupteintrag"]]
                bisher = [x.strip() for x in (haupt.get("Weitere_Quellen") or "").split(",") if x.strip()]
                if z["ID"] not in bisher:
                    bisher.append(z["ID"])
                    haupt["Weitere_Quellen"] = ",".join(bisher)
    register = {z["Erwaehnung"]: z["PID"] for z in lies(DAT / "pid_register.csv")}
    personen, taufe_von, lebensdaten, tod_von = {}, {}, {}, {}
    for z in lies(pfad):
        pid = z["PID"]
        personen[pid] = dict(PID=pid, Taufe=z["Taufe"], Tod=z["Tod"], Heiraten="", Vorname=z["Vorname"], Familienname=z["Familienname"],
                             Geschlecht=z["Geschlecht"], namen=[n for n in z["Weitere_Namen"].split(" | ") if n],
                             eltern=None, ehen=[], texte=[])
        if z["Taufe_ID"]:
            taufe_von[pid] = z["Taufe_ID"]
            tag = z["Taufe"] if datum(z["Taufe"]) else ""
            lebensdaten[pid] = [z["Geburt"], tag, ""]
        if z["Tod_ID"] and z["Tod_ID"] in tote:
            tod_von[pid] = tote[z["Tod_ID"]]
            lebensdaten[pid] = lebensdaten.get(pid, ["", "", ""])[:2] + [tod_von[pid]["Datum_Tod"] if datum(tod_von[pid]["Datum_Tod"]) else ""]
    familien = []
    for z in lies(DAT / "ofb_familien.csv"):
        kinder = [k for k in z["Kinder_PIDs"].split(",") if k]
        familie = dict(FID=z["FID"], Heirat_ID=z["Heirat_ID"], Heirat=z["Heirat"], Mann=z["Mann_PID"], Frau=z["Frau_PID"], kinder=kinder)
        familien.append(familie)
        for pid in (z["Mann_PID"], z["Frau_PID"]):
            p = personen[pid]
            p["ehen"].append(familie)
            p["Heiraten"] = ", ".join(filter(None, (p["Heiraten"], z["Heirat"])))
        for k in kinder:
            personen[k]["eltern"] = familie
    text = {"Heirat->Taufe": "Heirat ({q}) und Taufe ({z}) einander zugeordnet", "Taufe->Heirat": "Taufe ({q}) dem Elternpaar der Heirat ({z}) zugeordnet",
            "Eltern->Heirat": "Die im Heiratseintrag ({q}) genannten Eltern sind das Brautpaar der Heirat ({z})",
            "Geschwister": "Geschwister nach den Einträgen {q} und {z}", "Heirat->Heirat": "Mehrere Ehen derselben Person ({z} und {q})",
            "Tod->Person": "Sterbefall ({q}) dieser Person zugeordnet"}
    zuordnungen = [(z, z["Grund"]) for z in lies(DAT / "verknuepfungen_auto.csv")]
    if (DAT / "verknuepfungen_manuell.csv").exists():
        zuordnungen += [(z, z["Begruendung"] or "von Hand bestätigt") for z in lies(DAT / "verknuepfungen_manuell.csv") if z["Entscheidung"] == "J"]
    for z, grund in zuordnungen:
        q, ziel_id = z["Quelle"], z["Ziel"]
        pid = register.get(f"H:{q}" if re.search(r":[BF]$", q) else f"S:{q}:T" if z["Typ"] == "Tod->Person" else f"T:{q}:K")
        if pid in personen:
            personen[pid]["texte"].append(text[z["Typ"]].format(q=q.split(":")[0], z=ziel_id.split(":")[0]) + ": "
                                          + re.sub(r"\[\[([^\]]+)\]\]", r"\1", grund))
    return ortsnetz_ausgeben(ziel, namen, stamm, "Datteln", personen, familien, taufen=taufen, heiraten=heiraten, links=links,
                             taufe_von=taufe_von, lebensdaten=lebensdaten, feste_id={p: p for p in personen}, register=register, tod_von=tod_von)


def ortsnetz_ausgeben(ziel, namen, stamm, ort, personen, familien, *, taufen, heiraten, links, taufe_von, lebensdaten, feste_id,
                      register, wikitree=None, auswaertige=(), eigene_taufe=None, ausw_taufen=None, tod_von=None):
    """Gemeinsamer Teil der Netze von Ahsen und Oer: Lage der Knoten, Personenkarten mit Quellen, Druckvorlagen.

    personen und familien verweisen über die Schlüssel von personen aufeinander, feste_id gibt die ID der Ausgabe an.
    taufe_von: Person -> eigene Taufe am Ort, eigene_taufe: Person -> Taufe in einer anderen Pfarrei (ausw_taufen).
    tod_von: Person -> Sterbeeintrag."""
    sys.path.insert(0, str(HOR))
    from netzwerk import netz_berechnen
    wikitree, eigene_taufe, ausw_taufen = wikitree or {}, eigene_taufe or {}, ausw_taufen or {}
    tod_von = tod_von or {}
    anzeige = {pid: (p["Vorname"] + " " + p["Familienname"]).strip() or "Name unbekannt" for pid, p in personen.items()}
    datensaetze = {pid: ("INDI", defaultdict(list, NAME=[anzeige[pid]])) for pid in personen}
    for f in familien:
        datensaetze[f["FID"]] = ("FAM", defaultdict(list, HUSB=[f["Mann"]], WIFE=[f["Frau"]], CHIL=f["kinder"]))
    for k in auswaertige:
        datensaetze[k][1]["_AUSW"] = ["J"]
    daten = netz_berechnen(datensaetze)[3]
    daten["netznamen"] = {}
    daten["wikitree"] = {pid: ids for pid, ids in wikitree.items() if ids}
    daten["gruppen"] = netz_gruppen(daten["knoten"], namen, ort, personen.values())
    daten["kurz"] = netz_kurznamen(daten["knoten"], personen.values(), familien)
    daten["heiraten"] = {f["FID"]: f["Heirat"][:4] or "?" for f in familien if ort == "Ahsen" or f["Heirat_ID"]}
    daten["geschlecht"] = {pid: p["Geschlecht"] for pid, p in personen.items() if p["Geschlecht"]}
    daten["lebensdaten"] = lebensdaten

    def quelle(id_, art, tag):
        if id_ in ausw_taufen:
            return dict(art=art, ort="Datteln", datum=tag, link=ausw_taufen[id_]["Link"])
        q = dict(art=art, ort=ort, datum=tag, link=links[id_])
        if art == "Taufe" and lebensdaten.get(id_, [""])[0]:
            q["geburt"] = lebensdaten[id_][0]
        return q

    def angehoerige(pid, p):
        reihe = []
        if p["eltern"]:
            reihe += [(p["eltern"]["Mann"], "Vater"), (p["eltern"]["Frau"], "Mutter")]
            reihe += [(k, "Geschwister") for k in p["eltern"]["kinder"] if k != pid]
        for f in p["ehen"]:
            reihe.append((f["Frau"] if f["Mann"] == pid else f["Mann"], "Ehepartner"))
            reihe += [(k, "Kind") for k in f["kinder"]]
        return [dict(id=feste_id[i], name=anzeige[i], rolle=rolle, daten=lebensdaten.get(i, [])) for i, rolle in dict.fromkeys(reihe)]

    daten["lebensjahre"], daten["quellenanzahl"] = {}, {}
    pakete = defaultdict(dict)
    for pid, p in personen.items():
        belege = {}
        eintraege = [(taufen[taufe_von[pid]], "Taufe")] if pid in taufe_von else []
        if pid in eigene_taufe:
            belege[eigene_taufe[pid]] = quelle(eigene_taufe[pid], "Taufe", p["Taufe"])
        eintraege += [(heiraten[f["Heirat_ID"]], "Heirat") for f in p["ehen"] if f["Heirat_ID"] in heiraten]
        for z, art in eintraege:
            for id_ in (z["ID"], *filter(None, (i.strip() for i in (z.get("Weitere_Quellen") or "").split(",")))):
                belege[id_] = quelle(id_, art, z["Datum_ISO"])
        if s := tod_von.get(pid):
            for id_ in (s["ID"], *filter(None, (s.get("Weitere_Quellen") or "").split(","))):
                belege[id_] = quelle(id_, "Tod" if s["Datum_Tod"] else "Begräbnis", s["Datum_Tod"] or s["Datum_Begraebnis"])
                if s["Datum_Tod"] and s["Datum_Begraebnis"] and id_ == s["ID"]:
                    belege[id_]["beisetzung"] = s["Datum_Begraebnis"]
        eigene = list(belege)
        weitere = {}
        for f in p["ehen"]:
            for kind in f["kinder"]:
                taufe = eigene_taufe.get(kind) or taufe_von.get(kind)
                if taufe:
                    weitere[taufe] = "Kind · " + anzeige[kind]
                    belege[taufe] = quelle(taufe, "Taufe", personen[kind]["Taufe"])
                else:   # Taufe nicht gefunden: der Heiratseintrag des Kindes nennt die Eltern
                    for ehe in personen[kind]["ehen"]:
                        if ehe["Heirat_ID"]:
                            weitere[ehe["Heirat_ID"]] = "Heirat des Kindes · " + anzeige[kind]
                            belege[ehe["Heirat_ID"]] = quelle(ehe["Heirat_ID"], "Heirat", ehe["Heirat"])
        if p["eltern"] and p["eltern"]["Heirat_ID"] in heiraten:
            belege.setdefault(p["eltern"]["Heirat_ID"], quelle(p["eltern"]["Heirat_ID"], "Heirat", p["eltern"]["Heirat"]))
        zeitraum = belegte_jahre(lebensdaten.get(pid, [""])[0],
                                 [(belege[i]["art"], belege[i]["datum"]) for i in eigene])
        if zeitraum:
            daten["lebensjahre"][pid] = zeitraum
        daten["quellenanzahl"][pid] = [len(belege), len(weitere)]
        eintrag = dict(name=anzeige[pid], daten=lebensdaten.get(pid, []), auswaertig=pid in auswaertige,
                       familie=angehoerige(pid, p), eigene=eigene, weitere=weitere, texte=p["texte"], quellen=belege)
        andere = [n for n in dict.fromkeys(p["namen"]) if n and n != anzeige[pid]]
        if andere:
            eintrag["weitereNamen"] = andere
        if wikitree.get(pid):
            eintrag["wikitree"] = wikitree[pid]
        pakete[feste_id[pid][:-2]][feste_id[pid]] = eintrag   # AHS00123 -> AHS001.json
    ordner = ziel / "personen"
    ordner.mkdir(exist_ok=True)
    for gruppe, paket in pakete.items():
        (ordner / (gruppe + ".json")).write_text(
            json.dumps(paket, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for k in daten["knoten"]:
        k[0] = feste_id.get(k[0], k[0])
    for feld in ("wikitree", "geschlecht", "lebensdaten", "lebensjahre", "quellenanzahl"):
        daten[feld] = {feste_id[pid]: wert for pid, wert in daten[feld].items()}
    # Taufe oder Heirat mit Rolle -> feste ID: für die Suche nach einem Eintrag und für Links aus der Zeit davor
    eintraege = {k[2:].removesuffix(":K"): pid for k, pid in register.items() if re.fullmatch(r"T:[^:]+:K|H:[^:]+:[BF]", k)}
    daten["eintraege"] = eintraege
    (ziel / f"{ort.lower()}_eintraege.json").write_text(json.dumps(eintraege, separators=(",", ":")), encoding="utf-8")
    # Liste „WikiTree-Links“ um die Profile dieses Orts ergänzen
    pfad = ziel / "wikitree.json"
    liste = json.loads(pfad.read_text(encoding="utf-8"))
    liste += [dict(Ort=ort, nachname=personen[pid]["Familienname"], vorname=personen[pid]["Vorname"], profile=ids)
              for pid, ids in wikitree.items() if ids]
    pfad.write_text(json.dumps(liste, ensure_ascii=False), encoding="utf-8")
    return netz_speichern(ziel / f"familiennetz_{ort.lower()}.json", ort, daten,
                          {feste_id[pid]: p for pid, p in personen.items()}, stamm)


def eigene_jahre(geburt, eintraege):
    """Nur eigene Ereignisse begrenzen die Lebenszeit. Ein Begräbnis kann im Folgejahr liegen."""
    jahre = set()
    todesjahre = set()
    for art, tag in [("Geburt", geburt), *eintraege]:
        if art not in ("Geburt", "Taufe", "Heirat", "Tod") or not re.match(r"^\d{4}(?:-|$)", tag or ""):
            continue
        jahr = int(tag[:4])
        (todesjahre if art == "Tod" else jahre).add(jahr)
    if len(todesjahre) == 1 and (not jahre or max(jahre) <= min(todesjahre)):
        jahre.update(todesjahre)
    return jahre


def belegte_jahre(geburt, eintraege):
    jahre = eigene_jahre(geburt, eintraege)
    return [min(jahre), max(jahre)] if jahre else None



def zeitungsbelege(eigene_quellen):
    """Zeitungsfunde über eigene Kirchenbuch- oder Standesamtseinträge zuordnen."""
    ordner = HOR / "zeitung"
    zuordnungen = defaultdict(list)
    for zeile in lies(ordner / "website_zuordnungen.csv"):
        zuordnungen[zeile["Anzeige_ID"]].append(zeile["Quellen_ID"])
    belege = defaultdict(dict)
    for zeile in (ordner / "zeitungsfunde.jsonl").read_text(encoding="utf-8-sig").splitlines():
        fund = json.loads(zeile)
        ids = zuordnungen.pop(fund["id"], [])
        if not ids:
            continue
        link = fund["ddb_link_muster_ungeprueft"]
        if not re.fullmatch(r"https://www\.deutsche-digitale-bibliothek\.de/newspaper/item/[A-Z0-9]+\?issuepage=[1-9][0-9]*", link):
            raise ValueError(f"Ungültiger Zeitungslink: {fund['id']}")
        titel = re.sub(r"\. \d{4}-\d{4}$", "", fund["zeitung"].split(" : ", 1)[0])
        beleg = dict(titel=titel, datum=fund["erscheinungsdatum"], seite=fund["seite"], link=link)
        for id_ in ids:
            if id_ not in eigene_quellen:
                raise ValueError(f"Kein OFB-Eintrag für Zeitungsfund {fund['id']}: {id_}")
            for pid in eigene_quellen[id_]:
                belege[pid].setdefault(link, beleg)
    if zuordnungen:
        raise ValueError(f"Fehlende Zeitungsfunde: {', '.join(zuordnungen)}")
    return {pid: sorted(nach_link.values(), key=lambda b: (b["datum"], b["titel"], b["seite"]))
            for pid, nach_link in belege.items()}


def horneburg_gedcom(quellen):
    # Der GEDCOM-Export trennt die eigene auswärtige Taufe von Erwähnungen
    # als Elternteil. Offene Zuordnungsvorschläge bleiben unberücksichtigt.
    eigene_taufen = defaultdict(list)
    ged_namen = defaultdict(list)
    taufe = False
    texte = defaultdict(list)
    pid = None
    fortsetzung = False
    for zeile in (HOR / "horneburg_ofb.ged").read_text(encoding="utf-8-sig").splitlines():
        if zeile.startswith("0 "):
            pid = zeile.split("@")[1] if zeile.endswith("@ INDI") else None
            taufe = False
        if pid and zeile.startswith("1 "):
            taufe = zeile == "1 CHR"
        if pid and zeile.startswith("1 NAME "):
            ged_namen[pid].append(zeile[7:].replace("/", "").strip())
        if pid and taufe and zeile.startswith("3 NOTE "):
            treffer = re.search(r"\(ID ([^()]+)\)$", zeile)
            if treffer and treffer[1] in quellen:
                eigene_taufen[pid].append(treffer[1])
        if pid and zeile.startswith("1 NOTE Identifizierung: "):
            texte[pid].append(zeile.removeprefix("1 NOTE Identifizierung: "))
            fortsetzung = True
        elif fortsetzung and zeile.startswith("2 CONC "):
            texte[pid][-1] += zeile[7:]
        else:
            fortsetzung = False

    return eigene_taufen, ged_namen, texte


def personenbelege(ziel, lebensdaten, wikitree):
    """Personendetails getrennt vom Netz laden, je Datei höchstens 100 Personen."""
    quellen = {}
    for datei, art in (("taufen", "Taufe"), ("heiraten", "Heirat"), ("sterbefaelle", "Tod"),
                       ("standesamt_heiraten", "Heirat"), ("standesamt_sterbefaelle", "Tod"),
                       ("auswaertige_eintraege", "Eintrag")):
        for r in lies(HOR / (datei + ".csv")):
            typ = r.get("Art", art)
            tag = r.get("Datum_ISO") or r.get("Datum_Tod") or r.get("Datum_Tod_ISO")
            if not tag and r.get("Datum_Begraebnis"):
                tag, typ = r["Datum_Begraebnis"], "Begräbnis"
            ort = "Standesamt Waltrop" if "Band" in r else r.get("Ort", "Horneburg")
            # Einzelne ältere Bemerkungen enthalten ein unmaskiertes Trennzeichen.
            link = (r.get(None) or [r["Link"]])[-1]
            q = dict(art=typ, ort=ort, datum=tag or "", link=link)
            if "Band" in r:
                q["band"] = r["Band"]
            if datei == "taufen":
                tauftag = datum(tag)
                geburt = (geburt_aus_bemerkung(r["Bemerkung"], tauftag) if tauftag
                          else geburt_in_angabe(r["Bemerkung"]))
            else:
                geburt = geburt_in_angabe(r.get("Geburtsdatum_Geburtsort")) or geburt_in_angabe(r.get("Alter"))
            if geburt:
                q["geburt"] = geburt.isoformat()
            for feld, spalte in (("beisetzung", "Datum_Begraebnis"), ("sterbeort", "Sterbeort"),
                                 ("wohnsitz", "Wohnort"), ("stand", "Stand_Beruf"),
                                 ("stand_ort", "Stand_Beruf_Ort"), ("todesursache", "Todesursache")):
                if r.get(spalte):
                    q[feld] = r[spalte]
            if datei == "heiraten" and re.match(r"\s*Proklamation", r["Bemerkung"]):
                q["proklamation"] = True
            quellen[r["ID"]] = q

    for r in lies(DAT / "taufen_datteln.csv"):
        quellen.setdefault(r["ID"], dict(art="Taufe", ort="Datteln", datum=r["Datum_ISO"], link=r["Link"]))

    eigene_taufen, ged_namen, texte = horneburg_gedcom(quellen)

    personen = {p["PID"]: p for p in lies(HOR / "ofb_personen.csv")}
    familien = {f["FID"]: f for f in lies(HOR / "ofb_familien.csv")}
    namen = {pid: (p["Vorname"] + " " + p["Familienname"]).strip() or "Name unbekannt"
             for pid, p in personen.items()}

    def angehoeriger(pid, rolle):
        return dict(id=pid, name=namen[pid], rolle=rolle, daten=lebensdaten.get(pid, []))

    def angehoerige(p):
        pid = p["PID"]
        angehoerige = []
        eltern = familien.get(p["Eltern_Familie"])
        if eltern:
            for spalte, rolle in (("Mann", "Vater"), ("Frau", "Mutter")):
                if eltern[spalte]:
                    angehoerige.append(angehoeriger(eltern[spalte], rolle))
            for kind in filter(None, eltern["Kinder"].split(", ")):
                if kind != pid:
                    angehoerige.append(angehoeriger(kind, "Geschwister"))
        for fid in filter(None, p["Ehe_Familien"].split(", ")):
            familie = familien[fid]
            partner = familie["Frau"] if familie["Mann"] == pid else familie["Mann"]
            if partner and partner != pid:
                heiraten = re.findall(r"\(([^)]+)\)", familie["Heirat"])
                verheiratet = any(i in quellen and not quellen[i].get("proklamation") for i in heiraten)
                rolle = "Ehepartner" if verheiratet else "Weiterer Elternteil" if familie["Kinder"] else "Partner im OFB"
                angehoerige.append(angehoeriger(partner, rolle))
            for kind in filter(None, familie["Kinder"].split(", ")):
                if kind != pid:
                    angehoerige.append(angehoeriger(kind, "Kind"))
        return list({(a["id"], a["rolle"]): a for a in angehoerige}.values())

    # Tauf-IDs bleiben auch bei einer Neunummerierung der Personen stabil.
    getaufte = {p["Taufe_ID"]: pid for pid, p in personen.items() if p["Taufe_ID"]}
    akten = defaultdict(list)
    for zeile in lies(HOR / "entnazifizierung.csv"):
        pid = getaufte[zeile["Taufe_ID"]]
        if lebensdaten[pid][0] != zeile["Geburt"]:
            raise ValueError(f"Geburtsdatum der Entnazifizierungsakte prüfen: {zeile['Taufe_ID']}")
        akten[pid].append(dict(text=zeile["Text"], signatur=zeile["Signatur"],
                               bilder=zeile["Bilder"], link=zeile["Link"]))
    eigene_quellen = defaultdict(set)
    for pid, person in personen.items():
        eigene_ids = [person["Taufe_ID"], *person["Tod_ID"].split(", "),
                      *re.findall(r"\(([^)]+)\)", person["Heiraten"])]
        for id_ in filter(None, eigene_ids):
            eigene_quellen[id_].add(pid)
    zeitungen = zeitungsbelege(eigene_quellen)
    pakete = defaultdict(dict)
    zeitraeume = {}
    quellenanzahl = {}
    for pid, p in personen.items():
        eigene = [p["Taufe_ID"], *re.findall(r"\(([^)]+)\)", p["Heiraten"]), *p["Tod_ID"].split(", ")]
        eigene.extend(eigene_taufen[pid])
        for fid in filter(None, p["Ehe_Familien"].split(", ")):
            eigene.extend(re.findall(r"\(([^)]+)\)", familien[fid]["Heirat"]))
        eigene = list(dict.fromkeys(i for i in eigene if i))
        zeitraum = belegte_jahre(lebensdaten.get(pid, [""])[0],
                                 [(quellen[i]["art"], quellen[i]["datum"]) for i in eigene])
        if zeitraum:
            zeitraeume[pid] = zeitraum
        weitere = {i: "Auswärtiger Eintrag" for i in p["Auswaertige_Eintraege"].split(", ") if i}
        for fid in filter(None, p["Ehe_Familien"].split(", ")):
            for kind in filter(None, familien[fid]["Kinder"].split(", ")):
                k = personen[kind]
                name = (k["Vorname"] + " " + k["Familienname"]).strip() or kind
                if k["Taufe_ID"]:
                    weitere[k["Taufe_ID"]] = "Kind · " + name
                else:
                    for i in filter(None, k["Tod_ID"].split(", ")):
                        weitere[i] = "Kind · " + name
        for i in eigene:
            weitere.pop(i, None)
        refs = {i for t in texte[pid] for i in re.findall(r"\(([^()]+)\)", t) if i in quellen}
        ids = sorted(set(eigene) | weitere.keys() | refs)
        gesamt = len(ids) + len({a["signatur"] for a in akten.get(pid, [])}) + len(zeitungen.get(pid, []))
        quellenanzahl[pid] = [gesamt, len(weitere)]
        pakete[pid[:-2]][pid] = dict(name=namen[pid], daten=lebensdaten.get(pid, []),
                                       auswaertig=p["Auswaertig"] == "J", familie=angehoerige(p),
                                       eigene=eigene, weitere=weitere, texte=texte[pid],
                                       quellen={i: quellen[i] for i in ids})
        if len(ged_namen[pid]) > 1:
            pakete[pid[:-2]][pid]["weitereNamen"] = ged_namen[pid][1:]
        if pid in zeitungen:
            pakete[pid[:-2]][pid]["zeitungen"] = zeitungen[pid]
        if pid in akten:
            pakete[pid[:-2]][pid]["akten"] = akten[pid]
        if pid in wikitree:
            pakete[pid[:-2]][pid]["wikitree"] = wikitree[pid]
    ordner = ziel / "personen"
    ordner.mkdir(exist_ok=True)
    for gruppe, paket in pakete.items():
        (ordner / (gruppe + ".json")).write_text(
            json.dumps(paket, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return zeitraeume, quellenanzahl


def netz_lebensdaten():
    """Belegte Geburt, ersatzweise gekennzeichnete Taufe, und Tod je Personen-ID."""
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    sterbefaelle = {s["ID"]: s for datei in ("sterbefaelle.csv", "standesamt_sterbefaelle.csv")
                   for s in lies(HOR / datei)}
    daten = {}
    for p in lies(HOR / "ofb_personen.csv"):
        geburt, art = geburt_der_person(p, taufen)
        if art is None:
            geburt = geburt_in_angabe(taufen.get(p["Taufe_ID"], {}).get("Bemerkung"))
        elif art == "Taufe":
            geburt = None
        if not geburt:
            tod = datum(p["Tod"])
            for eintrag in p["Tod_ID"].split(","):
                s = sterbefaelle.get(eintrag.strip(), {})
                g = geburt_in_angabe(s.get("Geburtsdatum_Geburtsort")) or geburt_in_angabe(s.get("Alter"))
                if g and (tod is None or g <= tod):
                    geburt = g
                    break
        if geburt or p["Taufe"] or p["Tod"]:
            daten[p["PID"]] = [geburt.isoformat() if geburt else "", p["Taufe"], p["Tod"]]
    return daten


def netz_kurznamen(knoten, personen, familien):
    """Kurzbeschriftung im Familiennetz für die mittleren Zoomstufen, quellengetreu wie im OFB:
    Familien mit den Familiennamen beider Partner, Personen mit erstem Vornamen und Familiennamen.
    Liste parallel zu knoten, leer, wenn nichts Kürzeres vorliegt."""
    personen = {p["PID"]: p for p in personen}
    familien = {f["FID"]: f for f in familien}
    kurz = []
    for k in knoten:
        f = familien.get(k[0]) if k[4] else None
        if not f:
            p = personen.get(k[0]) if not k[4] else None
            vor = (p["Vorname"].split() or [""])[0] if p else ""
            nach = name_sauber(p["Familienname"]) if p else ""
            text = " ".join(t for t in (vor, nach) if t)
            kurz.append(text if text and text != k[1] else "")
            continue
        teile = [name_sauber(personen[pid]["Familienname"]) or "?" for pid in (f["Mann"], f["Frau"]) if pid in personen]
        kurz.append(" × ".join(teile))
    return kurz


def netz_gruppen(knoten, namen, ort, personen):
    """Benennt die Gruppen des Familiennetzes nach den zwei häufigsten Familiennamen (Schreibvarianten
    zusammengefasst wie bei den Familiennamen) und dem Zeitraum der Ereignisse ihrer Personen.
    Knoten: [ID, Name, x, y, ist_familie, komponente (1 = größte Gruppe), teilgruppe (größere Gruppen), ...].
    Teilgruppen (art "t") tragen in "in" die Gruppe, zu der sie gehören.
    Auswärtige Personen (nur Verbindung) zählen weder bei den Namen noch bei der Personenzahl."""
    personen = {p["PID"]: p for p in personen}
    schreibw = defaultdict(Counter)
    for p in personen.values():
        n = name_sauber(p["Familienname"])
        if n:
            schreibw[namen.schluessel(ort, n)][n] += 1
    anzeige = {k: namen.anzeige.get((ort, k)) or namen.hauptname(k, v) for k, v in schreibw.items()}

    def beschreiben(art, nr, mitglieder):
        zaehler, jahre, fam = Counter(), [], 0
        for k in mitglieder:
            if k[4]:
                fam += 0 if len(k) > 8 and k[8] else 1   # auswärtige Familien nicht mitzählen
                continue
            p = personen.get(k[0])
            if not p:
                continue
            n = name_sauber(p["Familienname"])
            if n:
                zaehler[namen.schluessel(ort, n)] += 1
            for feld in (p["Taufe"], p["Tod"], *p["Heiraten"].split(",")):
                j = jahr(feld.strip())
                if j:
                    jahre.append(j)
        haeufig = [anzeige[k] for k, _ in sorted(zaehler.items(), key=lambda kv: (-kv[1], anzeige[kv[0]]))[:2]]
        return {"id": f"{art}{nr}", "art": art, "nr": nr, "namen": haeufig,
                "von": min(jahre) if jahre else None, "bis": max(jahre) if jahre else None,
                "personen": sum(1 for k in mitglieder if not k[4] and k[0] in personen), "familien": fam}

    teil, komp = defaultdict(list), defaultdict(list)
    for k in knoten:
        komp[k[5]].append(k)
        if k[6]:
            teil[k[6]].append(k)
    gruppen = [dict(beschreiben("t", nr, m), **{"in": f"g{m[0][5]}"}) for nr, m in teil.items()]
    gruppen += [beschreiben("g", nr, m) for nr, m in komp.items()
                if nr == 1 or sum(not k[4] and k[0] in personen for k in m) >= NETZ_MIN_PERSONEN]
    return sorted(gruppen, key=lambda g: (g["art"], -g["personen"], g["nr"]))


def wortwolken(wolke, ziel, daten):
    positionen = {}
    try:
        from PIL import ImageFont
        from wordcloud import WordCloud
    except ImportError:
        (daten / "wortpositionen.json").write_text("{}", encoding="utf-8")
        print("Hinweis: Paket 'wordcloud' fehlt – Wortwolken werden nicht erzeugt (pip install wordcloud).")
        return
    farben = ["#005da8", "#a54812", "#187258", "#a33673", "#6348a5", "#4a5560"]
    for ort in ANSICHTEN:
        haeuf = {z[1]: int(z[2]) for z in wolke if z[0] == ort}
        if not haeuf:
            continue
        wc = WordCloud(width=1600, height=900, background_color="white", random_state=7, prefer_horizontal=0.9,
                       max_words=250, collocations=False, scale=4,
                       color_func=lambda word, **kw: farben[sum(map(ord, word)) % len(farben)])
        wc.generate_from_frequencies(haeuf).to_file(str(ziel / f"wolke_{ort.lower()}.png"))
        # Die Klickflächen aus derselben Schrift, Drehung und Position wie das PNG ableiten.
        positionen[ort] = {}
        for (wort, _), groesse, (y, x), drehung, _ in wc.layout_:
            font = ImageFont.TransposedFont(ImageFont.truetype(wc.font_path, groesse * wc.scale), orientation=drehung)
            _, _, w, h = font.getbbox(wort)
            positionen[ort][wort] = [int(x) / wc.width, int(y) / wc.height,
                                     w / (wc.width * wc.scale), h / (wc.height * wc.scale)]
    (daten / "wortpositionen.json").write_text(json.dumps(positionen, ensure_ascii=False), encoding="utf-8")


def versionieren(ziel):
    """Hängt an Skripte, CSS und Datendateien einen Versionsstempel (?v=...), damit Browser nach
    einer Aktualisierung nicht alte, zwischengespeicherte Dateien mit der neuen Seite mischen."""
    h = hashlib.sha256()
    for f in sorted(ziel.rglob("*")):
        if f.is_file():
            h.update(f.relative_to(ziel).as_posix().encode())
            h.update(f.read_bytes())
    v = h.hexdigest()[:10]
    for seite in ziel.glob("*.html"):
        s = seite.read_text(encoding="utf-8")
        s = re.sub(r'((?:src|href)="(?:js|css|lib)/[^"?]+)"', rf'\1?v={v}"', s)
        s = s.replace("<html lang=\"de\">", f"<html lang=\"de\" data-version=\"{v}\">", 1)
        s = s.replace("fetch('daten/stand.json')", f"fetch('daten/stand.json?v={v}')")
        seite.write_text(s, encoding="utf-8")


def ds_zeitmaschine(ziel, ereignisse, berufsnennungen):
    import zeitmaschine

    zeitmaschine.bauen(ziel, ereignisse, berufsnennungen, hor=HOR, dat=DAT, lies=lies, hor_ofb=hor_ofb, jahreszahl=jahr,
                       rollen_ids=rollen_ids, netz_lebensdaten=netz_lebensdaten,
                       eigene_jahre=eigene_jahre, horneburg_gedcom=horneburg_gedcom,
                       zeitungsbelege=zeitungsbelege)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ziel", type=Path, default=WEB / "_site")
    ap.add_argument("--ohne-netz", action="store_true")
    a = ap.parse_args()
    ziel = a.ziel
    if ziel.exists():
        shutil.rmtree(ziel)
    shutil.copytree(WEB / "seite", ziel)
    (ziel / "daten").mkdir()
    (ziel / "bilder").mkdir()
    daten, bilder = ziel / "daten", ziel / "bilder"
    namen = Namen()
    import kreisnetz
    alias, aktiv = kreisnetz.zuordnungen(lies)
    erg = mit_kreis(ereignisse())
    ds_jahre(erg, daten)
    ds_monate(erg, daten)
    wolke, netznamen = ds_familien(erg, daten, namen, alias)
    ds_vornamen(mit_kreis(taufen_je_ort()), daten)
    ds_kindersterblichkeit(daten)
    ds_erstes_kind(daten)
    ds_lebensalter(daten)
    ds_heiratsalter(daten)
    ds_todesursachen(daten)
    ds_mutter_kind(daten)
    berufsnennungen = ds_berufe(daten)
    ds_entscheidungen(daten)
    ds_quellen_zeit(daten, ds_quellen(daten))
    wikitree = ds_wikitree(daten)
    import entdecken
    entdecken.bauen(
        daten,
        erg=erg,
        wolke=wolke,
        lies=lies,
        hor_ofb=hor_ofb,
        ist_totgeburt=ist_totgeburt,
        ahsen_pids=ahsen_pids,
        aktiv_kreis=aktiv,
    )
    ds_zeitmaschine(daten, erg["Horneburg"], berufsnennungen)
    katalog = {}
    if not a.ohne_netz:
        stamm = {}
        katalog["Horneburg"] = familiennetz(daten, namen, netznamen["Horneburg"], wikitree, stamm)
        katalog["Datteln"] = familiennetz_datteln(daten, namen, stamm)
        katalog["Ahsen"] = familiennetz_ahsen(daten, namen, stamm)
        katalog["Oer"] = familiennetz_oer(daten, namen, stamm)
        katalog.update(kreisnetz.bauen(daten, namen, stamm, alias, aktiv, netznamen, netz_gruppen, netz_kurznamen))
    (daten / "ortsstammbaeume.json").write_text(
        json.dumps(katalog, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    wortwolken(wolke, bilder, daten)
    (daten / "stand.json").write_text(json.dumps({"erzeugt": date.today().isoformat()}), encoding="utf-8")
    versionieren(ziel)
    for ort in ORTE:
        print(f"{ort}: {sum(1 for _ in erg[ort])} Ereignisse")
    print(f"fertig -> {ziel}")


if __name__ == "__main__":
    main()
