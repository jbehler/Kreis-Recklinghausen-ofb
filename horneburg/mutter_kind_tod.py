#!/usr/bin/env python3
"""Mütter, die kurz vor oder nach ihrem neugeborenen Kind starben (Horneburg).

Sucht in den Sterbebüchern (Kirchenbuch ohne KB014, Standesamt) zu jedem Tod eines Kindes unter einem Jahr
(auch Totgeburten) den Tod einer Frau im Abstand von höchstens FRIST Tagen, deren Name zum Kind passt:
  verknüpft   im OFB ist sie die Mutter des Kindes (Familie, nur bei getauften Kindern möglich)
  eindeutig   Vor- und Nachname der Frau stehen bei den Eltern im Sterbeeintrag des Kindes
  eindeutig   auch: die Bemerkungen der beiden Einträge verweisen aufeinander („vgl. Kind 004-06“)
  Vorschlag   nur der Nachname passt (Kind = Frau, Ehemann der Frau oder Elternangabe des Kindes)
  Geschwister die Frau ist laut eigenem Eintrag Tochter derselben Eltern (wird nicht gezählt)
Dazu kommen aus dem OFB Mütter, die höchstens FRIST Tage nach der Geburt (Taufe) eines Kindes starben,
auch wenn das Kind überlebte (Art „Geburt“), und alle Frauen mit der Todesursache Kindbett (laut
website/todesursachen_gruppen.csv, Art „Ursache“), auch ohne gefundenes Kind.

Ergebnis: mutter_kind_tod_pruefung.csv (Semikolon). Die Spalte Entscheidung (J/N) trägt Jörg ein, sie bleibt
bei jedem neuen Lauf erhalten. Die Website (website/bauen.py) zählt verknüpft, eindeutig, Geburt und J.
Neu laufen lassen nach ofb_link.py: python3 mutter_kind_tod.py
"""
import csv
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

HOR = Path(__file__).resolve().parent
sys.path.insert(0, str(HOR.parent / "website"))
from bauen import alter_aus_angabe, geburt_der_person, datum, lies  # noqa: E402

FRIST = 42          # Tage (Wochenbett nach heutiger Definition der Müttersterblichkeit)
DATEI = HOR / "mutter_kind_tod_pruefung.csv"
KOPF = ["Entscheidung", "Status", "Art", "Abstand_Tage", "Kind_ID", "Kind", "Kind_Tod", "Kind_Alter", "Kind_Eltern",
        "Frau_ID", "Frau", "Frau_Tod", "Frau_Alter", "Frau_Ehepartner", "Frau_Ursache", "Passt", "Kind_PID", "Frau_PID",
        "Link_Kind", "Link_Frau"]
FUELL = {"geb", "geborene", "geborne", "gt", "genannt", "witwe", "wwe", "ehefrau", "verw", "und", "der", "des", "die",
         "von", "vom", "zu", "et", "conjuges", "sohn", "tochter", "kind", "eheleute"}


def norm(t):
    t = unicodedata.normalize("NFC", (t or "").lower())
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("ph", "f"), ("th", "t"), ("y", "i"), ("c", "k")):
        t = t.replace(a, b)
    return t


def woerter(t):
    return {w for w in re.findall(r"[a-z]+", norm(t)) if len(w) >= 3 and w not in FUELL}


def sauber(t):
    return re.sub(r"\s+", " ", (t or "").replace(";", ",").replace("|", "/")).strip()


def ereignisse():
    """Ein Ereignis je Todesfall; Kirchenbuch und Standesamt derselben OFB-Person zusammengefasst."""
    personen = lies(HOR / "ofb_personen.csv")
    pid_von = {}
    for p in personen:
        for i in p["Tod_ID"].split(","):
            if i.strip():
                pid_von[i.strip()] = p["PID"]
    roh = []
    for s in lies(HOR / "sterbefaelle.csv"):
        if s["Signatur"].startswith("KB014"):
            continue
        roh.append({"ID": s["ID"], "Tod": datum(s["Datum_Tod"]) or datum(s["Datum_Begraebnis"]), "VN": s["VN"],
                    "NN": s["NN"], "Geschl": s["Geschl"], "Alter": s["Alter"], "Eltern": s["Eltern"],
                    "Ehepartner": s["Ehepartner"], "Stand": s["Stand_Beruf_Ort"], "Ursache": s["Todesursache"].strip(),
                    "Bemerkung": s["Bemerkung"], "Link": s["Link"]})
    for s in lies(HOR / "standesamt_sterbefaelle.csv"):
        roh.append({"ID": s["ID"], "Tod": datum(s["Datum_Tod_ISO"]), "VN": s["VN"], "NN": s["NN"],
                    "Geschl": s["Geschl"], "Alter": s["Alter"], "Eltern": s["Eltern"], "Ehepartner": s["Ehepartner"],
                    "Stand": s["Stand_Beruf"], "Ursache": "", "Bemerkung": s["Bemerkung"], "Link": s["Link"]})
    ev = {}
    for r in roh:
        if not r["Tod"]:
            continue
        k = pid_von.get(r["ID"], r["ID"])
        if k in ev:                               # zweiter Eintrag desselben Todesfalls
            e = ev[k]
            e["IDs"].append(r["ID"])
            e["Links"].append(r["Link"])
            for f in ("Eltern", "Ehepartner", "Ursache", "Alter", "Stand", "Bemerkung"):
                if r[f] and r[f] not in e[f]:
                    e[f] = (e[f] + " / " + r[f]).strip(" /")
            continue
        ev[k] = {**r, "IDs": [r["ID"]], "Links": [r["Link"]], "PID": k if k.startswith("I") else ""}
    return list(ev.values()), {p["PID"]: p for p in personen}


