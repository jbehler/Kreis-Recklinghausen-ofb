#!/usr/bin/env python3
"""OFB Ahsen – Verknüpfung von Taufen (taufen_ahsen.csv) und Heiraten (heiraten_ahsen.csv).

Verknüpfungstypen (Schema wie horneburg/ofb_link.py):
  Heirat->Taufe   Bräutigam (:B) bzw. Braut (:F) einer Heirat -> eigene Taufe
  Taufe->Heirat   Taufe eines Kindes -> Heirat der Eltern

Regel nach AGENTS.md:
  Eindeutiges wird automatisch verknüpft (verknuepfungen_auto.csv),
  alles andere ist ein Vorschlag für Jörg (verknuepfung_vorschlaege.csv).
  Manuelle Entscheidungen in verknuepfungen_manuell.csv (J / N / VERBOTEN) bleiben immer erhalten.

Ausgaben in ahsen/:
  verknuepfungen_auto.csv
  verknuepfung_vorschlaege.csv
  verknuepfungen_manuell.csv   (wird nur angelegt, wenn noch nicht vorhanden)
  ofb_familien.csv             (Heiraten mit verknüpften Partner- und Kinder-Taufen)
"""
import csv
import os
import re
import sys
from collections import defaultdict
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

AHS = Path(__file__).resolve().parent
ORT = "Ahsen"   # Namensgruppen dieses Orts, oer/ofb_link.py setzt hier Oer
WURZEL = AHS.parent
sys.path.insert(0, str(WURZEL / "horneburg"))
sys.path.insert(0, str(WURZEL / "website"))

import ofb
from ofb import vorname_norm
from feste_ids import feste_ids
from bauen import Namen, namensschluessel, geburt_aus_bemerkung, alter_aus_angabe

# Zusätzliche Vornamen-Normierungen (wie horneburg/ofb_link.py)
ofb.VORNAMEN.update({
    "elis": "Elisabeth", "elisab": "Elisabeth", "lisette": "Elisabeth", "lisetta": "Elisabeth",
    "joh": "Johann", "jois": "Johann", "joes": "Johann", "johan": "Johann", "johannes": "Johann",
    "wilh": "Wilhelm", "wilhelmus": "Wilhelm", "jos": "Joseph", "josephus": "Joseph", "joseph": "Joseph",
    "josef": "Joseph", "cath": "Katharina", "cathar": "Katharina", "catharina": "Katharina",
    "katharina": "Katharina", "katherina": "Katharina", "mar": "Maria", "theod": "Dietrich",
    "theodor": "Dietrich", "henr": "Heinrich", "hch": "Heinrich", "heinr": "Heinrich",
    "henrich": "Heinrich", "heinrich": "Heinrich", "hinrich": "Heinrich",
    "bern": "Bernhard", "bernh": "Bernhard", "bernard": "Bernhard", "bernardus": "Bernhard",
    "bernhard": "Bernhard", "ant": "Anton", "antonius": "Anton", "anton": "Anton",
    "gertr": "Gertrud", "gertrudis": "Gertrud", "gertrud": "Gertrud", "gert": "Gertrud",
    "christ": "Christoph", "christoph": "Christoph", "franciscus": "Franz", "franz": "Franz",
    "francisca": "Franziska", "franziska": "Franziska", "franzisca": "Franziska",
    "adolphus": "Adolph", "adolf": "Adolph", "adolph": "Adolph", "hermannus": "Hermann",
    "herman": "Hermann", "herm": "Hermann", "hermann": "Hermann",
    "nicolaus": "Nikolaus", "nikolaus": "Nikolaus", "niclas": "Nikolaus", "clara": "Klara",
    "bernardina": "Bernhardine", "bernadina": "Bernhardine", "bernardine": "Bernhardine",
    "sybilla": "Sibilla", "sibylla": "Sibilla", "sibilla": "Sibilla",
    "wilhelmina": "Wilhelmine", "wilhelmine": "Wilhelmine", "theresia": "Theresia", "therese": "Theresia",
    "agnes": "Agnes", "mechtild": "Mechthild", "angelina": "Angela", "angela": "Angela",
    "carolina": "Karoline", "karolina": "Karoline", "karoline": "Karoline", "caroline": "Karoline",
    "josephina": "Josepha", "josephine": "Josepha", "josepha": "Josepha", "josefine": "Josepha",
    "friderica": "Friederike", "friederike": "Friederike", "friderike": "Friederike",
    "ludovica": "Luise", "louise": "Luise", "luise": "Luise", "luisa": "Luise",
    "carl": "Karl", "karl": "Karl", "friedrich": "Friedrich", "friedr": "Friedrich",
    "philipp": "Philipp", "philippus": "Philipp", "florenz": "Florenz", "engelbert": "Engelbert",
    "gerhard": "Gerhard", "gerh": "Gerhard", "stephan": "Stephan", "stefan": "Stephan",
    "ludwig": "Ludwig", "paul": "Paul", "paulus": "Paul", "caspar": "Kaspar", "kaspar": "Kaspar",
    "melchior": "Melchior", "conrad": "Konrad", "konrad": "Konrad", "everhard": "Eberhard",
    "eberhard": "Eberhard", "albert": "Albert", "martin": "Martin", "peter": "Peter",
    "ferdinand": "Ferdinand", "august": "August", "clemens": "Clemens", "helene": "Helena",
    "helena": "Helena", "sophia": "Sophia", "sophie": "Sophia", "christina": "Christina",
    "christine": "Christina", "margaretha": "Margaretha", "margarethe": "Margaretha",
    "dorothea": "Dorothea", "adelheid": "Adelheid", "adelheide": "Adelheid",
    "antonetta": "Antonia", "antonette": "Antonia", "antonia": "Antonia", "emilia": "Emilie",
    "emilie": "Emilie", "magdalena": "Magdalena", "paulina": "Pauline", "pauline": "Pauline",
    "ida": "Ida", "agathe": "Agatha", "agatha": "Agatha", "matthias": "Matthias", "mathias": "Matthias",
})

