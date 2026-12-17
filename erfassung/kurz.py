"""Verlustfreie Kurzform für ein Bild. Erst prüfen, dann ins Zielformat umsetzen."""
from dataclasses import dataclass, field
from datetime import date
import re

FELDER = {
    "taufen": "Datum_Quelle Datum_ISO Kind_Vorname Geschlecht Vater_Vorname Vater_Nachname Vater_Ort_Hof Mutter_Vorname Mutter_Nachname Pate1 Pate2 Pate3",
    "sterbefaelle": "Datum_Quelle Datum_Tod Datum_Begraebnis VN NN Geschl Alter Stand_Beruf_Ort Eltern Ehepartner Todesursache Sakramente",
    "heiraten": "Datum_Quelle Datum_ISO Br_VN Br_NN Br_Herkunft_Stand Br_Eltern Braut_VN Braut_NN Braut_Herkunft_Stand Braut_Eltern Zeuge1 Zeuge2 Zeuge3 Witwenstand",
}
SONST = "Art Datum_Quelle Datum_ISO"
REGISTER = re.compile(r"\bNr\.\s*(\d+)\s*/\s*(\d{4})\b")
MONATE = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
GEBURT = re.compile(r"\bgeb(?:oren|\.)\s+(?:(\d{1,2})\.(\d{1,2})\.(\d{4})\b|"
                    r"(?:\w+\s+)?/(\d{1,2})/\s+(" + "|".join(MONATE) + r")\b)", re.I)


def schema(art):
    return ("Nr " + FELDER.get(art, SONST) + " Unsicher Bemerkung Ausschnitt").split()


def datum(s):
    if s in ("", "?"):
        return s
    if re.fullmatch(r"\d{8}", s):
        s = f"{s[:4]}-{s[4:6]}-{s[6:]}"
    if not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", s):
        raise ValueError(f"Datumsformat {s!r}")
    date.fromisoformat(s + "-01" * (2 - s.count("-")))
    return s


def grenzen(x, y, rechts, unten):
    if not (0 <= x < rechts <= 1 and 0 <= y < unten <= 1):
        raise ValueError("Ausschnitt außerhalb des Bildes oder vertauschte Grenzen")


def taufnotiz(s):
    """Optionale Vorlage nur für gleichförmig aufgebaute Bemerkungen."""
    if not s.startswith("@"):
        return s
    nr, geb, zeit, stand, beruf, pfarrer = s[1:].split("~")
    if not re.fullmatch(r"\d+/\d{4}", nr) or stand not in ("e", "u") or len(geb) != 8:
        raise ValueError("Vorlage @Nr/Jahr~JJJJMMTT~Zeit~e oder u~Beruf~Taufender prüfen")
    tag = date.fromisoformat(datum(geb))
    teile = [f"Nr. {nr}", f"geb. {tag.day}.{tag.month}.{tag.year} {zeit}".rstrip(),
             "ehelich" if stand == "e" else "unehelich"]
    if beruf:
        teile.append("Vater " + beruf)
    if pfarrer:
        teile.append("Taufender " + pfarrer)
    return "; ".join(teile)


def geburt_pruefen(notiz, taufe):
    m = GEBURT.search(notiz)
    if not m or len(taufe) != 10:
        return None
    tag = date.fromisoformat(taufe)
    if m[1]:
        try:
            geburt = date(int(m[3]), int(m[2]), int(m[1]))
        except ValueError:
            return "Geburtsdatum ungültig"
        auffaellig = geburt > tag
    else:
        # Bei fehlendem Jahr nur innerhalb desselben Monats auf Widerspruch hinweisen.
        auffaellig = MONATE[tag.month - 1].lower() == m[5].lower() and int(m[4]) > tag.day
    if auffaellig:
        return f"Taufe {taufe} vor möglicher Geburt ({m[0]})"


@dataclass
class Lesung:
    eintraege: list = field(default_factory=list)
    sonstiges: list = field(default_factory=list)
    hinweise: list = field(default_factory=list)
    nummern: list = field(default_factory=list)
    nummer_fehlt: bool = False