def ist_kind(e):
    a = e["Alter"]
    if re.search(r"totgeb|Frühgeburt|Neugeboren|ungetauft|in der Geburt", a + " " + e["Ursache"], re.I):
        return True
    w = [alter_aus_angabe(x) for x in a.split(" / ")]
    return any(x is not None and x < 1 for x in w)


def ist_frau(e):
    if e["Geschl"] != "w" or ist_kind(e):
        return False
    w = [x for x in (alter_aus_angabe(x) for x in e["Alter"].split(" / ")) if x is not None]
    if w:
        return 14 <= w[0] <= 55
    return bool(e["Ehepartner"]) or bool(re.search(r"Ehefrau|uxor|Witwe|vidua", e["Stand"], re.I))


def kurz_id(i):
    """HOR_KB009_2-004-05 -> 004-05 (so verweisen die Bemerkungen auf den Nachbareintrag)."""
    m = re.search(r"-(\d{3}-\d{2})$", i)
    return m.group(1) if m else None


def querverweis(kind, frau):
    """Die Einträge verweisen in der Bemerkung aufeinander (z. B. „vgl. Kind 004-06“, „im Arm der Mutter
    (Rosa Jansen, 004-05)“). Nur Kirchenbuch-IDs desselben Buchs."""
    for a, b in ((kind, frau), (frau, kind)):
        for i in b["IDs"]:
            k = kurz_id(i)
            if k and i.startswith("HOR_") and any(j.rsplit("-", 2)[0] == i.rsplit("-", 2)[0] for j in a["IDs"]) \
                    and re.search(r"(?<![\d-])" + re.escape(k) + r"(?![\d-])", a.get("Bemerkung", "")):
                return True
    return False


def geschwister(kind, frau):
    """Die Frau ist laut ihrem eigenen Eintrag Tochter derselben Eltern (z. B. Saarmann 1909)."""
    gemeinsam = woerter(kind["Eltern"]) & woerter(frau["Eltern"])
    return bool(gemeinsam & woerter(kind["NN"])) and len(gemeinsam) >= 3


def passt(kind, frau):
    """(Stufe, Text): 2 = Vor- und Nachname der Frau bei den Eltern des Kindes, 1 = nur Nachname, 0 = nichts."""
    if querverweis(kind, frau):
        return 2, "Einträge verweisen aufeinander"
    eltern = woerter(kind["Eltern"])
    nn_frau = woerter(frau["NN"])
    vn_frau = woerter(frau["VN"])
    if nn_frau & eltern and vn_frau & eltern:
        return 2, "Name der Frau bei den Eltern des Kindes"
    gruende = []
    nn_kind = woerter(kind["NN"])
    if nn_kind & nn_frau:
        gruende.append("gleicher Nachname")
    if nn_kind & woerter(frau["Ehepartner"]):
        gruende.append("Nachname des Kindes beim Ehemann der Frau")
    if nn_frau & eltern:
        gruende.append("Nachname der Frau bei den Eltern des Kindes")
    return (1, ", ".join(gruende)) if gruende else (0, "")


