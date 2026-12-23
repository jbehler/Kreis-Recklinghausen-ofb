"""Sichern eines geprüften Bildes mit den vorhandenen Ortskonvertern."""
import csv
import io
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from kurz import REGISTER, langzeile


def tabelle(pfad):
    with pfad.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter=";")


def bereiche(ordner, sig):
    """Vereinbarte Teilerfassung eines Buches aus <ordner>/teilerfassung.csv (Signatur;von;bis;Grund).
    Eine Zeile je Bildbereich. Leere Liste, wenn das ganze Buch erfasst wird."""
    pfad = ordner / "teilerfassung.csv"
    if not pfad.exists():
        return []
    return [(int(r["von"]), int(r["bis"]), r.get("Grund", "")) for r in tabelle(pfad) if r["Signatur"] == sig]


def bildliste(ort, sig):
    """Scanordner und Bildindex. P 7 (P7_867) liegt unter scans/LAV_P7_00867 mit den Spalten des Landesarchivs."""
    scans = ort / "scans" / (f"LAV_P7_{int(sig[3:]):05d}" if sig.startswith("P7_") else sig)
    index = {}
    for r in tabelle(scans / "index.csv"):
        r["Link"] = r.get("Matricula_Link") or r["DFG_Link"]
        index[int(r.get("pg") or r["Bild"])] = r
    return scans, index


def fertig(pfad, sig):
    if not pfad.exists():
        return set()
    return {int(t[1]) for z in pfad.read_text(encoding="utf-8-sig").splitlines()
            if len(t := z.split()) >= 3 and t[0] == sig and t[2] == "fertig"}


def ziel(ort, art):
    if ort.name == "ahsen" and art in ("taufen", "heiraten"):
        return ort / f"{art}_ahsen_alle.csv"
    return ort / f"{art}_{ort.name}.csv"


def letzter(ort, art, sig, bild):
    """Letzter Eintrag und letzte Registernummer vor dem Bild, inklusive Sonstiges."""
    datei = ziel(ort, art)
    nummern = {}
    daten = {}
    if not datei.exists():
        return None, ""
    for r in tabelle(datei):
        if r["Signatur"] != sig:
            continue
        i = int(r.get("Bild") or r["Matricula_Bild"])
        if i >= bild:
            continue
        daten[i] = r.get("Datum_ISO") or r.get("Datum_Tod")
        if m := REGISTER.search(r["Bemerkung"]):
            nummern[i] = tuple(map(int, m.groups()))
    sonst = ort / f"{art}_{ort.name}_sonstiges.csv"
    if sonst.exists():
        with sonst.open(encoding="utf-8-sig", newline="") as f:
            for z in csv.reader(f, delimiter=";"):
                if len(z) < 3 or z[0] != sig:
                    continue
                i = z[2] if ort.name == "waltrop" and art == "sterbefaelle" else z[1]
                if not i.isdigit() or int(i) >= bild:
                    continue
                if m := REGISTER.search(" ".join(z)):
                    nr, jahr = map(int, m.groups())
                    n, j = nummern.get(int(i), (0, 0))
                    if (jahr, nr) > (j, n):
                        nummern[int(i)] = nr, jahr
    return (nummern[max(nummern)] if nummern else None,
            daten[max(daten)] if daten else "")


def anhaengen(alt, zeilen):
    ende = b"\r\n" if b"\r\n" in alt else b"\n"
    if alt and not alt.endswith(b"\n"):
        alt += ende
    return alt + b"".join(z.encode("utf-8") + ende for z in zeilen)


def direkt(datei, zeilen, sig, bild, link):
    alt = datei.read_bytes()
    kopf = next(csv.reader(io.StringIO(alt.decode("utf-8-sig")), delimiter=";"))
    if any(r["Signatur"] == sig and int(r["Bild"]) == bild for r in tabelle(datei)):
        raise ValueError(f"{datei.name} enthält bereits Bild {bild}")
    puffer = io.StringIO(newline="")
    writer = csv.DictWriter(puffer, kopf, delimiter=";")
    for r in zeilen:
        writer.writerow(dict(r, Signatur=sig, Bild=f"{bild:03d}", Link=link))
    return anhaengen(alt, puffer.getvalue().splitlines())


