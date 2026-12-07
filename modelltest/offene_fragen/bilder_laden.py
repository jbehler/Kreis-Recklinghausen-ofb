#!/usr/bin/env python3
"""Lädt die Bilder zu den offenen Fragen nach modelltest/offene_fragen/bilder/<Signatur>_<Bild>.jpg
(Matricula, CC BY-NC-ND: nicht einchecken, *.jpg steht in .gitignore).
python3 modelltest/offene_fragen/bilder_laden.py        alle
python3 modelltest/offene_fragen/bilder_laden.py F3     nur die Bilder zu Frage F3"""
import csv, os, sys, time, urllib.request

D = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(D, "bilder")
os.makedirs(Z, exist_ok=True)
for t in csv.DictReader(open(os.path.join(D, "bilder.csv"), encoding="utf-8-sig"), delimiter=";"):
    if sys.argv[1:] and t["Frage"] not in sys.argv[1:]: continue
    pfad = os.path.join(Z, f"{t['Signatur']}_{int(t['Bild']):03d}.jpg")
    if not (os.path.exists(pfad) and os.path.getsize(pfad) > 1000):
        try:
            req = urllib.request.Request(t["Bild_URL"], headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
            open(pfad, "wb").write(urllib.request.urlopen(req, timeout=60).read()); time.sleep(1)
        except Exception as e:
            print(t["Frage"], pfad, "nicht abrufbar:", e, "| Link:", t["Matricula_Link"]); continue
    print(t["Frage"], pfad, os.path.getsize(pfad), "Bytes")
