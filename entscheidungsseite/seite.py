#!/usr/bin/env python3
"""Baut eine Entscheidungsseite nach entscheidungsseite/STANDARD.md.

Aufruf:
  python3 entscheidungsseite/seite.py <daten.json> <zielordner>

Schreibt <zielordner>/index.html (Vorlage mit eingebetteten Daten) und prüft,
ob alle Bilddateien aus daten.json im Zielordner liegen. Der Zielordner gehört
NICHT ins Repository (Matricula-Ausschnitte sind CC BY-NC-ND), z. B. ins
Scratchpad oder nach ~/entscheidungen/<thema>/.

Als Modul für eigene Paket-Skripte:
  from seite import ausschnitt, bauen
  ausschnitt("scans/KB003/KB003_005.jpg", (x0, y0, x1, y1), ziel / "img/005-01_a.jpg")
  bauen(daten, ziel)
"""
import json
import os
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
VORLAGE = HIER / "vorlage.html"
PLATZHALTER = "/*DATEN*/"
OPTIONEN_W = {"J", "N", "E"}


def ausschnitt(quelle, box, ziel, breite=1100, grau=False):
    """Schneidet box=(x0,y0,x1,y1) in Pixeln aus quelle aus und speichert als JPEG.
    Werte zwischen 0 und 1 gelten als Anteil der Bildbreite bzw. -höhe."""
    from PIL import Image, ImageOps
    bild = Image.open(quelle).convert("RGB")
    w, h = bild.size
    if all(0 <= v <= 1 for v in box):
        box = (box[0] * w, box[1] * h, box[2] * w, box[3] * h)
    c = bild.crop(tuple(int(round(v)) for v in box))
    if grau:
        c = ImageOps.autocontrast(c.convert("L")).convert("RGB")
    if c.width != breite:
        c = c.resize((breite, round(c.height * breite / c.width)), Image.LANCZOS)
    Path(ziel).parent.mkdir(parents=True, exist_ok=True)
    c.save(ziel, "JPEG", quality=80)
    return ziel


def pruefen(daten, ziel=None):
    """Gibt eine Liste von Fehlern zurück (leer = in Ordnung)."""
    fehler = []
    for k in ("titel", "kennung", "pakete"):
        if not daten.get(k):
            fehler.append(f"Pflichtangabe fehlt: {k}")
    opt = daten.get("optionen") or [{"w": w} for w in OPTIONEN_W]
    if not all(o.get("w") for o in opt):
        fehler.append("jede Option braucht w")
    schluessel = set()
    for p in daten.get("pakete", []):
        for e in p.get("eintraege", []):
            if not e.get("id") or not e.get("k"):
                fehler.append(f"Paket {p.get('paket')}: Eintrag ohne id oder k")
            for b in e.get("bilder", []):
                if not b.get("quelle"):
                    fehler.append(f"{e.get('id')}: Bild ohne quelle")
                if b.get("datei") and ziel and not (Path(ziel) / b["datei"]).exists():
                    fehler.append(f"{e.get('id')}: Bilddatei fehlt: {b['datei']}")
                if b.get("datei") and not b.get("link"):
                    fehler.append(f"{e.get('id')}: Bild ohne Link zum Original")
            if not e.get("felder"):
                fehler.append(f"{e.get('id')}: keine Felder")
            for f in e.get("felder", []):
                s = f"{p.get('paket')}|{e.get('k')}|{f.get('feld')}"
                if s in schluessel:
                    fehler.append(f"doppelt: {s}")
                schluessel.add(s)
                if not f.get("werte"):
                    fehler.append(f"{e.get('id')} {f.get('feld')}: keine werte")
    return fehler


def bauen(daten, ziel):
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    fehler = pruefen(daten, ziel)
    if fehler:
        raise SystemExit("Fehler in daten.json:\n  " + "\n  ".join(fehler))
    html = VORLAGE.read_text(encoding="utf-8")
    assert html.count(PLATZHALTER) == 1
    js = json.dumps(daten, ensure_ascii=False).replace("</", "<\\/")
    (ziel / "index.html").write_text(html.replace(PLATZHALTER, js), encoding="utf-8")
    (ziel / "daten.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(e["felder"]) for p in daten["pakete"] for e in p["eintraege"])
    print(f"{ziel / 'index.html'}: {sum(len(p['eintraege']) for p in daten['pakete'])} Einträge, {n} Felder")
    return ziel / "index.html"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    quelle, ziel = sys.argv[1], sys.argv[2]
    repo = HIER.parent
    if os.path.commonpath([Path(ziel).resolve(), repo]) == str(repo):
        sys.exit("Zielordner liegt im Repository – bitte außerhalb ablegen (Bildlizenzen).")
    bauen(json.load(open(quelle, encoding="utf-8")), ziel)
