#!/usr/bin/env python3
"""Lädt ein Digitalisat des Landesarchivs NRW (METS, z. B. aus DFG-Viewer-Link).
Nutzung: python3 lav_dl.py <DFG-Viewer-URL | METS-URL> [ziel=scans]
         NUR_INDEX=1 python3 lav_dl.py … lädt nur titel.txt und index.csv, keine Bilder
Ablage:  scans/LAV_<Bestand>_<Nr>/LAV_<Bestand>_<Nr>_<NNN>.jpg + index.csv + titel.txt
         (P 9/13: LAV_P9-13_02089, P 7 Kirchenbuchduplikate: LAV_P7_00872)
Dateigruppen-Vorrang wie im wikitree_Citationdownloader: MAX, FULL, DOWNLOAD, DEFAULT …
"""
import csv, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

NS = {"mets": "http://www.loc.gov/METS/", "xlink": "http://www.w3.org/1999/xlink",
      "mods": "http://www.loc.gov/mods/v3"}
VORRANG = ["MAX", "FULL", "DOWNLOAD", "DEFAULT", "MASTER", "ORIGINAL", "LARGE"]

def hole(url):
    req = urllib.request.Request(url, headers={"User-Agent": "OFB-Horneburg (private Familienforschung)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()

def mets_url(arg):
    if "dfg-viewer" in arg:
        q = urllib.parse.parse_qs(urllib.parse.urlparse(arg).query)
        return q["tx_dlf[id]"][0]
    return arg

def main():
    url = mets_url(sys.argv[1])
    root = ET.fromstring(hole(url))
    m = re.search(r"/(P\d+)[^/]*/(?:[^/]+/)*?(P[\d-]+_\d+)/mets\.xml", url)
    m7 = re.search(r"/(P\d+)/~\d+/(\d+)/mets\.xml", url)
    if m:
        sig = "LAV_" + m.group(2)
    elif m7:
        sig = f"LAV_{m7.group(1)}_{m7.group(2)}"
    else:
        sig = "LAV_" + re.sub(r"\W+", "_", url)[-40:]
    nur_index = os.environ.get("NUR_INDEX") == "1"
    ziel = os.path.join(sys.argv[2] if len(sys.argv) > 2 else "scans", sig)
    os.makedirs(ziel, exist_ok=True)
    # Titel / Signatur
    titel = [t.text.strip() for t in root.iter("{%s}title" % NS["mods"]) if t.text]
    ids = [t.text.strip() for t in root.iter("{%s}identifier" % NS["mods"]) if t.text]
    with open(os.path.join(ziel, "titel.txt"), "w", encoding="utf-8") as f:
        f.write("METS: " + url + "\nTitel: " + " | ".join(titel) + "\nIdentifier: " + " | ".join(ids) + "\n")
    # Dateigruppen
    gruppen = {}
    for g in root.iter("{%s}fileGrp" % NS["mets"]):
        files = {}
        for fe in g.findall("mets:file", NS):
            loc = fe.find("mets:FLocat", NS)
            if loc is not None:
                files[fe.get("ID")] = loc.get("{%s}href" % NS["xlink"])
        gruppen[(g.get("USE") or "").upper()] = files
    use = next((u for u in VORRANG if u in gruppen and gruppen[u]), None) or next(iter(gruppen))
    files = gruppen[use]
    # Reihenfolge über physische structMap
    seiten = []
    for sm in root.findall("mets:structMap", NS):
        if (sm.get("TYPE") or "").upper() != "PHYSICAL":
            continue
        for div in sm.iter("{%s}div" % NS["mets"]):
            if (div.get("TYPE") or "").lower() != "page":
                continue
            fid = next((p.get("FILEID") for p in div.findall("mets:fptr", NS) if p.get("FILEID") in files), None)
            if fid:
                seiten.append((int(div.get("ORDER") or len(seiten) + 1), div.get("ORDERLABEL") or "", files[fid]))
    if not seiten:
        seiten = [(n, "", u) for n, u in enumerate(files.values(), 1)]
    seiten.sort()
    rows = []
    for n, lab, bild in seiten:
        name = f"{sig}_{n:03d}.jpg"
        pfad = os.path.join(ziel, name)
        rows.append([n, lab, name, f"https://dfg-viewer.de/show/?tx_dlf[id]={urllib.parse.quote(url, safe='')}&tx_dlf[page]={n}", bild])
        if nur_index or (os.path.exists(pfad) and os.path.getsize(pfad) > 1000):
            continue
        try:
            daten = hole(bild)
        except Exception as e:
            print(name, "nicht abrufbar:", e, flush=True); rows[-1].append("nicht abrufbar"); time.sleep(2); continue
        open(pfad, "wb").write(daten)
        print(name, flush=True)
        time.sleep(0.5)
    with open(os.path.join(ziel, "index.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["Bild", "Label", "Datei", "DFG_Link", "Bild_URL"]); w.writerows(rows)
    print(f"{len(rows)} Bilder ({use}) in {ziel}; Titel: {' | '.join(titel)[:120]}")

if __name__ == "__main__":
    main()
