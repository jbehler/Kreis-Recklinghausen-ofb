#!/usr/bin/env python3
"""agenten/STA_H_*.txt -> standesamt_heiraten.csv"""
import glob,csv,re
F="ID|Bild|Bild_Rueckseite|Nr|Datum_Quelle|Datum_ISO|Br_VN|Br_NN|Br_Stand|Br_Religion|Br_Alter_Geb|Br_Geburtsort|Br_Wohnort|Br_Eltern|Braut_VN|Braut_NN|Braut_Stand|Braut_Religion|Braut_Alter_Geb|Braut_Geburtsort|Braut_Wohnort|Braut_Eltern|Zeugen|Randvermerke|Unsicher|Bemerkung|Ausschnitt".split("|")
def link(band,bild):
    m=re.match(r"\d+",bild or ""); pg=int(m.group()) if m else 1
    return f"https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2FAbt_Ostwestfalen-Lippe%2FP9%2FP9-13%2F~0{band[:2]}%2FP9-13_0{band}%2Fmets.xml&tx_dlf[page]={pg}"
rows=[];bad=[];andere=0
for f in sorted(glob.glob("agenten/STA_H_2*.txt")):
    if f.endswith("_andere.txt"):
        andere+=sum(1 for l in open(f) if re.match(r"\d",l)); continue
    band=re.search(r"(\d{4})",f).group(1)
    for l in open(f,encoding="utf-8"):
        l=l.rstrip("\n")
        if not l.strip() or l.startswith("#") or l.startswith("ID|"): continue
        p=l.split("|")
        if len(p)!=27: bad.append((f,len(p),l[:80])); continue
        d=dict(zip(F,p)); d["Band"]=band; d["Link"]=link(band,d["Bild"]); rows.append(d)
w=csv.DictWriter(open("standesamt_heiraten.csv","w",encoding="utf-8-sig",newline=""),["Band"]+F+["Link"],delimiter=";");w.writeheader();w.writerows(rows)
print(len(rows),"mit Horneburg-Bezug,",andere,"Kurzzeilen andere; fehlerhaft:",bad)