def lesen(text, buch, bild, art):
    aus = Lesung()
    seite = None
    letzte = 0
    for pos, zeile in enumerate(text.splitlines(), 1):
        if not zeile.strip():
            continue
        try:
            if zeile.startswith("#"):
                kennung, nummer, seite, links, rechts = zeile[1:].split("|")
                if kennung != buch or int(nummer) != bild:
                    raise ValueError("Kopf passt nicht zu Buch oder Bild")
                grenzen(float(links), 0, float(rechts), 1)
                continue
            if seite is None:
                raise ValueError("Bildkopf fehlt")
            sonst = zeile.startswith("!")
            werte = zeile[int(sonst):].split("|")
            spalten = schema("sonstiges" if sonst else art)
            if len(werte) != len(spalten):
                raise ValueError(f"{len(werte)} statt {len(spalten)} Felder")
            r = dict(zip(spalten, werte))
            nr = r.pop("Nr")
            ident = ""
            if nr or not sonst:
                if not re.fullmatch(r"\d{1,2}", nr) or int(nr) <= letzte:
                    raise ValueError("Bildposition fehlt, doppelt oder rückläufig")
                letzte = int(nr)
                ident = f"{buch}-{bild:03d}-{letzte:02d}"
            if sonst and not r["Art"].strip():
                raise ValueError("Art der Notiz fehlt")
            if not sonst and art == "taufen":
                r["Bemerkung"] = taufnotiz(r["Bemerkung"])
            if not sonst and not any(v.strip() for k, v in r.items()
                                      if k not in ("Unsicher", "Bemerkung", "Ausschnitt", "Geschlecht", "Geschl")):
                raise ValueError("Eintrag ohne Inhalt")
            for k, v in r.items():
                if k in ("Datum_ISO", "Datum_Tod", "Datum_Begraebnis"):
                    r[k] = datum(v)
                if k in ("Geschlecht", "Geschl") and v not in ("m", "w", "?"):
                    raise ValueError("Geschlecht m/w/? erwartet")
                if "?" in v and not r["Unsicher"].strip():
                    raise ValueError(f"Unsicher fehlt für {k}")
                if "?" in v and k not in ("Unsicher", "Bemerkung") and not k.startswith("Datum"):
                    kurz = k.replace("_Vorname", "_VN").replace("_Nachname", "_NN")
                    kurz = {"Kind_VN": "Kind", "Geschlecht": "Geschl"}.get(kurz, kurz)
                    if not any(name in r["Unsicher"] for name in (k, kurz)):
                        aus.hinweise.append(f"{ident} Feld {k} in Unsicher prüfen")
            if not sonst and art == "taufen":
                if hinweis := geburt_pruefen(r["Bemerkung"], r["Datum_ISO"]):
                    aus.hinweise.append(f"{ident} {hinweis}")
            if not sonst:
                iso = r.get("Datum_ISO", r.get("Datum_Tod"))
                if len(iso) != 10:
                    aus.hinweise.append(f"{ident} unvollständiges Datum prüfen")
                if aus.eintraege:
                    vorher = aus.eintraege[-1]
                    alt = vorher.get("Datum_ISO", vorher.get("Datum_Tod"))
                    if len(alt) == len(iso) == 10 and iso < alt:
                        aus.hinweise.append(f"{ident} Datum vor dem vorigen Eintrag")
            if r.get("Datum_Tod") and len(r["Datum_Tod"]) == len(r["Datum_Begraebnis"]) == 10:
                if r["Datum_Tod"] > r["Datum_Begraebnis"]:
                    aus.hinweise.append(f"{ident} Begräbnis vor Tod")
            if r["Ausschnitt"] or not sonst:
                y, unten = (int(w) / 1000 for w in r["Ausschnitt"].split())
                grenzen(float(links), y, float(rechts), unten)
                r["Ausschnitt"] = " ".join(f"{n:.3f}" if round(n, 2) != n else f"{n:.2f}"
                                          for n in (float(links), y, float(rechts), unten))
            treffer = REGISTER.search(r["Bemerkung"])
            if treffer and (not sonst or nr):
                aus.nummern.append(tuple(map(int, treffer.groups())))
            elif buch in {"WAL_KB028", "DAT_KB022", "DAT_KB024", "DAT_KB028",
                          "WAL_KB022_1", "WAL_KB026", "AHS_KB015"} and (not sonst or nr):
                aus.nummer_fehlt = True
                aus.hinweise.append(f"{ident} Registernummer fehlt")
            if r["Unsicher"]:
                aus.hinweise.append(f"{ident or pos} prüfen: {r['Unsicher']}")
            r.update(ID=ident, KB_Seite=seite)
            (aus.sonstiges if sonst else aus.eintraege).append(r)
        except ValueError as fehler:
            raise ValueError(f"Zeile {pos}: {fehler}") from fehler
    if not aus.eintraege and not aus.sonstiges:
        raise ValueError("Keine Lesung. Leere Bilder als Sonstiges melden.")
    return aus


def folge(nummern, davor=None):
    for nr, jahr in nummern:
        if davor:
            n, j = davor
            if jahr < j or nr != (n+1 if jahr == j else 1):
                yield f"Nummernfolge prüfen: {n}/{j} → {nr}/{jahr}"
        davor = nr, jahr


def langzeile(r, bild, art):
    return "|".join([r["ID"], str(bild), r["KB_Seite"]] + [r[k] for k in schema(art)[1:]])