TAUFNAMEN_ZUSATZ = {"Johann", "Johanna", "Maria", "Anna"}

WITWE_RE = re.compile(r"\s+(?:witt?we|wwe\.?|vidua|verw\.?)\b.*$", re.I)
GEN_SPLIT = re.compile(
    r"\s+(?:gt\.?|gen\.?|gnt\.?|genannt|modo|alias|cond\.?|dict[ae]?s?|vulgo|geb\.?|geborne|geborene)\s+",
    re.I,
)
ORT_SUFFIX = re.compile(r"\s+(?:in|zu|aus|im|bei|von|auf)\s+[A-ZÄÖÜ].*$")


def lies_csv(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def schreib_csv(pfad, kopf, zeilen):
    with open(pfad, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(kopf)
        w.writerows(zeilen)


def parse_iso(s):
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", (s or "").strip())
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def vn_alle(vn):
    s = re.sub(r"[?.,;()]", " ", vn or "")
    return [x for x in vorname_norm(s).split() if x]


def rufnamen(vn):
    alle = vn_alle(vn)
    r = [x for x in alle if x not in TAUFNAMEN_ZUSATZ]
    return set(r or alle)


def vn_vergleich(a, b):
    """Gibt ('gleich', 'teil', 'zusatz', 'anders') zurück."""
    A, B = rufnamen(a), rufnamen(b)
    if not A or not B:
        return "anders"
    if A == B:
        return "gleich"
    if A & B:
        return "teil"
    # Sonderfall: eine Seite hat nur Johann/Maria/Anna, die andere enthält diesen Namen auch
    Aa, Ba = set(vn_alle(a)), set(vn_alle(b))
    if (A <= TAUFNAMEN_ZUSATZ or B <= TAUFNAMEN_ZUSATZ) and (Aa & Ba):
        return "zusatz"
    return "anders"


def nur_zusatz(a, b):
    """'Anna Maria' gegen 'Maria Elisabeth': nur Zusatznamen gemeinsam, und keine Seite ist in der anderen enthalten."""
    A, B = ({"Anna" if x.lower() == "a" else x for x in vn_alle(n)} for n in (a, b))
    return vn_vergleich(a, b) == "zusatz" and not (A <= B or B <= A)


def nn_schluessel(namen_obj, nn, ist_braut=False):
    """Extrahiert alle relevanten Familienschlüssel (inkl. Genanntnamen-Teile).
    Bei Bräuten wird 'Wittwe ...' abgeschnitten (Geburtsname zählt)."""
    t = (nn or "").replace("?", "").strip()
    if not t:
        return set()
    if ist_braut:
        t = WITWE_RE.sub("", t).strip()
    t = ORT_SUFFIX.sub("", t).strip()
    teile = [x.strip(" ,;") for x in GEN_SPLIT.split(t) if x.strip(" ,;")]
    ergebnis = set()
    for teil in teile:
        k = namen_obj.schluessel(ORT, teil)
        if k and k != "=":
            ergebnis.add(k)
        # Auch bei zusammengesetzten Hofnamen wie 'Schulte Eversum' / 'Schulte zu Ahsen'
        # den ganzen Ausdruck beibehalten (bereits in k), nicht einzelne Allerweltsworte wie 'Schulte'
    if len(teile) > 1:
        k_ganz = namen_obj.schluessel(ORT, t)
        if k_ganz:
            ergebnis.add(k_ganz)
    return ergebnis


def parse_alter_geb_aus_heirat(bemerkung, heirat_datum, rolle, herkunft=""):
    """Extrahiert für Rolle 'B' (Bräutigam) oder 'F' (Braut) aus Bemerkung:
    (exaktes_geb_datum_oder_None, alter_jahre_oder_None, alter_genau_bool)."""
    b = bemerkung or ""
    # 1. Exaktes Geburtsdatum: 'geb. Br: 1887-04-16, Braut: 1894-09-28'
    if rolle == "B":
        m = re.search(r"geb\.\s*Br:\s*(\d{4}-\d{2}-\d{2})", b)
    else:
        m = re.search(r"geb\.\s*(?:Br:[^;,]*,\s*)?Braut:\s*(\d{4}-\d{2}-\d{2})", b)
    if m:
        g = parse_iso(m.group(1))
        if g:
            return g, (heirat_datum - g).days / 365.25 if heirat_datum else None, True

    # 2. Alter: 'Alter Br: 25 J 8 M 22 T, Braut: 33 J 8 M 25 T' oder 'Alter Braut: 22 J'
    if rolle == "B":
        m = re.search(r"Alter\s+Br:\s*([^,;]+)", b)
    else:
        m = re.search(r"Alter\s+(?:Br:[^,;]*,\s*)?Braut:\s*([^,;]+)", b)
    if m:
        txt = m.group(1).strip()
        if "?" not in txt:
            # '25 Jahre' / '25 J 8 M 22 T' / '25'
            a = alter_aus_angabe(txt)
            if a is None:
                m_num = re.fullmatch(r"(\d{2})", txt)
                if m_num:
                    a = float(m_num.group(1))
            if a is not None and 12 <= a <= 90:
                genau = bool(re.search(r"\bM\b|Mon", txt))
                return None, a, genau

    # 3. Bei Herkunft/Stand (KB007 ab 1815): '24 annis natus', 'alt 34 Jahre', '22 annorum', 'nata 15.08.1792'
    if m := re.search(r"\bnat(?:us|a)\b.*?\b(\d{2})\.(\d{2})\.(\d{4})", herkunft or ""):
        g = parse_iso(f"{m.group(3)}-{m.group(2)}-{m.group(1)}")
        if g:
            return g, (heirat_datum - g).days / 365.25 if heirat_datum else None, True
    if m := re.search(r"\b(\d{2})\s+(?:(?:circiter\s+)?ann(?:is|os|orum)|Jahre)\b", herkunft or ""):
        return None, float(m.group(1)), False
    return None, None, False


def nn_aehnlich(nn, woerter):
    """Ähnliche Schreibung eines Familiennamens (Pille/Pill, Störker/Stöcker) unter den Wörtern einer Elternangabe."""
    eigene = [w.lower() for w in re.findall(r"[^\W\d_]{4,}", nn or "") if w.lower() not in ofb.VORNAMEN]
    andere = [w.lower() for w in woerter if len(w) >= 4 and w.lower() not in ofb.VORNAMEN]
    return any(SequenceMatcher(None, a, b).ratio() >= 0.7 for a in eigene for b in andere)


def eltern_in_text_pruefen(namen_obj, elterntext, v_vn, v_nn, m_vn, m_nn):
    """Prüft, wie gut Elternangaben einer Taufe zu Br_Eltern/Braut_Eltern einer Heirat passen.
    Gibt (vater_ok, mutter_ok, widerspruch, detail) zurück."""
    txt = (elterntext or "").strip()
    if not txt or "unbekannt" in txt.lower():
        return False, False, False, ""

    # Aufspalten in Vater-Teil und Mutter-Teil bei ' und ', ' u. ' oder lateinisch ' et '
    teile = re.split(r"\s+(?:und|u\.|et)\s+", txt, maxsplit=1, flags=re.I)
    v_txt = teile[0]
    m_txt = teile[1] if len(teile) > 1 else ""

    # Wenn kein 'und'/'u.'/'et' aber Komma zwischen zwei Personen (z. B. 'Hermann Stücke, Bernardina Stork')
    if not m_txt and "," in txt:
        komma_teile = [x.strip() for x in txt.split(",")]
        if len(komma_teile) == 2 and len(komma_teile[1].split()) >= 2:
            # Prüfen ob 2. Teil nicht nur Beruf/Ort ist (z. B. 'Maurer, Ahsen')
            if any(w.lower() in ofb.VORNAMEN for w in komma_teile[1].split()[:2]):
                v_txt, m_txt = komma_teile[0], komma_teile[1]

    # Vater-Vorname prüfen
    v_ok = False
    v_widerspruch = False
    v_rufe = rufnamen(v_vn)
    v_txt_rufe = rufnamen(re.split(r",", v_txt)[0])
    if v_rufe and v_txt_rufe:
        if v_rufe & v_txt_rufe:
            v_ok = True
        else:
            # Prüfen ob alle Namen (inkl. Taufnamen-Zusatz) überschneiden
            if (v_rufe <= TAUFNAMEN_ZUSATZ or v_txt_rufe <= TAUFNAMEN_ZUSATZ) and (set(vn_alle(v_vn)) & set(vn_alle(v_txt))):
                v_ok = True
            else:
                v_widerspruch = True

    # Mutter prüfen (Vorname und/oder Nachname)
    m_ok = False
    m_widerspruch = False
    m_aehnlich = False
    if m_txt:
        m_nn_keys = nn_schluessel(namen_obj, m_nn)
        # Alle Wörter im Mutter-Text als mögliche Nachnamen-Schlüssel prüfen
        m_woerter = re.findall(r"[A-Za-zÄÖÜäöüß]+", ORT_SUFFIX.sub("", m_txt))
        m_txt_keys = set()
        for i in range(len(m_woerter)):
            m_txt_keys.add(namen_obj.schluessel(ORT, m_woerter[i]))
            if i + 1 < len(m_woerter):
                m_txt_keys.add(namen_obj.schluessel(ORT, m_woerter[i] + " " + m_woerter[i + 1]))
        m_nn_match = bool(m_nn_keys and (m_nn_keys & m_txt_keys))
        m_vn_match = bool(rufnamen(m_vn) and (rufnamen(m_vn) & rufnamen(m_txt)))
        if m_nn_match:
            m_ok = True
        elif m_vn_match and not m_nn_keys:
            m_ok = True
        elif m_nn_keys and m_woerter:
            # 'Speckbroich' gegen 'Speckbruch': kein Widerspruch, aber auch nicht sicher -> höchstens Vorschlag
            m_aehnlich = nn_aehnlich(m_nn, m_woerter)
            m_widerspruch = not m_aehnlich

    detail = []
    if v_ok:
        detail.append("Vater passt")
    if m_ok:
        detail.append("Mutter passt")
    if m_aehnlich:
        detail.append(f"Mutter ähnlich geschrieben ({m_nn})")
    return v_ok, m_ok, (v_widerspruch or m_widerspruch), ", ".join(detail)


def lade_manuell():
    pfad = AHS / "verknuepfungen_manuell.csv"
    if not pfad.exists():
        schreib_csv(pfad, ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund", "Person", "Begruendung"], [])
        return {}, set()
    ja, nein = {}, set()
    for z in lies_csv(pfad):
        e = (z.get("Entscheidung") or "").strip().upper()
        typ, q, ziel = z["Typ"].strip(), z["Quelle"].strip(), z["Ziel"].strip()
        if e == "J":
            ja[(typ, q)] = ziel
        elif e in ("N", "VERBOTEN"):
            nein.add((typ, q, ziel))
            if ziel == "*":
                nein.add((typ, q, "*"))
    return ja, nein


def personen_ids(familien):
    """Feste PID AHS00001 … für jede Person im Familiennetz, Register ahsen/pid_register.csv.

    Erwähnungen wie in Horneburg: T:<Taufe>:K (Täufling), H:<Heirat>:B/F (Brautleute). Alle Heiraten derselben
    Taufe gehören zu einer Person. Neue Personen erhalten die nächste freie Nummer nach Datum."""
    erwaehnungen, datum = defaultdict(list), {}
    for f in familien:
        for partner, rolle in (("Mann", "B"), ("Frau", "F")):
            heirat = f"H:{f['Heirat_ID']}:{rolle}"
            taufe = f[partner + "_Taufe_ID"]
            person = f"T:{taufe}:K" if taufe else heirat
            erwaehnungen[person].append(heirat)
            datum.setdefault(person, f["Heirat"] or "9999")
        for kind in filter(None, f["Kinder_Taufe_IDs"].split(",")):
            erwaehnungen[f"T:{kind}:K"]
    # Auswärtige Familien (auswaertige_familien.csv): Die Taufe steht beim Brautpartner, den sie betrifft, übrige
    # Kinder und die Eltern bekommen eine eigene ID.
    auswaertig = lies_csv(AHS / "auswaertige_familien.csv") if (AHS / "auswaertige_familien.csv").exists() else []
    for z in auswaertig:
        if z["Rolle"] in ("Mann", "Frau"):
            erwaehnungen[f"H:{z['FID']}:{'B' if z['Rolle'] == 'Mann' else 'F'}"]
        elif not z["Person"]:
            erwaehnungen[f"T:{z['Taufe_ID']}:K"]
        else:
            person = f"H:{z['Person']}"
            if person not in erwaehnungen:   # Brautpartner hat schon eine Ahsener Taufe
                raise SystemExit(f"auswaertige_familien.csv: {z['Person']} ist keine Person ohne Taufe im Netz")
            erwaehnungen[person].append(f"T:{z['Taufe_ID']}:K")
    taufdatum = {t["ID"]: t["Datum_ISO"] or "9999" for t in lies_csv(AHS / "taufen_ahsen.csv")}
    taufdatum |= {z["Taufe_ID"]: "9999" for z in auswaertig if z["Taufe_ID"]}
    gruppen, ordnung = [], []
    for person, heiraten in erwaehnungen.items():
        ist_taufe = person.startswith("T:")
        gruppen.append(([] if person in heiraten else [person]) + heiraten)
        ordnung.append((taufdatum[person[2:-2]] if ist_taufe else datum.get(person, "9999"), person))
    ids = feste_ids(gruppen, ["AHS"] * len(gruppen), ordnung, {"AHS": 5}, AHS / "pid_register.csv",
                    AHS / "pid_verlauf.csv", "Erwaehnung", "PID")
    return len(ids)


def main():
    namen = Namen()
    taufen = lies_csv(AHS / "taufen_ahsen.csv")
    heiraten = lies_csv(AHS / "heiraten_ahsen.csv")
    man_ja, man_nein = lade_manuell()

    # Taufen vorbereiten und nach Familienschlüssel indizieren
    tauf_by_id = {}
    tauf_by_nn = defaultdict(list)
    for t in taufen:
        td = parse_iso(t["Datum_ISO"])
        gb = geburt_aus_bemerkung(t.get("Bemerkung", ""), td) if td else None
        # Sonderfall: kein Taufdatum, aber Geburtsdatum in Bemerkung (z. B. AHS_KB015-064-07)
        if not td and t.get("Bemerkung"):
            m_g = re.search(r"geb\.\s*(\d{1,2})\.(\d{1,2})\.(\d{4})", t["Bemerkung"])
            if m_g:
                try:
                    gb = date(int(m_g.group(3)), int(m_g.group(2)), int(m_g.group(1)))
                except ValueError:
                    pass
        t["_datum"] = td
        t["_geb"] = gb
        t["_ref"] = gb or td
        t["_v_keys"] = nn_schluessel(namen, t["Vater_Nachname"])
        t["_m_keys"] = nn_schluessel(namen, t["Mutter_Nachname"])
        # Kind-Nachname = Vater, oder bei unehelichem Kind Mutter
        t["_k_keys"] = t["_v_keys"] or t["_m_keys"]
        tauf_by_id[t["ID"]] = t
        for k in t["_k_keys"]:
            tauf_by_nn[k].append(t)

    auto_zeilen = []       # [Entscheidung, Typ, Quelle, Ziel, Grund]
    vorschlag_zeilen = []  # [Entscheidung, Typ, Quelle, Ziel, Punkte, Grund]
    zeit_je = {}           # (Quelle, Taufe_ID) -> Punkte für Alter/Geburtsdatum
    punkte_je = {}         # Quelle -> Punkte der automatischen Zuordnung
    auto_ht = {}           # (Heirat_ID, rolle) -> Taufe_ID
    auto_th = {}           # Taufe_ID -> Heirat_ID

    def verboten(typ, q, z):
        return (typ, q, z) in man_nein or (typ, q, "*") in man_nein

    # ------------------------------------------------------------ 1. Heirat -> Taufe
    for h in heiraten:
        hd = parse_iso(h["Datum_ISO"])
        if not hd:
            continue
        for rolle, vn_f, nn_f, eltern_f, g in (
            ("B", "Br_VN", "Br_NN", "Br_Eltern", "m"),
            ("F", "Braut_VN", "Braut_NN", "Braut_Eltern", "w"),
        ):
            quelle = f"{h['ID']}:{rolle}"
            if ("Heirat->Taufe", quelle) in man_ja:
                auto_ht[(h["ID"], rolle)] = man_ja[("Heirat->Taufe", quelle)]
                continue

            vn = h[vn_f]
            nn = h[nn_f]
            keys = nn_schluessel(namen, nn, ist_braut=(rolle == "F"))
            if not keys:
                continue

            geb_h, alt_h, alt_genau = parse_alter_geb_aus_heirat(
                h["Bemerkung"], hd, rolle, h["Br_Herkunft_Stand" if rolle == "B" else "Braut_Herkunft_Stand"])
            kandidaten_pool = []
            gesehen = set()
            for k in keys:
                for t in tauf_by_nn.get(k, ()):
                    if t["ID"] in gesehen or verboten("Heirat->Taufe", quelle, t["ID"]):
                        continue
                    gesehen.add(t["ID"])
                    if t["Geschlecht"] and t["Geschlecht"] != g:
                        continue
                    tref = t["_ref"]
                    if not tref:
                        continue
                    # Grundplausibilität Alter bei Heirat: 14..85 Jahre
                    alter_t = (hd - tref).days / 365.25
                    if not (14.0 <= alter_t <= 85.0):
                        continue
                    vn_res = vn_vergleich(vn, t["Kind_Vorname"])
                    if vn_res == "anders":
                        continue

                    # Zeitabstand prüfen
                    zeit_punkte = 0
                    zeit_txt = ""
                    if geb_h:
                        # Vergleich gegen Tauf-Geburt (falls vorhanden) sonst Taufdatum
                        if t["_geb"]:
                            diff_tage = abs((t["_geb"] - geb_h).days)
                        else:
                            diff_tage = (t["_datum"] - geb_h).days if t["_datum"] else 9999
                        if t["_geb"] and diff_tage <= 5:
                            zeit_punkte = 50
                            zeit_txt = f"Geburtsdatum stimmt ({diff_tage} T.)"
                        elif not t["_geb"] and -3 <= diff_tage <= 45:
                            zeit_punkte = 45
                            zeit_txt = f"Taufe {diff_tage} T. nach geb. {geb_h}"
                        elif abs(diff_tage) <= 400:
                            zeit_punkte = 15
                            zeit_txt = f"Abstand zu geb. {geb_h}: {diff_tage} T."
                        else:
                            continue
                    elif alt_h is not None:
                        diff_j = abs(alter_t - alt_h)
                        if diff_j > 3.0:
                            continue
                        if alt_genau and diff_j <= 0.25:
                            zeit_punkte = 40
                            zeit_txt = f"Alter exakt ({alter_t:.1f} J. vs. {alt_h:.1f} J.)"
                        elif diff_j <= 1.2:
                            zeit_punkte = 30
                            zeit_txt = f"Alter passt ({alter_t:.1f} J. vs. {alt_h:.1f} J.)"
                        else:
                            zeit_punkte = 15
                            zeit_txt = f"Alter ~{alter_t:.1f} J. vs. {alt_h:.1f} J."
                    else:
                        if not (16.0 <= alter_t <= 55.0):
                            continue
                        zeit_punkte = 10
                        zeit_txt = f"Alter bei Heirat {alter_t:.1f} J."

                    v_ok, m_ok, widerspruch, eltern_txt = eltern_in_text_pruefen(
                        namen, h[eltern_f], t["Vater_Vorname"], t["Vater_Nachname"],
                        t["Mutter_Vorname"], t["Mutter_Nachname"]
                    )
                    if widerspruch and not (geb_h and zeit_punkte >= 45):
                        # Eltern widersprechen sich klar -> nur als schwacher Kandidat oder überspringen
                        continue

                    punkte = zeit_punkte
                    if vn_res == "gleich":
                        punkte += 20
                    elif vn_res == "teil":
                        punkte += 12
                    else:
                        punkte += 5
                    if v_ok:
                        punkte += 20
                    if m_ok:
                        punkte += 20

                    grund_teile = [f"{t['Kind_Vorname']} ({t['Datum_ISO'] or t['_ref']})", zeit_txt]
                    if eltern_txt:
                        grund_teile.append(eltern_txt)
                    zeit_je[quelle, t["ID"]] = zeit_punkte
                    kandidaten_pool.append((punkte, t, vn_res, v_ok, m_ok, "; ".join(grund_teile)))

            if not kandidaten_pool:
                continue
            kandidaten_pool.sort(key=lambda x: (-x[0], x[1]["ID"]))
            bester = kandidaten_pool[0]
            punkte, t_best, vn_res, v_ok, m_ok, grund = bester

            # Eindeutigkeitskriterium
            eindeutig = False
            if len(kandidaten_pool) == 1:
                if (geb_h and punkte >= 65) or (v_ok and m_ok and punkte >= 70) or (v_ok and punkte >= 65 and vn_res in ("gleich", "teil") and "ähnlich geschrieben" not in grund):
                    eindeutig = True
            else:
                zweiter_punkte = kandidaten_pool[1][0]
                # Klarer Vorsprung (z. B. exaktes Geburtsdatum oder voller Rufname + beide Eltern vs. schwächeren Treffer)
                if punkte >= 85 and (punkte - zweiter_punkte) >= 20:
                    eindeutig = True

            if eindeutig:
                auto_ht[(h["ID"], rolle)] = t_best["ID"]
                auto_zeilen.append(["", "Heirat->Taufe", quelle, t_best["ID"], grund])
                punkte_je[quelle] = punkte
            else:
                for p_k, t_k, _, _, _, g_k in kandidaten_pool[:3]:
                    if p_k >= 45:
                        vorschlag_zeilen.append(["", "Heirat->Taufe", quelle, t_k["ID"], p_k, g_k])

    # Dieselbe Taufe bei zwei Heiraten passt nur, wenn die spätere als Wiederheirat gekennzeichnet ist. Sonst sind es
    # zwei Personen: die Heirat mit dem schlechter passenden Alter wird zum Vorschlag.
    je_taufe = defaultdict(list)
    heirat_je_id = {h["ID"]: h for h in heiraten}
    for z in auto_zeilen:
        je_taufe[z[3]].append(z)
    for tid, gruppe in je_taufe.items():
        gruppe.sort(key=lambda z: heirat_je_id[z[2][:-2]]["Datum_ISO"])
        for frueher, spaeter in zip(gruppe, gruppe[1:]):
            a, b = (heirat_je_id[z[2][:-2]] for z in (frueher, spaeter))
            stand = re.sub(r"\(.*?\)", "", b["Witwenstand"])
            wer = r"beide|Bräutigam" if spaeter[2].endswith(":B") else r"beide|Braut\b"
            if a["Datum_ISO"] == b["Datum_ISO"] or re.search(wer, stand):
                continue
            weg = min((frueher, spaeter), key=lambda z: zeit_je[z[2], tid])
            if weg not in auto_zeilen:
                continue
            auto_zeilen.remove(weg)
            del auto_ht[weg[2][:-2], weg[2][-1]]
            vorschlag_zeilen.append(["", "Heirat->Taufe", weg[2], tid, punkte_je[weg[2]],
                                     weg[4] + "; Taufe passt auch zu einer anderen Heirat ohne Hinweis auf Wiederheirat"])

    # ------------------------------------------------------------ 2. Taufe -> Heirat
    # Heiraten nach Bräutigam-Nachnamen indizieren
    heirat_by_br = defaultdict(list)
    for h in heiraten:
        hd = parse_iso(h["Datum_ISO"])
        if not hd:
            continue
        h["_datum"] = hd
        h["_br_keys"] = nn_schluessel(namen, h["Br_NN"])
        h["_braut_keys"] = nn_schluessel(namen, h["Braut_NN"], ist_braut=True)
        for k in h["_br_keys"]:
            heirat_by_br[k].append(h)

    fam_kinder = defaultdict(list)  # Heirat_ID -> [Taufe_ID]

    for t in taufen:
        if ("Taufe->Heirat", t["ID"]) in man_ja:
            hid = man_ja[("Taufe->Heirat", t["ID"])]
            auto_th[t["ID"]] = hid
            fam_kinder[hid].append(t["ID"])
            continue
        tref = t["_ref"]
        if not tref:
            continue
        if not t["_v_keys"]:
            continue

        kand = []
        gesehen = set()
        for k in t["_v_keys"]:
            for h in heirat_by_br.get(k, ()):
                if h["ID"] in gesehen or verboten("Taufe->Heirat", t["ID"], h["ID"]):
                    continue
                gesehen.add(h["ID"])
                diff_tage = (tref - h["_datum"]).days
                # Zeitfenster: -730 Tage (vorehelich, bis 2 Jahre vor Heirat) bis +30 Jahre nach Heirat
                if not (-730 <= diff_tage <= 30 * 365):
                    continue
                # Mutter-Nachname prüfen
                m_keys = t["_m_keys"]
                m_nn_fehlt = not m_keys
                if not m_nn_fehlt and not (m_keys & h["_braut_keys"]):
                    continue
                # Vornamen prüfen
                v_vn_res = vn_vergleich(t["Vater_Vorname"], h["Br_VN"])
                m_vn_res = vn_vergleich(t["Mutter_Vorname"], h["Braut_VN"])
                if v_vn_res == "anders" or m_vn_res == "anders":
                    continue
                punkte = 50
                if v_vn_res == "gleich":
                    punkte += 15
                elif v_vn_res == "teil":
                    punkte += 10
                if m_vn_res == "gleich":
                    punkte += 15
                elif m_vn_res == "teil":
                    punkte += 10
                if not m_nn_fehlt:
                    punkte += 10
                if diff_tage < 0:
                    punkte -= 20
                kand.append((punkte, diff_tage, m_nn_fehlt, h))

        if not kand:
            continue
        kand.sort(key=lambda x: (-x[0], abs(x[1]), x[3]["ID"]))
        p0, diff0, m_fehlt0, h0 = kand[0]

        vn_unklar0 = (nur_zusatz(t["Vater_Vorname"], h0["Br_VN"]) or nur_zusatz(t["Mutter_Vorname"], h0["Braut_VN"]))
        if len(kand) == 1 and diff0 >= 0 and not m_fehlt0 and not vn_unklar0 and p0 >= 75:
            auto_th[t["ID"]] = h0["ID"]
            fam_kinder[h0["ID"]].append(t["ID"])
            auto_zeilen.append([
                "", "Taufe->Heirat", t["ID"], h0["ID"],
                f"Elternpaar = Brautpaar ({h0['Br_VN']} {h0['Br_NN']} ⚭ {h0['Braut_VN']} {h0['Braut_NN']} {h0['Datum_ISO']}), {round(diff0/365.25, 1)} J. nach Heirat"
            ])
        else:
            for p_k, diff_k, m_fehlt_k, h_k in kand[:3]:
                hinw = []
                if diff_k < 0:
                    hinw.append(f"Taufe {abs(diff_k)} T. vor Heirat")
                if m_fehlt_k:
                    hinw.append("Mutter in Taufe ohne Nachname")
                if nur_zusatz(t["Vater_Vorname"], h_k["Br_VN"]) or nur_zusatz(t["Mutter_Vorname"], h_k["Braut_VN"]):
                    hinw.append(f"Vornamen weichen ab, in der Taufe {t['Vater_Vorname']} / {t['Mutter_Vorname']}")
                if len(kand) > 1:
                    hinw.append(f"{len(kand)} mögliche Heiraten")
                grund = f"Brautpaar {h_k['Br_VN']} {h_k['Br_NN']} ⚭ {h_k['Braut_VN']} {h_k['Braut_NN']} {h_k['Datum_ISO']}"
                if hinw:
                    grund += " (" + ", ".join(hinw) + ")"
                vorschlag_zeilen.append(["", "Taufe->Heirat", t["ID"], h_k["ID"], p_k, grund])

    # ------------------------------------------------------------ 3. Ausgaben schreiben
    schreib_csv(AHS / "verknuepfungen_auto.csv",
                ["Entscheidung", "Typ", "Quelle", "Ziel", "Grund"], auto_zeilen)
    schreib_csv(AHS / "verknuepfung_vorschlaege.csv",
                ["Entscheidung", "Typ", "Quelle", "Ziel", "Punkte", "Grund"], vorschlag_zeilen)

    fam_zeilen = []
    for idx, h in enumerate(heiraten, 1):
        kinder = sorted(fam_kinder.get(h["ID"], []), key=lambda tid: tauf_by_id[tid]["Datum_ISO"] or "9999")
        fam_zeilen.append([
            f"AHS_F{idx:04d}",
            h["ID"],
            h["Datum_ISO"],
            h["Br_VN"],
            h["Br_NN"],
            auto_ht.get((h["ID"], "B"), ""),
            h["Braut_VN"],
            h["Braut_NN"],
            auto_ht.get((h["ID"], "F"), ""),
            len(kinder),
            ",".join(kinder),
        ])
    schreib_csv(
        AHS / "ofb_familien.csv",
        ["FID", "Heirat_ID", "Heirat", "Mann_VN", "Mann_NN", "Mann_Taufe_ID",
         "Frau_VN", "Frau_NN", "Frau_Taufe_ID", "Kinder_Anzahl", "Kinder_Taufe_IDs"],
        fam_zeilen,
    )

    n_personen = personen_ids(lies_csv(AHS / "ofb_familien.csv"))

    n_ht_auto = sum(1 for z in auto_zeilen if z[1] == "Heirat->Taufe")
    n_th_auto = sum(1 for z in auto_zeilen if z[1] == "Taufe->Heirat")
    n_ht_vor = sum(1 for z in vorschlag_zeilen if z[1] == "Heirat->Taufe")
    n_th_vor = sum(1 for z in vorschlag_zeilen if z[1] == "Taufe->Heirat")
    fam_mit_kind = sum(1 for z in fam_zeilen if z[9] > 0)
    print(f"Ahsen Verknüpfung abgeschlossen ({len(heiraten)} Heiraten, {len(taufen)} Taufen):")
    print(f"  Heirat->Taufe: {n_ht_auto} automatisch (von {len(heiraten)*2} Partnern), {n_ht_vor} Vorschläge")
    print(f"  Taufe->Heirat: {n_th_auto} automatisch, {n_th_vor} Vorschläge")
    print(f"  Familien mit Kindern: {fam_mit_kind} von {len(heiraten)} Ehen -> ofb_familien.csv")
    print(f"  Personen mit fester ID: {n_personen} -> pid_register.csv")


if __name__ == "__main__":
    main()
