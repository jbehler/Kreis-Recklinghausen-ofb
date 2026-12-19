#!/usr/bin/env python3
"""Heutige Adressen in Horneburg mit Koordinaten aus den amtlichen Gebäudereferenzen NRW.

Quelle: GeoBasis NRW, Gebäudereferenzen (ASCII, gesamt NRW, EPSG:25832),
https://www.opengeodata.nrw.de/produkte/geobasis/lk/akt/gebref_txt/
Lizenz: Datenlizenz Deutschland – Zero – Version 2.0 (dl-de/zero-2-0), frei ohne Bedingungen.

Aufruf: python3 gebref_horneburg.py <Pfad zu gebref.txt oder gebref_EPSG25832_ASCII.zip>
Die Datei (rund 90 MB gepackt) wird nicht eingecheckt. Ergebnis: adressen_heute.csv
mit allen Adressen der Stadt Datteln im Umkreis von 1,2 km um die Straße Im Ort
(Ortskern Horneburg), umgerechnet in geografische Koordinaten (WGS84) für die Karte.
"""
import csv
import io
import math
import sys
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
RADIUS = 1200  # Meter um den Mittelpunkt der Adressen „Im Ort“


def utm32_nach_wgs84(e, n):
    """ETRS89/UTM Zone 32N → geografische Breite/Länge (GRS80, Krüger-Reihe, Genauigkeit < 1 mm)."""
    a, f = 6378137.0, 1 / 298.257222101
    k0, e0, lon0 = 0.9996, 500000.0, math.radians(9)
    nn = f / (2 - f)
    A = a / (1 + nn) * (1 + nn**2 / 4 + nn**4 / 64)
    beta = [nn / 2 - 2 * nn**2 / 3 + 37 * nn**3 / 96, nn**2 / 48 + nn**3 / 15, 17 * nn**3 / 480]
    delta = [2 * nn - 2 * nn**2 / 3 - 2 * nn**3, 7 * nn**2 / 3 - 8 * nn**3 / 5, 56 * nn**3 / 15]
    xi = n / (k0 * A)
    eta = (e - e0) / (k0 * A)
    xi2 = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, b in enumerate(beta, 1))
    eta2 = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, b in enumerate(beta, 1))
    chi = math.asin(math.sin(xi2) / math.cosh(eta2))
    lat = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(delta, 1))
    lon = lon0 + math.atan2(math.sinh(eta2), math.cos(xi2))
    return math.degrees(lat), math.degrees(lon)


def zeilen(pfad):
    p = Path(pfad)
    if p.suffix == ".zip":
        with zipfile.ZipFile(p) as z:
            name = next(n for n in z.namelist() if n.endswith("gebref.txt"))
            with z.open(name) as f:
                yield from io.TextIOWrapper(f, encoding="utf-8")
    else:
        with open(p, encoding="utf-8") as f:
            yield from f


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    datteln = []
    for z in zeilen(sys.argv[1]):
        t = z.rstrip("\n").split(";")
        if len(t) > 19 and t[10] == "Datteln":
            datteln.append(t)
    ort = [(float(t[18]), float(t[19])) for t in datteln if t[14] == "Im Ort"]
    cx, cy = sum(e for e, _ in ort) / len(ort), sum(n for _, n in ort) / len(ort)
    aus = []
    for t in datteln:
        e, n = float(t[18]), float(t[19])
        if math.hypot(e - cx, n - cy) > RADIUS:
            continue
        lat, lon = utm32_nach_wgs84(e, n)
        aus.append({"Strasse": t[14], "Hausnr": t[15] + t[16], "Hausnr_Zahl": t[15], "Zusatz": t[16],
                    "Ost_UTM32": t[18], "Nord_UTM32": t[19], "Breite": f"{lat:.6f}", "Laenge": f"{lon:.6f}",
                    "Strassenschluessel": t[13], "Stand": t[20]})
    aus.sort(key=lambda r: (r["Strasse"], int(r["Hausnr_Zahl"] or 0), r["Zusatz"]))
    with open(HIER / "adressen_heute.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(aus[0]), delimiter=";")
        w.writeheader()
        w.writerows(aus)
    print(f"{len(aus)} heutige Adressen in {len({r['Strasse'] for r in aus})} Straßen → adressen_heute.csv")


if __name__ == "__main__":
    main()
