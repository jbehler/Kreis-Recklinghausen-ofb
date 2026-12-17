#!/usr/bin/env python3
"""Vergleicht Modell-Lesungen von Taufeinträgen mit unseren Lesungen (Referenz).
python3 modelltest/vergleich.py <modell>
Liest modelltest/antworten/<modell>/<Test>.txt (komplette Modellantwort; ausgewertet wird der
CSV-Block mit Kopfzeile ab "Nr;") oder die kompakte Lesung <Test>.kurz.
Testliste aus testbilder.csv, Aufwand aus protokoll.csv bzw. aufwand.csv.
Schreibt modelltest/ergebnis_<modell>.csv (jedes Feld einzeln) und gibt Übersichten aus.

Bewertung je Feld (nach Normalisierung: klein, ohne ?, Satzzeichen, mehrfache Leerzeichen):
  gleich    identisch
  ähnlich   Zeichenähnlichkeit >= 0.8 (z. B. Spörckel/Spörckels, Joannes/Johannes); gebeugte Formen
            (Vincenten/Vincent, Nicolaßen/Nicolas) und Abkürzungen (Joh./Johan) zählen höchstens als ähnlich
  falsch    sonst
  fehlt     Referenz hat Wert, Modell leer
  zusatz    Modell hat Wert, Referenz leer (oft nur andere Feldzuordnung)
  ref_uns   Feld ist in der Referenz unsicher (? oder Spalte Unsicher) -> nicht gewertet, nur gezählt
'sicher falsch' = falsch, obwohl das Modell kein ? gesetzt und das Feld nicht unsicher gemeldet hat.
Das ist die gefährliche Fehlerart."""
import csv, difflib, io, os, re, sys
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
FELDER = ["Datum_ISO", "Kind_Vorname", "Geschlecht", "Vater_Vorname", "Vater_Nachname", "Vater_Ort_Hof",
          "Mutter_Vorname", "Mutter_Nachname", "Paten"]
L = lambda f: list(csv.DictReader(open(f, encoding="utf-8-sig"), delimiter=";"))

