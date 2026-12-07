#!/usr/bin/env python3
"""Lädt die Testbilder aus modelltest/testbilder.csv nach modelltest/bilder/<Test>.jpg
(Matricula, CC BY-NC-ND: Bilder werden nicht eingecheckt, *.jpg steht in .gitignore).
python3 modelltest/bilder_laden.py            alle Testbilder
python3 modelltest/bilder_laden.py HOR_KB003_007   nur dieses
python3 modelltest/bilder_laden.py --halb     zusätzlich linke und rechte Seite als <Test>_links.jpg / <Test>_rechts.jpg (braucht Pillow)"""
import csv, os, sys, time, urllib.request

D = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(D, "bilder")

def hole(url):
    req = urllib.request.Request(url, headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    halb = "--halb" in sys.argv
    os.makedirs(Z, exist_ok=True)
    for t in csv.DictReader(open(os.path.join(D, "testbilder.csv"), encoding="utf-8-sig"), delimiter=";"):
        if args and t["Test"] not in args: continue
        pfad = os.path.join(Z, t["Test"] + ".jpg")
        if not (os.path.exists(pfad) and os.path.getsize(pfad) > 1000):
            try:
                daten = hole(t["Bild_URL"])
            except Exception as e:
                print(t["Test"], "nicht abrufbar:", e, "| Link:", t["Matricula_Link"]); continue
            open(pfad, "wb").write(daten); time.sleep(1)
        print(t["Test"], pfad, os.path.getsize(pfad), "Bytes")
        if halb:
            from PIL import Image
            im = Image.open(pfad); W, H = im.size
            im.crop((0, 0, int(W * 0.52), H)).save(os.path.join(Z, t["Test"] + "_links.jpg"), quality=92)
            im.crop((int(W * 0.48), 0, W, H)).save(os.path.join(Z, t["Test"] + "_rechts.jpg"), quality=92)

if __name__ == "__main__":
    main()
