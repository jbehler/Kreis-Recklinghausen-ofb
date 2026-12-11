"""Standesamt Waltrop (LAV NRW OWL, P 9/13): Datensätze in das Format der Kirchenbuch-Tabellen bringen.
Wird von ofb_link.py, zeige.py und vorschlag.py benutzt."""
import csv, os, re
D = os.path.dirname(os.path.abspath(__file__))

def _L(f):
    p = os.path.join(D, f)
    return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";")) if os.path.exists(p) else []

def bildnr(b):
    m = re.match(r"\d+", b or "")
    return int(m.group()) if m else 0

def tode():
    out = []
    for s in _L("standesamt_sterbefaelle.csv"):
        d = dict(s)
        if re.match(r"\s*(Mutter|Vater) de[sr]\b", s["Eltern"] or ""):   # "Mutter des Kaufmanns Josef Meer" nennt ein Kind, nicht die Eltern
            d["Eltern"] = ""; d["Bemerkung"] = "; ".join(x for x in (s["Bemerkung"], s["Eltern"]) if x)
        d.update(Signatur=f"STA_S_{s['Band']}", Datum_Tod=s["Datum_Tod_ISO"], Datum_Begraebnis="",
                 Datum_Quelle=s["Datum_Tod_Quelle"], KB_Seite=f"Nr. {s['Nr']}", Todesursache="", Sakramente="",
                 Herkunft_Buch="", STA="1", Matricula_Bild=str(bildnr(s["Bild"])),
                 Stand_Beruf_Ort="; ".join(x for x in (s["Stand_Beruf"], s["Wohnort"], ("† " + s["Sterbeort"]) if s["Sterbeort"] else "") if x))
        out.append(d)
    return out

def heiraten():
    out = []
    for h in _L("standesamt_heiraten.csv"):
        d = dict(h)
        def hk(p):
            return "; ".join(x for x in (h[p + "_Stand"], h[p + "_Religion"], h[p + "_Alter_Geb"],
                                         ("geb. zu " + h[p + "_Geburtsort"]) if h[p + "_Geburtsort"] else "",
                                         ("wohnh. " + h[p + "_Wohnort"]) if h[p + "_Wohnort"] else "") if x)
        ws = "Braut Witwe" if re.search(r"verw|witwe", (h["Bemerkung"] + h["Braut_Stand"]).lower()) else ""
        if re.search(r"witwer", (h["Bemerkung"] + h["Br_Stand"]).lower()):
            ws = (ws + "; " if ws else "") + "Br Witwer"
        d.update(Signatur=f"STA_H_{h['Band']}", KB_Seite=f"Nr. {h['Nr']}", Br_Herkunft_Stand=hk("Br"),
                 Braut_Herkunft_Stand=hk("Braut"), Zeuge1=h["Zeugen"], Zeuge2="", Zeuge3="", Witwenstand=ws,
                 STA="1", Matricula_Bild=str(bildnr(h["Bild"])))
        out.append(d)
    return out

def scan(sig, bild):
    """Pfad zum Scan eines STA-Eintrags"""
    band = sig.split("_")[-1]
    return os.path.join(D, "scans", f"LAV_P9-13_0{band}", f"LAV_P9-13_0{band}_{int(bild):03d}.jpg")

def quellen_titel(sig):
    band = sig.split("_")[-1]
    art = "Sterberegister" if sig.startswith("STA_S") else "Heiratsregister"
    return (f"Standesamt Waltrop, {art} (Nebenregister), Landesarchiv NRW Abt. OWL, P 9/13 Nr. {band}",
            f"https://www.landesarchiv-nrw.de/digitalisate/Abt_Ostwestfalen-Lippe/P9/P9-13/~0{band[:2]}/P9-13_0{band}/mets.xml")
