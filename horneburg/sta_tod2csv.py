#!/usr/bin/env python3
"""agenten/STA_S_*.txt -> standesamt_sterbefaelle.csv"""
import glob,csv,re
F="ID|Bild|Nr|Datum_Anzeige|Datum_Tod_Quelle|Datum_Tod_ISO|Uhrzeit|Sterbeort|VN|NN|Geschl|Stand_Beruf|Religion|Alter|Geburtsdatum_Geburtsort|Wohnort|Ehepartner|Eltern|Anzeigender|Randvermerke|Unsicher|Bemerkung_Ausschnitt".split("|")
def link(band,bild):
    m=re.match(r"\d+",bild or ""); pg=int(m.group()) if m else 1
    return f"https://dfg-viewer.de/show/?tx_dlf[id]=https%3A%2F%2Fwww.landesarchiv-nrw.de%2Fdigitalisate%2FAbt_Ostwestfalen-Lippe%2FP9%2FP9-13%2F~0{band[:2]}%2FP9-13_0{band}%2Fmets.xml&tx_dlf[page]={pg}"
rows=[];bad=[];andere=0;ids={}
for f in sorted(glob.glob("agenten/STA_S_2*.txt")):
    if f.endswith("_andere.txt"):
        andere+=sum(1 for l in open(f) if re.match(r"\d",l)); continue
    band=re.search(r"(\d{4})",f).group(1)
    for l in open(f,encoding="utf-8"):
        l=l.rstrip("\n")
        if not l.strip() or l.startswith("#") or l.startswith("ID|"): continue
        p=l.split("|")
        if len(p)!=22: bad.append((f,len(p),l[:70])); continue
        d=dict(zip(F,p)); be,_,au=d.pop("Bemerkung_Ausschnitt").partition("@@")
        d["Bemerkung"]=be.strip(); d["Ausschnitt"]=au.strip(); d["Band"]=band; d["Link"]=link(band,d["Bild"])
        if d["ID"] in ids: bad.append((f,"dup",d["ID"]))
        ids[d["ID"]]=1; rows.append(d)
out=["Band"]+F[:-1]+["Bemerkung","Ausschnitt","Link"]
w=csv.DictWriter(open("standesamt_sterbefaelle.csv","w",encoding="utf-8-sig",newline=""),out,delimiter=";");w.writeheader();w.writerows(rows)
print(len(rows),"mit Horneburg-Bezug,",andere,"Kurzzeilen; Probleme:",len(bad))
for b in bad: print(b)