def norm(s):
    s = (s or "").lower().replace("?", "").replace("ſ", "s")
    s = re.sub(r"[^\wäöüß\- ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def grundform(s):
    """nur für den Vergleich: gebeugte Formen der Quelle (Vincenten, Nicolaßen, Henrichen, Hermers) auf den Stamm"""
    out = []
    for w in norm(s).replace("ß", "ss").split():
        for end in ("en", "n", "s"):
            if len(w) > 4 and w.endswith(end): w = w[: -len(end)]; break
        out.append(w)
    return " ".join(out)

def aehnl(a, b):
    """Zeichenähnlichkeit; gebeugte Formen und Abkürzungen ("Joh." = Johan) zählen wie die Grundform"""
    na, nb = norm(a), norm(b)
    if not na and not nb: return 1.0
    q = difflib.SequenceMatcher(None, na, nb).ratio()
    if na and nb and q < 1:
        q = max(q, min(0.95, difflib.SequenceMatcher(None, grundform(a), grundform(b)).ratio()))
        for x, y in ((a, b), (b, a)):   # Abkürzung mit Punkt
            x = (x or "").strip()
            if x.endswith(".") and len(x) > 2 and norm(y).startswith(norm(x)): q = max(q, 0.9)
    return q

def paten(r):
    return [p for p in (r.get("Pate1"), r.get("Pate2"), r.get("Pate3")) if (p or "").strip()]

def antwort_lesen(pfad):
    txt = open(pfad, encoding="utf-8-sig").read()
    if pfad.endswith(".kurz"):
        if R not in sys.path:
            sys.path.insert(0, R)
        from erfassung.kurz import lesen
        buch, bild = os.path.basename(pfad).removesuffix(".kurz").rsplit("_", 1)
        lesung = lesen(txt, buch, int(bild), "taufen")
        return [dict(r, Nr=str(int(r["ID"].split("-")[-1]))) for r in lesung.eintraege]
    zeilen = txt.splitlines()
    for i, z in enumerate(zeilen):
        if z.strip().lstrip("`").startswith("Nr;"):
            block = []
            for y in zeilen[i:]:
                if y.strip().startswith("```"): break
                if y.strip(): block.append(y.strip())
            return list(csv.DictReader(io.StringIO("\n".join(block)), delimiter=";"))
    raise SystemExit(f"{pfad}: kein CSV-Block mit Kopf 'Nr;…' gefunden")

def eintrag_score(r, a):
    return (2 * aehnl(r["Kind_Vorname"], a.get("Kind_Vorname")) + 2 * aehnl(r["Vater_Nachname"], a.get("Vater_Nachname"))
            + aehnl(r["Mutter_Nachname"], a.get("Mutter_Nachname")) + (1 if r["Datum_ISO"][:7] == (a.get("Datum_ISO") or "")[:7] else 0)) / 6

def zuordnen(ref, ant):
    """greedy: beste Paare zuerst; Paare unter 0.45 gelten als nicht gefunden"""
    paare = sorted(((eintrag_score(r, a), i, j) for i, r in enumerate(ref) for j, a in enumerate(ant)), reverse=True)
    ri, aj, out = set(), set(), {}
    for s, i, j in paare:
        if s < 0.45 or i in ri or j in aj: continue
        ri.add(i); aj.add(j); out[i] = j
    return out, [j for j in range(len(ant)) if j not in aj]

def feld_bewerten(feld, r, a):
    if feld == "Paten":
        rv, av = "; ".join(paten(r)), "; ".join(paten(a))
        ref_uns = "?" in rv or re.search(r"Pate", r.get("Unsicher", ""))
        mod_uns = "?" in av or re.search(r"Pate", a.get("Unsicher", "") or "")
        # Paten einzeln zuordnen (Reihenfolge egal)
        rp, ap = paten(r), paten(a)
        if rp and ap:
            q = sum(max(aehnl(x, y) for y in ap) for x in rp) / max(len(rp), len(ap))
        else:
            q = 1.0 if not rp and not ap else 0.0
    else:
        rv, av = r.get(feld, ""), a.get(feld, "") or ""
        kurz = feld.replace("_Vorname", "_VN").replace("_Nachname", "_NN")
        ref_uns = "?" in rv or feld in r.get("Unsicher", "") or kurz in r.get("Unsicher", "")
        unsicher = a.get("Unsicher", "") or ""
        mod_uns = "?" in av or feld in unsicher or kurz in unsicher
        if feld == "Datum_ISO" and (re.search(r"\b(Tag|Monat|Jahr|Datum|Datum_Quelle)\b", unsicher)
                                    or "?" in (a.get("Datum_Quelle") or "")):
            mod_uns = True
        if feld == "Datum_ISO":
            # gleicher Monat zählt nur dann als ähnlich, wenn eine Seite keinen Tag hat; anderer Tag = falsch
            q = 1.0 if rv.strip() == av.strip() else (0.85 if rv[:7] == av[:7] and rv[:7] and min(len(rv.strip()), len(av.strip())) < 10 else 0.0)
        else:
            q = aehnl(rv, av)
    if not norm(rv) and not norm(av): return None
    if ref_uns: urteil = "ref_uns"
    elif norm(rv) and not norm(av): urteil = "fehlt"
    elif not norm(rv) and norm(av): urteil = "zusatz"
    elif q >= 0.999: urteil = "gleich"
    elif q >= 0.8: urteil = "ähnlich"
    else: urteil = "falsch"
    return {"Referenz": rv, "Modell": av, "Aehnlichkeit": f"{q:.2f}", "Urteil": urteil,
            "Modell_unsicher": "ja" if mod_uns else "", "sicher_falsch": "ja" if urteil == "falsch" and not mod_uns else ""}

def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    modell = sys.argv[1]
    ref_all = defaultdict(list)
    for f in ("horneburg/taufen.csv", "datteln/taufen_datteln.csv"):
        for r in L(os.path.join(R, f)):
            ref_all[(f.split("/")[0], r["Signatur"], int(r["Matricula_Bild"]))].append(r)
    prot = {}
    if os.path.exists(os.path.join(D, "protokoll.csv")):
        for p in L(os.path.join(D, "protokoll.csv")):
            if p.get("Modell", "").strip() and p.get("Test"):
                prot[(p["Modell"].strip(), p["Test"].strip())] = p
    aufwand = os.path.join(D, "antworten", modell, "aufwand.csv")
    if os.path.exists(aufwand):
        for p in L(aufwand):
            prot[(modell, p["Test"])] = {"Minuten": f"{int(p['Sekunden'])/60:.1f}", "Nachfragen": "0"}
    zeilen, je_test, je_feld = [], [], defaultdict(Counter)
    for t in L(os.path.join(D, "testbilder.csv")):
        pfad = os.path.join(D, "antworten", modell, t["Test"] + ".txt")
        if not os.path.exists(pfad):
            pfad = os.path.splitext(pfad)[0] + ".kurz"
        if not os.path.exists(pfad): continue
        ref = ref_all[(t["Ort"], t["Signatur"], int(t["Bild"]))]
        ant = antwort_lesen(pfad)
        paar, extra = zuordnen(ref, ant)
        c = Counter()
        for i, r in enumerate(ref):
            if i not in paar:
                c["nicht gefunden"] += 1
                zeilen.append({"Test": t["Test"], "Ref_ID": r["ID"], "Modell_Nr": "", "Feld": "(Eintrag)", "Referenz": r["Kind_Vorname"] + " " + r["Vater_Nachname"],
                               "Modell": "", "Aehnlichkeit": "", "Urteil": "nicht gefunden", "Modell_unsicher": "", "sicher_falsch": ""})
                continue
            a = ant[paar[i]]
            for feld in FELDER:
                b = feld_bewerten(feld, r, a)
                if not b: continue
                c[b["Urteil"]] += 1; c["sicher falsch"] += b["sicher_falsch"] == "ja"
                je_feld[feld][b["Urteil"]] += 1; je_feld[feld]["sicher falsch"] += b["sicher_falsch"] == "ja"
                zeilen.append({"Test": t["Test"], "Ref_ID": r["ID"], "Modell_Nr": a.get("Nr", ""), "Feld": feld, **b})
        for j in extra:
            a = ant[j]
            zeilen.append({"Test": t["Test"], "Ref_ID": "", "Modell_Nr": a.get("Nr", ""), "Feld": "(Eintrag)", "Referenz": "",
                           "Modell": (a.get("Kind_Vorname") or "") + " " + (a.get("Vater_Nachname") or ""), "Aehnlichkeit": "",
                           "Urteil": "zusätzlich", "Modell_unsicher": "", "sicher_falsch": ""})
        p = prot.get((modell, t["Test"]), {})
        je_test.append((t, len(ref), len(ant), len(paar), len(extra), c, p.get("Minuten", ""), p.get("Nachfragen", "")))
    if not je_test: raise SystemExit(f"keine Antworten unter modelltest/antworten/{modell}/")
    with open(os.path.join(D, f"ergebnis_{modell}.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, ["Test", "Ref_ID", "Modell_Nr", "Feld", "Referenz", "Modell", "Aehnlichkeit", "Urteil", "Modell_unsicher", "sicher_falsch"], delimiter=";")
        w.writeheader(); w.writerows(zeilen)
    print(f"Modell: {modell}\n")
    print(f"{'Test':18} {'Jahre':11} {'Ref':>3} {'Mod':>3} {'zugeo':>5} {'zus':>3}  {'gleich':>6} {'ähnl':>5} {'falsch':>6} {'fehlt':>5} {'sich.f':>6} {'ref_uns':>7}  {'gut%':>5}  Min  Nachfr.")
    for t, nr, na, np_, ne, c, mi, nf in je_test:
        gew = c["gleich"] + c["ähnlich"] + c["falsch"] + c["fehlt"]
        gut = 100 * (c["gleich"] + c["ähnlich"]) / gew if gew else 0
        print(f"{t['Test']:18} {t['Jahre']:11} {nr:>3} {na:>3} {np_:>5} {ne:>3}  {c['gleich']:>6} {c['ähnlich']:>5} {c['falsch']:>6} {c['fehlt']:>5} {c['sicher falsch']:>6} {c['ref_uns']:>7}  {gut:>5.1f}  {mi:>3}  {nf}")
    print(f"\n{'Feld':16} {'gleich':>6} {'ähnl':>5} {'falsch':>6} {'fehlt':>5} {'zusatz':>6} {'sich.f':>6} {'ref_uns':>7}")
    for feld in FELDER:
        c = je_feld[feld]
        print(f"{feld:16} {c['gleich']:>6} {c['ähnlich']:>5} {c['falsch']:>6} {c['fehlt']:>5} {c['zusatz']:>6} {c['sicher falsch']:>6} {c['ref_uns']:>7}")
    print(f"\nEinzelheiten: modelltest/ergebnis_{modell}.csv  (gut% = (gleich+ähnlich) / gewertete Felder)")

if __name__ == "__main__":
    main()
