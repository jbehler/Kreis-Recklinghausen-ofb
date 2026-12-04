#!/usr/bin/env python3
"""Zeigt Verknüpfungs-Vorschläge der Reihe nach (meiste Belege zuerst).
python vorschlag.py next           -> nächster offener Vorschlag (Quelle mit allen Kandidaten)
python vorschlag.py set <Quelle> <Ziel|N>   -> Ziel = J (andere Kandidaten der Quelle = N); N = alle N"""
import csv, os, subprocess, sys
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); VF = os.path.join(D, "verknuepfung_vorschlaege.csv")
L = lambda f: list(csv.DictReader(open(os.path.join(D, f), encoding="utf-8-sig"), delimiter=";"))
v = L("verknuepfung_vorschlaege.csv")
def speichern():
    with open(VF, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(v[0].keys()), delimiter=";"); w.writeheader(); w.writerows(v)
if sys.argv[1] == "set":
    q, z = sys.argv[2], sys.argv[3]
    for r in v:
        if r["Quelle"] == q:
            r["Entscheidung"] = "J" if r["Ziel"] == z else "N"
    speichern()
    if z == "N":   # keiner der Kandidaten: dauerhaft merken (auch für später neu auftauchende Kandidaten)
        typ = next(r["Typ"] for r in v if r["Quelle"] == q)
        mf = os.path.join(D, "verknuepfungen_manuell.csv")
        neu = not os.path.exists(mf)
        with open(mf, "a", encoding="utf-8-sig" if neu else "utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";")
            if neu: w.writerow(["Entscheidung", "Typ", "Quelle", "Ziel", "Grund"])
            w.writerow(["N", typ, q, "*", " ".join(sys.argv[4:]) or "keiner der Kandidaten"])
    print("gespeichert", q, z); sys.exit()
sys.path.insert(0, D); import sta
T = {t["ID"]: t for t in L("taufen.csv")}; H = {h["ID"]: h for h in L("heiraten.csv") + sta.heiraten()}; S = {s["ID"]: s for s in L("sterbefaelle.csv") + sta.tode()}
def beschr(eid):
    if eid in T:
        x = T[eid]; return (f"TAUFE {eid} {x['Datum_ISO']}: {x['Kind_Vorname']} ({x['Geschlecht']}) | Vater {x['Vater_Vorname']} {x['Vater_Nachname']} {x['Vater_Ort_Hof']}"
                           f" | Mutter {x['Mutter_Vorname']} {x['Mutter_Nachname']} | Paten {x['Pate1']}; {x['Pate2']} | unsicher: {x['Unsicher'] or '-'} | {x['Bemerkung'][:120]} | {x['Link']}")
    if eid in H:
        x = H[eid]; return (f"HEIRAT {eid} {x['Datum_ISO']}: {x['Br_VN']} {x['Br_NN']} ({x['Br_Herkunft_Stand']}; Eltern: {x['Br_Eltern'] or '-'}) ⚭ {x['Braut_VN']} {x['Braut_NN']}"
                           f" ({x['Braut_Herkunft_Stand']}; Eltern: {x['Braut_Eltern'] or '-'}) | Zeugen {x['Zeuge1']}; {x['Zeuge2']} | Witwenstand: {x['Witwenstand'] or '-'} | {x['Bemerkung'][:120]} | {x['Link']}")
    if eid in S:
        x = S[eid]; return (f"TOD {eid} †{x['Datum_Tod']} begr.{x['Datum_Begraebnis']}: {x['VN']} {x['NN']}, Alter {x['Alter'] or '-'} {x.get('Geburtsdatum_Geburtsort','')} | {x['Stand_Beruf_Ort']} | Eltern: {x['Eltern'] or '-'}"
                           f" | Ehepartner: {x['Ehepartner'] or '-'} | {x['Bemerkung'][:100]} | {x['Link']}")
    return eid
def eid_of(x):  # "T:KB..-..-..:K" / "KB...:B" / "KB..."
    x = x.split(":")
    return x[1] if x[0] in ("T", "H", "S") else x[0]
quellen = {}
for r in v:
    quellen.setdefault(r["Quelle"], []).append(r)
offen = [(q, rs) for q, rs in quellen.items() if not any(r["Entscheidung"] for r in rs)]
def score(rs):
    b = max(rs, key=lambda r: int(r["Punkte"] or 0))
    return (int(b["Punkte"] or 0), len(b["Grund"].split(";")), -len(rs))
offen.sort(key=lambda qr: score(qr[1]), reverse=True)
print(f"offen: {len(offen)} Quellen")
q, rs = offen[0]
rs = sorted(rs, key=lambda r: -int(r["Punkte"] or 0))
print("TYP:", rs[0]["Typ"], "| QUELLE:", q + (" (Bräutigam)" if q.endswith(":B") else " (Braut)" if q.endswith(":F") else ""))
print(beschr(eid_of(q)))
for i, r in enumerate(rs, 1):
    print(f"--- Kandidat {i}: Punkte {r['Punkte']} | {r['Grund']}")
    print(beschr(eid_of(r["Ziel"])) + (f"  [Rolle {r['Ziel'].split(':')[-1]}]" if r["Ziel"].count(":") == 2 else ""))
ids = [eid_of(q)] + [eid_of(r["Ziel"]) for r in rs]
subprocess.run([sys.executable, os.path.join(D, "zeige.py")] + ids, check=True, stdout=subprocess.DEVNULL)
bilder = [Image.open(os.path.join(D, "belege", f"{i}.jpg")) for i in ids]
w = max(b.width for b in bilder); h = sum(b.height + 40 for b in bilder)
c = Image.new("RGB", (w, h), "white"); d = ImageDraw.Draw(c); y = 0
for n, (i, b) in enumerate(zip(ids, bilder)):
    d.text((10, y + 10), ("QUELLE " if n == 0 else f"KANDIDAT {n} ") + i, fill="black"); c.paste(b, (0, y + 35)); y += b.height + 40
c.save(os.path.join(D, "belege", "vorschlag.jpg"), quality=85); print("BILD belege/vorschlag.jpg")
