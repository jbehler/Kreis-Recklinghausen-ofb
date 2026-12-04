#!/usr/bin/env python3
"""Fortschritt der Datteln-Transkription: welche Bilder sind erledigt, welches Paket ist das nächste.
python3 status.py [BUCH]   -> Übersicht; mit --naechstes BUCH GROESSE: nächstes offenes Paket (von bis)
Erledigt = Bild in agenten/fortschritt.txt ("<SIG> <Bild> fertig")."""
import glob, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
REIHE = ["KB028", "KB024", "KB022", "KB019", "KB016", "KB014", "KB013", "KB012", "KB011", "KB009", "KB007", "KB006", "KB003", "KB001"]
def bilder(sig):
    return sorted(int(re.match(rf"{sig}_(\d+)_", os.path.basename(f)).group(1)) for f in glob.glob(f"{D}/scans/{sig}/{sig}_*.jpg"))
def erledigt(sig):
    done = set()
    fp = f"{D}/agenten/fortschritt.txt"
    if os.path.exists(fp):
        for z in open(fp, encoding="utf-8"):
            t = z.split()
            if len(t) >= 3 and t[0] == sig and t[2] == "fertig": done.add(int(t[1]))
    return done
def naechstes(sig, n):
    alle = bilder(sig); d = erledigt(sig)
    offen = [b for b in alle if b not in d]
    if not offen: return None
    von = offen[0]; paket = [b for b in offen if b < von + n]
    return von, paket[-1]
if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[1] == "--naechstes":
        r = naechstes(sys.argv[2], int(sys.argv[3])); print(f"{r[0]:03d}-{r[1]:03d}" if r else "fertig")
    else:
        for sig in ([sys.argv[1]] if len(sys.argv) > 1 else REIHE):
            a = bilder(sig)
            if not a: print(f"{sig}: noch nicht heruntergeladen"); continue
            d = erledigt(sig); offen = [b for b in a if b not in d]
            print(f"{sig}: {len(a)} Bilder, {len(a)-len(offen)} erledigt, offen: {offen[:15]}{' …' if len(offen) > 15 else ''}")
