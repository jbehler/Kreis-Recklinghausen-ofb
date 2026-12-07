#!/usr/bin/env python3
"""Lädt einzelne Bilder eines Waltroper Buches aus waltrop/scans/<SIG>/index.csv (nur ein Paket, nicht das ganze Buch).
python3 waltrop/bilder_laden.py KB022_1 1 5     -> waltrop/scans/KB022_1/KB022_1_001_<Label>.jpg … _005_…
Matricula, CC BY-NC-ND: Bilder nicht einchecken (*.jpg steht in .gitignore)."""
import csv, os, sys, time, urllib.request

D = os.path.dirname(os.path.abspath(__file__))
sig, von, bis = sys.argv[1], int(sys.argv[2]), int(sys.argv[3] if len(sys.argv) > 3 else sys.argv[2])
z = os.path.join(D, "scans", sig)
for t in csv.DictReader(open(os.path.join(z, "index.csv"), encoding="utf-8-sig"), delimiter=";"):
    if not von <= int(t["pg"]) <= bis: continue
    pfad = os.path.join(z, t["Datei"])
    if not (os.path.exists(pfad) and os.path.getsize(pfad) > 1000):
        try:
            req = urllib.request.Request(t["Bild_URL"], headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
            open(pfad, "wb").write(urllib.request.urlopen(req, timeout=60).read()); time.sleep(1)
        except Exception as e:
            print(t["pg"], "nicht abrufbar:", e, "| Link:", t["Matricula_Link"]); continue
    print(t["pg"], pfad, os.path.getsize(pfad), "Bytes")
