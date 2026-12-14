"""
title: Matricula-Testbilder (OFB-Modelltest)
description: Lädt die 10 Testbilder des OFB-Modelltests (Taufbücher Horneburg und Datteln) von Matricula und gibt Übersichten und Ausschnitte als Bild an das Modell zurück. Enthält keine Lesungen.
author: OFB Kreis Recklinghausen
version: 0.1
requirements: pillow
"""

# Werkzeug für Open WebUI (Workspace -> Tools -> neu, diesen Text einfügen, speichern).
# Das Modell bekommt nur Bilder, keine vorhandenen Lesungen (Blindtest).
# Bildlizenz Matricula: CC BY-NC-ND (Bistumsarchiv Münster), nur für den privaten Test.
# Rückgabe als "data:image/jpeg;base64,..." – laut Open-WebUI-Doku (reference/plugins/tools,
# "What can a tool return?") erhält das Modell dann das Bild angehängt.

import asyncio
import base64
import io

import httpx
from pydantic import BaseModel, Field

# Test-ID: (Jahre, Art, Matricula-Link, Bild-URL) – aus modelltest/testbilder.csv, ohne Referenzangaben
TESTBILDER = {
    "HOR_KB001_1_004": ("1651–1652", "sehr früh, Latein, Fließtext", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=4", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB01-01_T_1642-1712/Horneburg-StMariaMagdalena_KB01-01_T_005.jpg"),
    "HOR_KB001_1_020": ("1664–1665", "früh, Latein, Fließtext", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=20", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB01-01_T_1642-1712/Horneburg-StMariaMagdalena_KB01-01_T_037.jpg"),
    "HOR_KB001_1_047": ("1698–1700", "um 1700, Latein, Fließtext", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB001_1/?pg=47", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB01-01_T_1642-1712/Horneburg-StMariaMagdalena_KB01-01_T_091.jpg"),
    "HOR_KB002_1_025": ("1748–1749", "Mitte 18. Jh., Latein, Fließtext", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB002_1/?pg=25", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB02-01_T_1712-1778/Horneburg-StMariaMagdalena_KB002-1_T_024.jpg"),
    "HOR_KB003_007": ("1781–1782", "spätes 18. Jh., Latein, Fließtext", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB003/?pg=7", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB03_T_1779-1835/Horneburg-StMariaMagdalena_KB03_T_005.jpg"),
    "HOR_KB003_049": ("1824–1825", "frühes 19. Jh.", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB003/?pg=49", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB03_T_1779-1835/Horneburg-StMariaMagdalena_KB03_T_085.jpg"),
    "HOR_KB006_1_019": ("1845", "Tabelle, deutsche Kurrent", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB006_1/?pg=19", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB06-01_T_1833-1862/Horneburg-StMariaMagdalena_KB06-01_T_017.jpg"),
    "HOR_KB007_041": ("1884–1885", "Tabelle, Kurrent", "https://data.matricula-online.eu/de/deutschland/muenster/horneburg-st-maria-magdalena/KB007/?pg=41", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/H/Horneburg/Taufen/Horneburg-StMariaMagdalena_KB07_T_1863-1911/Horneburg-StMariaMagdalena_KB07_T_039.jpg"),
    "DAT_KB024_071": ("1861", "Tabelle, Kurrent (Datteln)", "https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB024/?pg=71", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/D/Datteln/Taufen/Datteln-StAmandus_KB24_T_1854-1877/Datteln-StAmandus_KB24_T_134.jpg"),
    "DAT_KB028_005": ("1878", "Tabelle, Kurrent (Datteln)", "https://data.matricula-online.eu/de/deutschland/muenster/datteln-st-amandus/KB028/?pg=5", "https://hosted-images.matricula-online.eu/images/matricula/BiAM/Matricula/D/Datteln/Taufen/Datteln-StAmandus_KB28_T_1878-1898/Datteln-StAmandus_KB28_T_006.jpg"),
}

_CACHE = {}  # Test-ID -> Bilddaten (bytes), nur im Arbeitsspeicher


class Tools:
    class Valves(BaseModel):
        max_breite: int = Field(default=2000, description="Größte Breite eines zurückgegebenen Ausschnitts in Pixeln")
        jpeg_qualitaet: int = Field(default=90, description="JPEG-Qualität der Ausschnitte (1–95)")

    def __init__(self):
        self.valves = self.Valves()

    async def _laden(self, test: str) -> bytes:
        if test not in _CACHE:
            url = TESTBILDER[test][3]
            async with httpx.AsyncClient(timeout=90, follow_redirects=True,
                                         headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"}) as c:
                r = await c.get(url)
                r.raise_for_status()
                _CACHE[test] = r.content
        return _CACHE[test]

    def _ausschnitt(self, daten: bytes, x_von, y_von, x_bis, y_bis, breite, graustufen) -> bytes:
        from PIL import Image, ImageOps
        im = Image.open(io.BytesIO(daten))
        im.load()
        W, H = im.size
        box = (int(W * x_von), int(H * y_von), int(W * x_bis), int(H * y_bis))
        im = im.crop(box)
        if graustufen:
            im = ImageOps.autocontrast(im.convert("L"), cutoff=1)
        else:
            im = im.convert("RGB")
        breite = max(200, min(int(breite), self.valves.max_breite))
        if im.width != breite:
            im = im.resize((breite, max(1, round(im.height * breite / im.width))), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=max(1, min(95, self.valves.jpeg_qualitaet)))
        return buf.getvalue()

    async def testbilder_liste(self) -> str:
        """
        Listet die Testbilder des Modelltests: Test-ID, Jahre und Art der Einträge.
        """
        zeilen = ["Test-ID | Jahre | Art"]
        for k, (jahre, art, _, _) in TESTBILDER.items():
            zeilen.append(f"{k} | {jahre} | {art}")
        return "\n".join(zeilen)

    async def bild_ausschnitt(
        self,
        test: str,
        x_von: float = 0.0,
        y_von: float = 0.0,
        x_bis: float = 1.0,
        y_bis: float = 1.0,
        breite: int = 1600,
        graustufen: bool = False,
    ) -> str:
        """
        Lädt ein Testbild (Doppelseite eines Taufbuchs) und gibt einen Ausschnitt als Bild zurück.
        Die Koordinaten sind Anteile der ganzen Doppelseite von 0.0 bis 1.0 (links/oben = 0, rechts/unten = 1).
        Beispiele: ganze Doppelseite als Übersicht x 0-1, y 0-1, breite 1200. Linke Seite x 0-0.52. Rechte Seite x 0.48-1.
        Für das Lesen schmale Streifen wählen (z. B. y 0.0-0.35, 0.33-0.68, 0.66-1.0 je Seite), damit die Schrift groß genug ist.
        :param test: Test-ID aus testbilder_liste, z. B. HOR_KB007_041
        :param x_von: linker Rand des Ausschnitts, Anteil 0.0 bis 1.0
        :param y_von: oberer Rand des Ausschnitts, Anteil 0.0 bis 1.0
        :param x_bis: rechter Rand des Ausschnitts, Anteil 0.0 bis 1.0
        :param y_bis: unterer Rand des Ausschnitts, Anteil 0.0 bis 1.0
        :param breite: Breite des zurückgegebenen Bildes in Pixeln (200 bis 2000)
        :param graustufen: true = Graustufen mit Autokontrast (hilft bei blasser Tinte)
        """
        test = (test or "").strip()
        if test not in TESTBILDER:
            return f"Unbekannte Test-ID '{test}'. Gültig: " + ", ".join(TESTBILDER)
        try:
            x_von, y_von, x_bis, y_bis = (min(1.0, max(0.0, float(v))) for v in (x_von, y_von, x_bis, y_bis))
        except (TypeError, ValueError):
            return "Koordinaten müssen Zahlen zwischen 0.0 und 1.0 sein."
        if x_bis - x_von < 0.02 or y_bis - y_von < 0.02:
            return "Ausschnitt zu klein oder vertauscht: x_bis muss größer als x_von sein, y_bis größer als y_von."
        try:
            daten = await self._laden(test)
        except Exception as e:
            return f"Bild {test} nicht abrufbar ({e}). Nicht raten – bitte melden. Matricula-Link: {TESTBILDER[test][2]}"
        try:
            jpg = await asyncio.to_thread(
                self._ausschnitt, daten, x_von, y_von, x_bis, y_bis, breite, graustufen)
        except Exception as e:
            return f"Ausschnitt fehlgeschlagen: {e}"
        return "data:image/jpeg;base64," + base64.b64encode(jpg).decode("ascii")
