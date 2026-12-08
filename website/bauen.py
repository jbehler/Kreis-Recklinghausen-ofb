#!/usr/bin/env python3
"""Baut die Website zu allen OFBs (Horneburg, Datteln, Waltrop, Ahsen) aus den CSV-Dateien des Repositorys.

    python3 website/bauen.py            -> website/_site/ (Seite + Daten + Bilder)
    python3 website/bauen.py --ohne-netz   Familiennetz überspringen (schneller, braucht kein numpy)

Die Seite selbst (HTML/JS/CSS) liegt in website/seite/ und wird unverändert kopiert.
Erzeugt werden nur die Datensätze in _site/daten/ und die Wortwolken in _site/bilder/.
_site/ wird nicht eingecheckt; GitHub Actions baut und veröffentlicht sie bei jedem Push auf main.

Namen bleiben in den Quelldaten quellengetreu. Nur hier, für die Auswertung, werden
Schreibvarianten zusammengefasst (Funktion namensschluessel + website/namensgruppen.csv).
"""
import argparse
import csv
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
ORTE = ["Horneburg", "Datteln", "Waltrop", "Ahsen"]
MIN_JAHRZEHNT = 5   # Jahrzehnte mit weniger Einträgen fehlen in den Jahrzehnt-Grafiken (verzerren sonst die Anteile)


