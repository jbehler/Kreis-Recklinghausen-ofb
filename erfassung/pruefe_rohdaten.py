"""Nur lesen. Spalten- und ID-Fehler der bisherigen Paketdateien auflisten."""
from pathlib import Path
import re
import sys

from kurz import schema

ROOT = Path(__file__).resolve().parents[1]


def pruefen(basis):
    ids = set()
    for ort, kuerzel in [("datteln", "DAT"), ("waltrop", "WAL"), ("ahsen", "AHS"), ("oer", "OER")]:
        for art in ("taufen", "heiraten", "sterbefaelle"):
            ordner = basis / ort / "agenten"
            if art != "taufen":
                ordner /= art
            for p in sorted([*ordner.glob("KB*_*.txt"), *ordner.glob("ZR*_*.txt"), *ordner.glob("LA*_*.txt")]):
                m = re.fullmatch(r"((?:KB|ZR|LA)[\d_]+)_(\d+)-(\d+)\.txt", p.name)
                if not m:
                    continue
                for n, z in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
                    if z.startswith("#") or not z.strip():
                        continue
                    t = z.split("|")
                    stelle = f"{p.relative_to(basis)}:{n} {t[0]}"
                    if len(t) != len(schema(art)) + 2:
                        yield f"{stelle} – {len(t)} statt {len(schema(art))+2} Felder"
                    if t[0] in ids:
                        yield f"{stelle} – doppelte ID"
                    ids.add(t[0])
                    if (len(t) < 2 or not t[1].isdigit()
                            or not int(m[2]) <= int(t[1]) <= int(m[3])
                            or not re.fullmatch(fr"{kuerzel}_{m[1]}-{int(t[1]):03d}-\d\d", t[0])):
                        yield f"{stelle} – ID, Datei oder Bildnummer prüfen"


if __name__ == "__main__":
    fehler = list(pruefen(ROOT))
    for f in fehler:
        print(f)
    print(f"{len(fehler)} Auffälligkeiten in den Rohdateien")
    sys.exit(bool(fehler))
