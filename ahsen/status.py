#!/usr/bin/env python3
"""Fortschritt der Ahsen-Transkription (St. Marien): welche Bilder sind erledigt, welches Paket ist das nächste.
python3 status.py [BUCH]   -> Übersicht; mit --naechstes BUCH GROESSE: nächstes offenes Paket (von bis)
Bilder laut scans/<SIG>/index.csv (Bilder selbst müssen dafür nicht geladen sein).
Erledigt = Bild in agenten/fortschritt.txt ("<SIG> <Bild> fertig")."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
REIHE = ["KB015", "KB012", "KB009", "KB005_1", "KB004", "KB003", "KB001"]   # mit Jörg abgestimmt 12/2026: KB015 zuerst, dann rückwärts
def bilder(sig):
    fp = f"{D}/scans/{sig}/index.csv"
    if not os.path.exists(fp): return []
    return [int(z.split(";")[0]) for z in open(fp, encoding="utf-8").read().splitlines()[1:] if z.strip()]
def erledigt(sig):
    done = set(); fp = f"{D}/agenten/fortschritt.txt"
    if os.path.exists(fp):
        for z in open(fp, encoding="utf-8"):
            t = z.split()
            if len(t) >= 3 and t[0] == sig and t[2] == "fertig": done.add(int(t[1]))
    return done
def naechstes(sig, n):
    d = erledigt(sig); offen = [b for b in bilder(sig) if b not in d]
    if not offen: return None
    von = offen[0]; paket = [b for b in offen if b < von + n]
    return von, paket[-1]
if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[1] == "--naechstes":
        r = naechstes(sys.argv[2], int(sys.argv[3])); print(f"{r[0]:03d}-{r[1]:03d}" if r else "fertig")
    else:
        for sig in ([sys.argv[1]] if len(sys.argv) > 1 else REIHE):
            a = bilder(sig)
            if not a: print(f"{sig}: keine index.csv"); continue
            d = erledigt(sig); offen = [b for b in a if b not in d]
            print(f"{sig}: {len(a)} Bilder, {len(a)-len(offen)} erledigt, offen: {offen[:15]}{' …' if len(offen) > 15 else ''}")
