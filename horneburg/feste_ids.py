"""Feste Personen- und Familien-IDs, genutzt von horneburg/ofb_link.py und ahsen/ofb_link.py."""
import csv
import datetime
import os
import re
from collections import defaultdict


def _lies(pfad):
    with open(pfad, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


# Feste Schlüssel (mit Jörg abgestimmt 12/2026): Ein Register hält für jeden Schlüssel (Personen: Erwähnung,
# Familien: Heirat/Taufe/auswärtiger Eintrag) die ID seiner Gruppe fest. Eine Gruppe behält die ID, die die meisten
# ihrer Schlüssel schon tragen. Werden zwei Gruppen zusammengeführt, bleibt die ID mit mehr Schlüsseln (bei
# Gleichstand die kleinere), die andere steht mit Nachfolger im Verlauf. Wird eine Gruppe getrennt, behält der Teil
# mit mehr Schlüsseln die ID. Neue Gruppen bekommen die nächste freie Nummer (in der Reihenfolge `ordnung`).
# Eine ID wird nie neu vergeben.
def feste_ids(gruppen, praefixe, ordnung, stellen, register, verlauf_datei, schluessel_spalte, id_spalte):
    reg = {z[schluessel_spalte]: z[id_spalte] for z in _lies(register)} if os.path.exists(register) else {}
    verlauf = _lies(verlauf_datei) if os.path.exists(verlauf_datei) else []
    pf_von = lambda x: re.match(r"[A-Z]*", x).group()
    zaehl = []   # (Anzahl Schlüssel mit dieser ID, ID, Gruppe)
    for i, g in enumerate(gruppen):
        c = defaultdict(int)
        for k in g:
            if k in reg and pf_von(reg[k]) == praefixe[i]:
                c[reg[k]] += 1
        zaehl += [(n_, x, i) for x, n_ in c.items()]
    ids, vergeben = {}, set()
    for n_, x, i in sorted(zaehl, key=lambda z: (-z[0], z[1], z[2])):
        if i not in ids and x not in vergeben:
            ids[i] = x; vergeben.add(x)
    benutzt = set(reg.values()) | {z[id_spalte] for z in verlauf} | {z["Nachfolger"] for z in verlauf}
    naechste = {pf: max([int(x[len(pf):]) for x in benutzt if x and pf_von(x) == pf] or [0]) + 1 for pf in stellen}
    for i in sorted((i for i in range(len(gruppen)) if i not in ids), key=lambda i: ordnung[i]):
        pf = praefixe[i]
        ids[i] = f"{pf}{naechste[pf]:0{stellen[pf]}d}"; naechste[pf] += 1
    neu = {k: ids[i] for i, g in enumerate(gruppen) for k in g}
    # IDs, die verschwinden: Nachfolger ist die ID, bei der die meisten ihrer Schlüssel jetzt stehen
    alt = defaultdict(lambda: defaultdict(int))
    for k, x in reg.items():
        if k in neu:
            alt[x][neu[k]] += 1
    bekannt = {z[id_spalte] for z in verlauf}
    heute = datetime.date.today().isoformat()
    for x in sorted(set(reg.values()) - set(neu.values()) - bekannt):
        nf = max(alt[x].items(), key=lambda z: (z[1], z[0]))[0] if alt[x] else ""
        verlauf.append({id_spalte: x, "Nachfolger": nf, "Datum": heute,
                        "Grund": "zusammengeführt" if nf else "kein Eintrag mehr"})
    with open(register, "w", encoding="utf-8-sig", newline="") as f_:
        w_ = csv.writer(f_, delimiter=";"); w_.writerow([schluessel_spalte, id_spalte])
        w_.writerows(sorted(neu.items(), key=lambda z: (z[1], z[0])))
    if verlauf:
        with open(verlauf_datei, "w", encoding="utf-8-sig", newline="") as f_:
            w_ = csv.DictWriter(f_, [id_spalte, "Nachfolger", "Datum", "Grund"], delimiter=";")
            w_.writeheader(); w_.writerows(verlauf)
    return [ids[i] for i in range(len(gruppen))]