def lies(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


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
    n = re.sub(r"\s+", " ", (n or "").replace("?", "")).strip(" ,;")
    if not n or n in {"N.N.", "NN", "-", "–"} or not re.search(r"[A-Za-zÄÖÜäöüß]", n):
        return ""
    return n


def namensschluessel(n):
    """Grober Lautschlüssel nur für die Auswertung: fasst z. B. Behler/Behlers/Belers,
    Fleitman/Fleitmann, Schulte/Schülte, Wulf/Wulff zusammen. Nicht für die Daten selbst!"""
    s = n.lower().replace("ß", "ss")
    s = re.sub(r"\b(?:gt|gen|genannt|zugenannt|zugen|modo|alias)\b\.?", " gen ", s)   # Beiname-Zusatz einheitlich
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ae", "a"), ("oe", "o"), ("ue", "u"), ("ÿ", "y"),
                 ("y", "i"), ("ck", "k"), ("c", "k"), ("th", "t"), ("dt", "t"), ("ph", "f")):
        s = s.replace(a, b)
    s = re.sub(r"([aeiou])h", r"\1", s)      # Dehnungs-h
    s = re.sub(r"(.)\1+", r"\1", s)          # Doppelbuchstaben
    s = re.sub(r"[^a-z ]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > 4 and s.endswith("s") and not s.endswith("ss"):
        s = s[:-1]                           # Genitiv-s: Behlers -> Behler
    return s


class Namen:
    """Fasst Schreibweisen je Ort zusammen. Anzeigename = häufigste Schreibweise,
    außer namensgruppen.csv legt einen Hauptnamen fest."""

    def __init__(self):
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
    """Liefert je Ort Listen von Ereignissen: (art, datum, [namen der Beteiligten])."""
    erg = defaultdict(list)
    # Horneburg Kirchenbücher
    for z in lies(HOR / "taufen.csv"):
        erg["Horneburg"].append(("Taufen", z["Datum_ISO"], [z["Vater_Nachname"], z["Mutter_Nachname"]]))
    for z in lies(HOR / "heiraten.csv"):
        erg["Horneburg"].append(("Heiraten", z["Datum_ISO"], [z["Br_NN"], z["Braut_NN"]]))
    for z in lies(HOR / "sterbefaelle.csv"):
        erg["Horneburg"].append(("Sterbefälle", z["Datum_Tod"] or z["Datum_Begraebnis"], [z["NN"]]))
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
            erg["Horneburg"].append(("Heiraten", z["Datum_ISO"], [z["Br_NN"], z["Braut_NN"]]))
    for z in lies(HOR / "standesamt_sterbefaelle.csv"):
        if z["ID"] not in gleich:
            erg["Horneburg"].append(("Sterbefälle", z["Datum_Tod_ISO"], [z["NN"]]))
    # Datteln, Waltrop und Ahsen: bisher nur Taufen
    for ort, pfad in (("Datteln", DAT / "taufen_datteln.csv"), ("Waltrop", WAL / "taufen_waltrop.csv"),
                      ("Ahsen", AHS / "taufen_ahsen.csv")):
        if pfad.exists():
            for z in lies(pfad):
                erg[ort].append(("Taufen", z["Datum_ISO"], [z["Vater_Nachname"], z["Mutter_Nachname"]]))
    return erg


def taufen_je_ort():
    t = {"Horneburg": lies(HOR / "taufen.csv")}
    for ort, pfad in (("Datteln", DAT / "taufen_datteln.csv"), ("Waltrop", WAL / "taufen_waltrop.csv"),
                      ("Ahsen", AHS / "taufen_ahsen.csv")):
        t[ort] = lies(pfad) if pfad.exists() else []
    return t


# ---------------------------------------------------------------- Datensätze
def ds_jahre(erg, ziel):
    zeilen = []
    for ort in ORTE:
        n = defaultdict(Counter)
        for art, d, _ in erg[ort]:
            j = jahr(d)
            if j:
                n[j][art] += 1
        if not n:
            continue
        nur_taufen = ort != "Horneburg"
        for j in range(min(n), max(n) + 1):
            c = n.get(j, Counter())
            tauf = c["Taufen"] if (c["Taufen"] or not nur_taufen) else ""
            zeilen.append([ort, j, tauf, c["Heiraten"], c["Sterbefälle"]])
    schreib(ziel / "jahre.csv", ["Ort", "Jahr", "Taufen", "Heiraten", "Sterbefaelle"], zeilen)


def ds_monate(erg, ziel):
    n = Counter()
    for ort in ORTE:
        for art, d, _ in erg[ort]:
            j, m = jahr(d), monat(d)
            if j and m:
                n[(ort, art, j // 10 * 10, m)] += 1
    summe = Counter()
    for (ort, art, dz, _), v in n.items():
        summe[(ort, art, dz)] += v
    schreib(ziel / "monate.csv", ["Ort", "Art", "Jahrzehnt", "Monat", "Anzahl"],
            [[*k, v] for k, v in sorted(n.items()) if summe[k[:3]] >= MIN_JAHRZEHNT])


def ds_familien(erg, ziel, namen):
    personen = lies(HOR / "ofb_personen.csv")
    fam, jz, wolke = [], [], []
    for ort in ORTE:
        schreibw = defaultdict(Counter)    # schluessel -> Schreibweise -> Anzahl
        nennung = Counter()
        jahre_n = defaultdict(list)
        dekaden = defaultdict(Counter)
        for _, d, nn in erg[ort]:
            j = jahr(d)
            for roh in nn:
                n = name_sauber(roh)
                if not n:
                    continue
                k = namen.schluessel(ort, n)
                nennung[k] += 1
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
                    anzahl[k] += 1
                    schreibw[k][n] += 1
        else:
            anzahl = nennung
        rang = sorted(anzahl, key=lambda k: (-anzahl[k], namen.hauptname(k, schreibw[k])))
        anzeige = {k: namen.hauptname(k, schreibw[k]) for k in rang}
        for k in rang[:50]:
            jj = jahre_n.get(k) or [None]
            fam.append([ort, anzeige[k], anzahl[k], nennung[k], min(jj) if jj[0] else "", max(jj) if jj[0] else ""])
            for dz, v in sorted(dekaden[k].items()):
                jz.append([ort, anzeige[k], dz, v])
        for k in rang[:250]:
            andere = sorted(set(schreibw[k]) - {anzeige[k]})
            wolke.append([ort, anzeige[k], anzahl[k], " / ".join(andere)])
    schreib(ziel / "familien.csv", ["Ort", "Familienname", "Personen", "Nennungen", "Von", "Bis"], fam)
    schreib(ziel / "familien_jahrzehnte.csv", ["Ort", "Familienname", "Jahrzehnt", "Nennungen"], jz)
    schreib(ziel / "nachnamen.csv", ["Ort", "Familienname", "Personen", "Schreibweisen"], wolke)
    return wolke


def ds_vornamen(taufen, ziel):
    formen = vornamen_formen()
    zeilen = []
    for ort in ORTE:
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
    for p in lies(HOR / "ofb_personen.csv"):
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
    personen = {p["PID"]: p for p in lies(HOR / "ofb_personen.csv")}
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    zeilen = []
    for f in lies(HOR / "ofb_familien.csv"):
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
    schreib(ziel / "erstes_kind.csv", ["Ort", "Familie", "Heirat", "Erstes_Kind", "Datum_Art", "Monate", "Taufe_ID"], zeilen)


def ds_entscheidungen(ziel):
    n = defaultdict(Counter)
    for datei in ("verknuepfung_vorschlaege.csv", "verknuepfungen_manuell.csv"):
        for z in lies(HOR / datei):
            e = z["Entscheidung"].strip()
            n[z["Typ"]]["Ja" if e == "J" else "Nein" if e in ("N", "VERBOTEN") else "Offen"] += 1
    schreib(ziel / "entscheidungen.csv", ["Ort", "Typ", "Offen", "Ja", "Nein"],
            [["Horneburg", t, c["Offen"], c["Ja"], c["Nein"]] for t, c in sorted(n.items())])


def fortschritt(ordner):
    fertig = defaultdict(set)
    p = ordner / "agenten" / "fortschritt.txt"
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
    for ort, pfad in (("Datteln", DAT / "taufen_datteln.csv"), ("Waltrop", WAL / "taufen_waltrop.csv"),
                      ("Ahsen", AHS / "taufen_ahsen.csv")):
        if pfad.exists():
            for z in lies(pfad):
                eintr[(ort, z["Signatur"])].append(jahr(z["Datum_ISO"]))
    sta = {"Sterbefälle": [jahr(z["Datum_Tod_ISO"]) for z in lies(HOR / "standesamt_sterbefaelle.csv")],
           "Heiraten": [jahr(z["Datum_ISO"]) for z in lies(HOR / "standesamt_heiraten.csv")]}
    ordner = {"Horneburg": HOR, "Datteln": DAT, "Waltrop": WAL, "Ahsen": AHS}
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


NETZ_MIN_PERSONEN = 5   # kleinere getrennte Gruppen stehen nicht in der Auswahlliste (nur über die Suche)


def familiennetz(ziel, namen):
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, str(HOR / "netzwerk.py"), tmp], capture_output=True, text=True)
        if r.returncode:
            sys.exit("netzwerk.py fehlgeschlagen:\n" + r.stderr)
        daten = json.loads((Path(tmp) / "horneburg-familiennetz.json").read_text(encoding="utf-8"))
    daten["gruppen"] = netz_gruppen(daten["knoten"], namen)
    (ziel / "familiennetz.json").write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def netz_gruppen(knoten, namen):
    """Benennt die Gruppen des Familiennetzes nach den zwei häufigsten Familiennamen (Schreibvarianten
    zusammengefasst wie bei den Familiennamen) und dem Zeitraum der Ereignisse ihrer Personen.
    Knoten: [ID, Name, x, y, ist_familie, komponente (1 = größte Gruppe), teilgruppe der größten Gruppe, ...]."""
    personen = {p["PID"]: p for p in lies(HOR / "ofb_personen.csv")}
    schreibw = defaultdict(Counter)
    for p in personen.values():
        n = name_sauber(p["Familienname"])
        if n:
            schreibw[namen.schluessel("Horneburg", n)][n] += 1
    anzeige = {k: namen.hauptname(k, v) for k, v in schreibw.items()}

    def beschreiben(art, nr, mitglieder):
        zaehler, jahre, fam = Counter(), [], 0
        for k in mitglieder:
            if k[4]:
                fam += 1
                continue
            p = personen.get(k[0])
            if not p:
                continue
            n = name_sauber(p["Familienname"])
            if n:
                zaehler[namen.schluessel("Horneburg", n)] += 1
            for feld in (p["Taufe"], p["Tod"], *p["Heiraten"].split(",")):
                j = jahr(feld.strip())
                if j:
                    jahre.append(j)
        haeufig = [anzeige[k] for k, _ in sorted(zaehler.items(), key=lambda kv: (-kv[1], anzeige[kv[0]]))[:2]]
        return {"id": f"{art}{nr}", "art": art, "nr": nr, "namen": haeufig,
                "von": min(jahre) if jahre else None, "bis": max(jahre) if jahre else None,
                "personen": len(mitglieder) - fam, "familien": fam}

    teil, komp = defaultdict(list), defaultdict(list)
    for k in knoten:
        komp[k[5]].append(k)
        if k[6]:
            teil[k[6]].append(k)
    gruppen = [beschreiben("t", nr, m) for nr, m in teil.items()]
    gruppen += [beschreiben("g", nr, m) for nr, m in komp.items()
                if nr == 1 or sum(not k[4] for k in m) >= NETZ_MIN_PERSONEN]
    return sorted(gruppen, key=lambda g: (g["art"], -g["personen"], g["nr"]))


def wortwolken(wolke, ziel):
    try:
        from wordcloud import WordCloud
    except ImportError:
        print("Hinweis: Paket 'wordcloud' fehlt – Wortwolken werden nicht erzeugt (pip install wordcloud).")
        return
    farben = ["#005da8", "#a54812", "#187258", "#a33673", "#6348a5", "#4a5560"]
    for ort in ORTE:
        haeuf = {z[1]: int(z[2]) for z in wolke if z[0] == ort}
        if not haeuf:
            continue
        wc = WordCloud(width=1600, height=900, background_color="white", random_state=7, prefer_horizontal=0.9,
                       max_words=250, collocations=False,
                       color_func=lambda word, **kw: farben[sum(map(ord, word)) % len(farben)])
        wc.generate_from_frequencies(haeuf).to_file(str(ziel / f"wolke_{ort.lower()}.png"))


def versionieren(ziel):
    """Hängt an Skripte, CSS und Datendateien einen Versionsstempel (?v=...), damit Browser nach
    einer Aktualisierung nicht alte, zwischengespeicherte Dateien mit der neuen Seite mischen."""
    import hashlib
    h = hashlib.sha256()
    for f in sorted(ziel.rglob("*")):
        if f.is_file():
            h.update(f.relative_to(ziel).as_posix().encode())
            h.update(f.read_bytes())
    v = h.hexdigest()[:10]
    index = ziel / "index.html"
    s = index.read_text(encoding="utf-8")
    s = re.sub(r'((?:src|href)="(?:js|css|lib)/[^"?]+)"', rf'\1?v={v}"', s)
    s = s.replace("<html lang=\"de\">", f"<html lang=\"de\" data-version=\"{v}\">", 1)
    s = s.replace("fetch('daten/stand.json')", f"fetch('daten/stand.json?v={v}')")
    index.write_text(s, encoding="utf-8")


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
    erg = ereignisse()
    ds_jahre(erg, daten)
    ds_monate(erg, daten)
    wolke = ds_familien(erg, daten, namen)
    ds_vornamen(taufen_je_ort(), daten)
    ds_kindersterblichkeit(daten)
    ds_erstes_kind(daten)
    ds_entscheidungen(daten)
    ds_quellen(daten)
    if not a.ohne_netz:
        familiennetz(daten, namen)
    wortwolken(wolke, bilder)
    (daten / "stand.json").write_text(json.dumps({"erzeugt": date.today().isoformat()}), encoding="utf-8")
    versionieren(ziel)
    for ort in ORTE:
        print(f"{ort}: {sum(1 for _ in erg[ort])} Ereignisse")
    print(f"fertig -> {ziel}")


if __name__ == "__main__":
    main()