def faelle():
    alt = {}
    if DATEI.exists():
        for z in lies(DATEI):
            if z["Entscheidung"]:
                alt[(z["Kind_ID"], z["Frau_ID"])] = z["Entscheidung"]
    ev, P = ereignisse()
    taufen = {t["ID"]: t for t in lies(HOR / "taufen.csv")}
    familien = {f["FID"]: f for f in lies(HOR / "ofb_familien.csv")}
    kinder = [e for e in ev if ist_kind(e)]
    frauen = sorted((e for e in ev if ist_frau(e)), key=lambda e: e["Tod"])
    zeilen, schon = [], set()

    def mutter_im_ofb(kind):
        p = P.get(kind["PID"])
        f = familien.get(p["Eltern_Familie"]) if p else None
        return f["Frau"] if f else ""

    def zeile(status, art, kind, frau, abstand, text, kind_tod="", kind_alter=""):
        schluessel = (kind["IDs"][0] if kind.get("IDs") else kind.get("PID", ""), frau["IDs"][0])
        schon.add(schluessel)
        zeilen.append({"Entscheidung": alt.get(schluessel, ""), "Status": status, "Art": art, "Abstand_Tage": abstand,
                       "Kind_ID": schluessel[0], "Kind": sauber(f"{kind['VN']} {kind['NN']}"),
                       "Kind_Tod": kind_tod or (kind["Tod"].isoformat() if kind.get("Tod") else ""),
                       "Kind_Alter": sauber(kind_alter or kind.get("Alter", "")), "Kind_Eltern": sauber(kind.get("Eltern", "")),
                       "Frau_ID": ",".join(frau["IDs"]), "Frau": sauber(f"{frau['VN']} {frau['NN']}"),
                       "Frau_Tod": frau["Tod"].isoformat(), "Frau_Alter": sauber(frau["Alter"]),
                       "Frau_Ehepartner": sauber(frau["Ehepartner"]), "Frau_Ursache": sauber(frau["Ursache"]),
                       "Passt": text, "Kind_PID": kind.get("PID", ""), "Frau_PID": frau["PID"],
                       "Link_Kind": " ".join(kind.get("Links", [])), "Link_Frau": " ".join(frau["Links"])})

    for k in kinder:
        for f in frauen:
            d = (f["Tod"] - k["Tod"]).days
            if abs(d) > FRIST:
                continue
            if f["PID"] and f["PID"] == mutter_im_ofb(k):
                zeile("verknüpft", "Kindstod", k, f, d, "Mutter laut OFB")
                continue
            stufe, text = passt(k, f)
            if stufe and stufe < 2 and geschwister(k, f):
                zeile("Geschwister", "Kindstod", k, f, d, "Frau ist laut ihrem Eintrag Tochter derselben Eltern")
                continue
            if stufe:
                zeile("eindeutig" if stufe == 2 else "Vorschlag", "Kindstod", k, f, d, text)

    # Mutter starb kurz nach der Geburt (Taufe) eines Kindes, das Kind kann überlebt haben (nur über das OFB)
    frau_ev = {f["PID"]: f for f in frauen if f["PID"]}
    for fam in familien.values():
        f = frau_ev.get(fam["Frau"])
        if not f:
            continue
        for c in (c.strip() for c in fam["Kinder"].split(",")):
            p = P.get(c)
            if not p:
                continue
            g, art = geburt_der_person(p, taufen)
            if not g or not 0 <= (f["Tod"] - g).days <= FRIST:
                continue
            kind = {"PID": c, "VN": p["Vorname"], "NN": p["Familienname"], "IDs": [p["Taufe_ID"]], "Links": []}
            if (p["Taufe_ID"], f["IDs"][0]) in schon or any(z["Kind_PID"] == c and z["Frau_PID"] == f["PID"] for z in zeilen):
                continue
            zeile("verknüpft", "Geburt", kind, f, (f["Tod"] - g).days, f"Mutter laut OFB, {art} {g.isoformat()}",
                  kind_tod=p["Tod"], kind_alter="")
    # Todesursache Kindbett, auch ohne gefundenes Kind
    gruppen = {z["Ursache"]: z["Gruppe"] for z in lies(HOR.parent / "website" / "todesursachen_gruppen.csv")}
    mit_kind = {z["Frau_ID"] for z in zeilen if gezaehlt(z)}
    for f in frauen:
        if ",".join(f["IDs"]) in mit_kind:
            continue
        if any(gruppen.get(u.strip()) == "Kindbett" for u in f["Ursache"].split(" / ")):
            zeile("Ursache Kindbett", "Ursache", {"VN": "", "NN": "", "IDs": [""], "Links": []}, f, "", "Todesursache Kindbett")
    zeilen.sort(key=lambda z: (z["Frau_Tod"], z["Kind_ID"]))
    return zeilen


def gezaehlt(z):
    return z["Entscheidung"] == "J" or (z["Entscheidung"] != "N" and z["Status"] in ("verknüpft", "eindeutig", "Ursache Kindbett"))


def muetter(zeilen):
    """Gezählte Mütter, je Todesfall einmal (Kirchenbuch und Standesamt, die im OFB nicht verknüpft sind:
    gleicher erster Vorname, höchstens 3 Tage Abstand)."""
    erg = []
    for z in zeilen:
        if not gezaehlt(z):
            continue
        tod, vn = date.fromisoformat(z["Frau_Tod"]), (z["Frau"].split() or [""])[0].lower()
        if any(abs((date.fromisoformat(e["Frau_Tod"]) - tod).days) <= 3 and (e["Frau"].split() or [""])[0].lower() == vn
               for e in erg):
            continue
        erg.append(z)
    return erg


def main():
    zeilen = faelle()
    with open(DATEI, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, KOPF, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(zeilen)
    from collections import Counter
    print(Counter(z["Status"] + " / " + z["Art"] for z in zeilen))
    print(f"{len(muetter(zeilen))} Mütter gezählt, "
          f"{len({z['Frau_ID'] for z in zeilen if z['Status'] == 'Vorschlag' and not z['Entscheidung']})} Frauen mit offenem Vorschlag "
          f"-> {DATEI.name}")


if __name__ == "__main__":
    main()
