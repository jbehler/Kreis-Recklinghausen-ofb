#!/usr/bin/env python3
"""Lädt die Scans eines Matricula-Buches (Horneburg) einzeln mit Pause.
Nutzung: python matricula_dl.py KB001_1 [ziel=scans]   (andere Pfarrei: PFARREI=datteln-st-amandus python matricula_dl.py KB028 datteln/scans)
Nur die Bildliste (index.csv) ohne Download: NUR_INDEX=1 PFARREI=waltrop-st-peter python matricula_dl.py KB022_1 waltrop/scans
Dateiname: <Signatur>_<pg dreistellig>_<Matricula-Label>.jpg  (pg = ?pg=N im Viewer-Link)
"""
import base64, json, os, re, sys, time, urllib.request

BASE = "https://data.matricula-online.eu/de/deutschland/muenster/" + os.environ.get("PFARREI", "horneburg-st-maria-magdalena") + "/"

def hole(url):
    req = urllib.request.Request(url, headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def main():
    sig = sys.argv[1]
    ziel = os.path.join(sys.argv[2] if len(sys.argv) > 2 else "scans", sig)
    os.makedirs(ziel, exist_ok=True)
    html = hole(BASE + sig + "/").decode("utf-8")
    files = json.loads(re.search(r'"files"\s*:\s*(\[[^\]]*\])', html).group(1))
    labels = json.loads(re.search(r'"labels"\s*:\s*(\[[^\]]*\])', html).group(1))
    index = []
    for n, (f, lab) in enumerate(zip(files, labels), 1):
        b = f[len("/image/"):].rstrip("/"); url = base64.urlsafe_b64decode(b.replace("+", "-").replace("/", "_") + "=" * (-len(b) % 4)).decode().replace("http://", "https://")
        name = f"{sig}_{n:03d}_{lab}.jpg"
        pfad = os.path.join(ziel, name)
        index.append(f"{n};{lab};{name};{BASE}{sig}/?pg={n};{url}")
        if os.path.exists(pfad) and os.path.getsize(pfad) > 1000:
            continue
        if os.environ.get("NUR_INDEX"):   # nur Bildliste schreiben, keine Bilder laden
            continue
        try:
            daten = hole(url)
        except Exception as e:
            print(name, "nicht abrufbar:", e, flush=True)
            index[-1] += ";nicht abrufbar"
            time.sleep(2)
            continue
        with open(pfad, "wb") as fh:
            fh.write(daten)
        print(name, flush=True)
        time.sleep(2)
    with open(os.path.join(ziel, "index.csv"), "w", encoding="utf-8") as fh:
        fh.write("pg;Label;Datei;Matricula_Link;Bild_URL\n" + "\n".join(index) + "\n")
    print(f"{len(files)} Bilder in {ziel}" + (" (nur index.csv)" if os.environ.get("NUR_INDEX") else ""))

if __name__ == "__main__":
    main()