def konvertieren(ort, ordner, art, sig, bild, lesung):
    """Erst in einer isolierten Kopie bauen. Bestandsänderungen außerhalb des Bildes stoppen."""
    skript = (ort.name if art == "taufen" else art) + "2csv.py"
    if not (ort / skript).is_file():
        raise ValueError("Für dieses Buch gibt es noch keinen Ortskonverter")
    neu = {}
    stamm = f"{sig}_{bild:03d}-{bild:03d}"
    nr = f"{bild:03d}" if art != "taufen" else str(bild)
    if lesung.eintraege:
        neu[ordner / (stamm+".txt")] = anhaengen(b"", [
            langzeile(r, nr, art) for r in lesung.eintraege])
    if lesung.sonstiges:
        zeilen = []
        for r in lesung.sonstiges:
            zusatz = ", ".join(f"{k}={r[k]}" for k in ("ID", "Datum_ISO", "Unsicher", "Ausschnitt") if r[k])
            inhalt = r["Bemerkung"] + (f" ({zusatz})" if zusatz else "")
            zeilen.append("|".join([nr, r["KB_Seite"], r["Art"], r["Datum_Quelle"], inhalt]))
        neu[ordner / (stamm+"_sonstiges.txt")] = anhaengen(b"", zeilen)
    if any(p.exists() for p in neu):
        raise ValueError("Rohdatei bereits vorhanden")
    for p in ordner.glob(f"{sig}_*.txt"):
        if not re.fullmatch(re.escape(sig)+r"_\d+-\d+(_sonstiges)?\.txt", p.name):
            continue
        for z in p.read_text(encoding="utf-8-sig").splitlines():
            if z.startswith("#"):
                continue
            t = z.split("|")
            i = 0 if "_sonstiges" in p.name else 1
            if len(t) > i and t[i].isdigit() and int(t[i]) == bild:
                raise ValueError(f"Bild {bild} schon teilweise in {p.name}")
    with tempfile.TemporaryDirectory() as tmp:
        basis = Path(tmp)
        kopie = basis / ordner.relative_to(ort)
        kopie.mkdir(parents=True)
        for p in (*ordner.glob("KB*_*.txt"), *ordner.glob("ZR*_*.txt"), *ordner.glob("P7_*.txt")):
            shutil.copyfile(p, kopie / p.name)
        for p, daten in neu.items():
            (kopie / p.name).write_bytes(daten)
        for name in (skript, "dubletten.py", f"{art}_{ort.name}_dubletten.csv"):
            if (ort / name).exists():
                shutil.copyfile(ort / name, basis / name)
        lauf = subprocess.run([sys.executable, "-X", "utf8", str(basis / skript)],
                              capture_output=True, encoding="utf-8", check=False)
        if lauf.returncode or "  !" in lauf.stdout:
            raise ValueError(lauf.stdout + lauf.stderr)
        for p in basis.glob("*.csv"):
            datei = ort / p.name
            if datei == ziel(ort, art) and datei.exists():
                alt = {r["ID"]: r for r in tabelle(datei)}
                erzeugt = {r["ID"]: r for r in tabelle(p)}
                erwartet = {r["ID"] for r in lesung.eintraege}
                if erzeugt.keys() - alt.keys() != erwartet or any(erzeugt.get(i) != r for i, r in alt.items()):
                    raise ValueError(f"Abweichung vom Bestand in {datei.name}, Übernahme gestoppt")
            if "_sonstiges" in p.name and datei.exists():
                with datei.open(encoding="utf-8-sig", newline="") as a, p.open(encoding="utf-8-sig", newline="") as b:
                    if Counter(map(tuple, csv.reader(a, delimiter=";"))) - Counter(map(tuple, csv.reader(b, delimiter=";"))):
                        raise ValueError(f"Fehlende bisherige Notizen in {datei.name}")
            neu[datei] = p.read_bytes()
    return neu


def sichern(ort, ordner, art, sig, bild, link, lesung):
    fort = ordner / "fortschritt.txt"
    if bild in fertig(fort, sig):
        raise ValueError("Bild bereits fertig")
    if ort.name == "waltrop" and art == "sterbefaelle":
        neu = {}
        for ende, zeilen in [("", lesung.eintraege), ("_sonstiges", lesung.sonstiges)]:
            p = ort / f"sterbefaelle_waltrop{ende}.csv"
            daten = direkt(p, zeilen, sig, bild, link)
            if zeilen:
                neu[p] = daten
    else:
        neu = konvertieren(ort, ordner, art, sig, bild, lesung)
    neu[fort] = anhaengen(fort.read_bytes() if fort.exists() else b"", [f"{sig} {bild:03d} fertig"])
    vorher = {p: p.read_bytes() if p.exists() else None for p in neu}
    geschrieben = []
    try:
        for p, daten in neu.items():
            if vorher[p] == daten:
                continue
            with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
                f.write(daten)
            temp = Path(f.name)
            try:
                temp.replace(p)
            finally:
                temp.unlink(missing_ok=True)
            geschrieben.append(p)
    except BaseException:
        for p in reversed(geschrieben):
            if vorher[p] is None:
                p.unlink()
            else:
                p.write_bytes(vorher[p])
        raise
