"""Nur angeforderte Bilder (Matricula, Landesarchiv NRW) laden. Alle Ausschnitte bleiben lokal."""
import io
import time
import urllib.request
from urllib.parse import urlparse
from PIL import Image, ImageOps


def original(verzeichnis, eintrag, testdatei):
    pfad = verzeichnis / eintrag["Datei"]
    if pfad.parent != verzeichnis:
        raise ValueError("Ungültiger Dateiname im Bildindex")
    if not pfad.exists() and testdatei and testdatei.exists():
        pfad = testdatei
    if not pfad.exists():
        url = eintrag["Bild_URL"]
        if urlparse(url).scheme != "https" or urlparse(url).hostname not in (
                "hosted-images.matricula-online.eu", "www.landesarchiv-nrw.de"):
            raise ValueError("Unbekannte Bildadresse im Index")
        anfrage = urllib.request.Request(url, headers={"User-Agent": "OFB (private Familienforschung)"})
        with urllib.request.urlopen(anfrage, timeout=60) as antwort:
            daten = antwort.read()
        with Image.open(io.BytesIO(daten)) as im:
            im.load()
        pfad.write_bytes(daten)
        time.sleep(1)
    return pfad


# Grenzen der hochauflösenden Claude-Modelle (Anthropic-Doku Vision): lange Kante und Bildtokens je Bild.
CLAUDE_KANTE, CLAUDE_TOKENS = 2576, 4784


def ausschnitte(pfad, ziel, fliesstext, detail=None, originalgroesse=False, nativ=False):
    """nativ: Kacheln nicht verkleinern (Modelltest Claude), Details mindestens in Originalgröße."""
    ziel.mkdir(parents=True, exist_ok=True)
    with Image.open(pfad) as im:
        if detail:
            teile = [("detail", *detail, 1450)]
        else:
            baender = [(0, .37), (.33, .7), (.66, 1)] if fliesstext else [(0, .55), (.50, 1)]
            teile = [(f"{seite}{i}", x, y, rechts, unten, 1100 if fliesstext else 900)
                     for seite, x, rechts in [("L", 0, .52), ("R", .48, 1)]
                     for i, (y, unten) in enumerate(baender, 1)]
        for name, x, y, rechts, unten, breite in teile:
            teil = im.crop((round(x*im.width), round(y*im.height),
                            round(rechts*im.width), round(unten*im.height)))
            if fliesstext and not detail:
                teil = ImageOps.autocontrast(teil.convert("L"))
            # Kleine Vorlagen behalten ihre native Auflösung. Details separat vergrößern.
            if originalgroesse:
                breite = teil.width
            elif nativ:
                breite = max(breite, teil.width) if detail else teil.width
            elif not detail:
                breite = min(breite, teil.width)
            teil = teil.resize((breite, max(1, round(teil.height*breite/teil.width))), Image.Resampling.LANCZOS)
            teil.save(ziel / f"{name}.jpg", quality=94)
            if nativ and (max(teil.size) > CLAUDE_KANTE or
                          -(-teil.width // 28) * -(-teil.height // 28) > CLAUDE_TOKENS):
                print(f"Hinweis: {name}.jpg {teil.width}x{teil.height} über der Claude-Grenze, wird beim Lesen verkleinert")
