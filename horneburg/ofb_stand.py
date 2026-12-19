#!/usr/bin/env python3
"""Aktueller OFB-Stand für Auswertungen, ohne das Repository zu verändern.

Die PIDs (I0xxxx) werden bei jedem Lauf von ofb_link.py neu vergeben und sind deshalb
kein dauerhafter Schlüssel. Dauerhaft sind die Erwähnungsschlüssel aus ofb_link.py,
z. B. T:HOR_KB007-020-02:K (Täufling), T:…:V / T:…:M (Vater/Mutter einer Taufe),
H:…:B / H:…:F (Bräutigam/Braut), wie sie auch verknuepfungen_manuell.csv benutzt.

stand() kopiert das Repository (ohne .git, Scans und Bilder) in einen temporären Ordner, führt dort zeitungsliste.py (und damit ofb_link.py) mit
PYTHONHASHSEED=0 aus und gibt zurück:
  personen   – Zeilen der frischen personen_zeitungssuche.csv (PID passend zu ofb_personen.csv)
  schluessel – {Erwähnungsschlüssel: PID}
  anker      – {PID: bevorzugter Erwähnungsschlüssel} (Taufe als Täufling, sonst Heirat, sonst erste Erwähnung)
Dauer etwa 20 Sekunden.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parent
TREIBER = r'''
import contextlib, io, json, os, sys
D = os.getcwd(); sys.path.insert(0, D)
g = {"__name__": "zeitungsliste_import", "__file__": os.path.join(D, "zeitungsliste.py")}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(D, "zeitungsliste.py"), encoding="utf-8").read(), g)
json.dump(g["pid"], open(os.path.join(D, "_schluessel.json"), "w", encoding="utf-8"))
'''


def rang(k):
    typ, _, rolle = k.partition(":")[0], None, k.rsplit(":", 1)[-1]
    if typ == "T" and rolle == "K":
        return 0
    if typ == "H":
        return 1
    if typ == "T":
        return 2
    return 3


def stand():
    with tempfile.TemporaryDirectory() as tmp:
        ziel = Path(tmp) / "repo"
        shutil.copytree(REPO, ziel, ignore=shutil.ignore_patterns(
            ".git", "scans", "__pycache__", "*.ged", "*.jpg", "*.png", "*.tif", "*.pdf", "node_modules"))
        env = dict(os.environ, PYTHONHASHSEED="0")
        subprocess.run([sys.executable, "-c", TREIBER], cwd=ziel / "horneburg", env=env, check=True,
                       stdout=subprocess.DEVNULL)
        h = ziel / "horneburg"
        with open(h / "personen_zeitungssuche.csv", encoding="utf-8-sig", newline="") as f:
            personen = list(csv.DictReader(f, delimiter=";"))
        schluessel = json.load(open(h / "_schluessel.json", encoding="utf-8"))
        # Prüfung: der frische Lauf muss dieselben PIDs liefern wie die eingecheckte ofb_personen.csv
        with open(h / "ofb_personen.csv", encoding="utf-8-sig", newline="") as f:
            frisch = {r["PID"]: r["Taufe_ID"] for r in csv.DictReader(f, delimiter=";")}
        with open(HIER / "ofb_personen.csv", encoding="utf-8-sig", newline="") as f:
            alt = {r["PID"]: r["Taufe_ID"] for r in csv.DictReader(f, delimiter=";")}
        abw = sum(1 for p in frisch if alt.get(p) != frisch[p])
        if abw:
            print(f"Hinweis: {abw} PIDs weichen von der eingecheckten ofb_personen.csv ab "
                  f"(ofb_link.py wurde seit der letzten Änderung nicht ausgeführt). Maßgeblich ist der frische Lauf.",
                  file=sys.stderr)
    anker = {}
    for k, p in schluessel.items():
        if p not in anker or (rang(k), k) < (rang(anker[p]), anker[p]):
            anker[p] = k
    return personen, schluessel, anker


if __name__ == "__main__":
    p, s, a = stand()
    print(f"{len(p)} Personen, {len(s)} Erwähnungen, {len(a)} Personen mit Anker")
