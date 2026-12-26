#!/usr/bin/env python3
"""Klärung und Zusammenführung von Dubletten in den sich überschneidenden Dattelner Taufbüchern.

Verhältnis der sich überschneidenden Dattelner Taufbücher (St. Amandus):
- KB016 (1781–1831): älteres Taufbuch; überschneidet sich ab 1826 mit KB019.
- KB019 (1826–1839): neueres Taufbuch; dient ab 1826 als kanonischer Haupteintrag.

Aufruf:
  python3 datteln/dubletten.py
(wird auch direkt von datteln/datteln2csv.py genutzt)
"""
import csv
import os
import re
from collections import Counter, defaultdict
from datetime import date
from difflib import SequenceMatcher

# Priorität für den kanonischen Haupteintrag (kleiner = bevorzugt)
BUCH_PRIO = {
    "KB019": 1,
    "KB022": 1,
    "KB024": 1,
    "KB028": 1,
    "KB016": 2,
}

# Buchpaare mit zeitlicher Überlappung
UEBERLAPPUNGEN = [
    ("KB016", "KB019"),
]


def _norm(s: str) -> str:
    s = (s or "").lower()
    if s in ("[ohne namen]", "[nicht genannt]", "[leer]", "ohne namen", "nicht genannt"):
        return ""
    for a, b in (
        ("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"),
        ("ë", "e"), ("ï", "i"), ("j", "i"), ("y", "i"),
        ("ph", "f"), ("ck", "k"), ("dt", "t"), ("th", "t"),
        ("c", "k"), ("v", "f"), ("w", "f"),
    ):
        s = s.replace(a, b)
    return re.sub(r"[^a-z]", "", s)


def _sim(a: str, b: str):
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return None
    return SequenceMatcher(None, na, nb).ratio()


def _parse_iso(s: str):
    s = (s or "").strip().rstrip("?")
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", s)
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _pair_score(a: dict, b: dict):
    da, db = a["_d"], b["_d"]

    if not da or not db:
        ya, yb = (a["Datum_ISO"] or "")[:7], (b["Datum_ISO"] or "")[:7]
        if len(ya) == 7 and ya == yb and ya[:4].isdigit() and ya[5:7].isdigit():
            sf = _sim(a["Vater_Nachname"], b["Vater_Nachname"])
            sm = _sim(a["Mutter_Nachname"], b["Mutter_Nachname"])
            sk = _sim(a["Kind_Vorname"], b["Kind_Vorname"])
            if ((sf or 0) >= 0.80 or (sm or 0) >= 0.80) and (sk or 0) >= 0.70:
                return 3.0 + (sf or 0) + (sm or 0) + (sk or 0), "teil_datum", 0
        return -1.0, None, None

    dd = abs((da - db).days)
    same_y = da.year == db.year
    same_ym = same_y and da.month == db.month
    same_yd = same_y and da.day == db.day

    if dd <= 14:
        date_kind = "exakt" if dd == 0 else f"diff_{dd}d"
    elif same_yd and abs(da.month - db.month) <= 3:
        date_kind = f"monat_diff_{dd}d"
    elif same_ym and abs(da.day - db.day) <= 20:
        date_kind = f"tag_diff_{dd}d"
    else:
        return -1.0, None, None

    sf = _sim(a["Vater_Nachname"], b["Vater_Nachname"])
    sm = _sim(a["Mutter_Nachname"], b["Mutter_Nachname"])
    sk = _sim(a["Kind_Vorname"], b["Kind_Vorname"])
    sv = _sim(a["Vater_Vorname"], b["Vater_Vorname"])

    both_no_parents = (
        not _norm(a["Vater_Nachname"])
        and not _norm(b["Vater_Nachname"])
        and not _norm(a["Mutter_Nachname"])
        and not _norm(b["Mutter_Nachname"])
    )
    if both_no_parents:
        if dd == 0 and (sk or 0) >= 0.70:
            return 10.0 + (sk or 0), date_kind, dd
        return -1.0, None, None

    vals = [x for x in (sf, sm, sk) if x is not None]
    if not vals:
        return -1.0, None, None
    avg_name = sum(vals) / len(vals)

    if dd == 0:
        if (
            avg_name >= 0.55
            or (sf is not None and sf >= 0.75 and ((sk or 0) >= 0.50 or sk is None))
            or (sm is not None and sm >= 0.75 and ((sk or 0) >= 0.50 or sk is None))
        ):
            return 10.0 + avg_name + (sv or 0) * 0.2, date_kind, dd
    elif dd <= 14:
        if avg_name >= 0.70 and ((sf or 0) >= 0.65 or (sm or 0) >= 0.65):
            return 5.0 - dd * 0.1 + avg_name + (sv or 0) * 0.2, date_kind, dd
        if sk is None and (sf or 0) >= 0.65 and (sm or 0) >= 0.80:
            return 4.5 - dd * 0.1 + ((sf or 0) + (sm or 0)) / 2, date_kind, dd
    else:
        if avg_name >= 0.80 and (sf or 0) >= 0.75 and (sm or 0) >= 0.75:
            return 2.0 + avg_name + (sv or 0) * 0.2, date_kind, dd

    return -1.0, None, None


def dedupliziere(rows: list[dict]):
    """Gruppiert Dubletten über sich überschneidende Bücher.

    Gibt zurück:
      - bereinigt: Liste kanonischer Zeilen (jeweils mit Feld 'Weitere_Quellen')
      - dubletten: Liste der zusammengeführten Dubletten-Zeilen (ID -> Haupteintrag)
      - stats: Dict mit Kennzahlen
    """
    work = []
    for r in rows:
        rc = dict(r)
        rc["_d"] = _parse_iso(r.get("Datum_ISO", ""))
        work.append(rc)

    parent = {r["ID"]: r["ID"] for r in work}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a_id, b_id):
        ra, rb = find(a_id), find(b_id)
        if ra != rb:
            parent[rb] = ra

    by_book = defaultdict(list)
    for r in work:
        by_book[r["Signatur"]].append(r)

    for b1, b2 in UEBERLAPPUNGEN:
        cands = []
        for a in by_book[b1]:
            for b in by_book[b2]:
                sc, kind, dd = _pair_score(a, b)
                if sc > 0:
                    cands.append((sc, a, b, kind, dd))
        cands.sort(key=lambda x: -x[0])
        used1, used2 = set(), set()
        for sc, a, b, kind, dd in cands:
            if a["ID"] in used1 or b["ID"] in used2:
                continue
            used1.add(a["ID"])
            used2.add(b["ID"])
            union(a["ID"], b["ID"])

    clusters = defaultdict(list)
    for r in work:
        clusters[find(r["ID"])].append(r)

    bereinigt = []
    dubletten = []
    kollisionen = 0
    combos = Counter()

    def cluster_sort_key(members):
        members_s = sorted(members, key=lambda x: (BUCH_PRIO.get(x["Signatur"], 99), x["ID"]))
        p = members_s[0]
        return (p.get("Datum_ISO") or "9999", p["ID"])

    for members in sorted(clusters.values(), key=cluster_sort_key):
        sigs = [m["Signatur"] for m in members]
        if len(sigs) != len(set(sigs)):
            kollisionen += 1
        combos[tuple(sorted(sigs))] += 1

        members_sorted = sorted(members, key=lambda x: (BUCH_PRIO.get(x["Signatur"], 99), x["ID"]))
        primaer = members_sorted[0]
        weitere = members_sorted[1:]

        out_row = {k: v for k, v in primaer.items() if k != "_d"}
        out_row["Weitere_Quellen"] = ", ".join(m["ID"] for m in weitere)
        bereinigt.append(out_row)

        for w in weitere:
            dates = [m["_d"] for m in (primaer, w) if m["_d"]]
            max_diff = (max(dates) - min(dates)).days if len(dates) >= 2 else 0
            date_variants = sorted({f"{m['Signatur']}:{m['Datum_ISO']}" for m in (primaer, w)})
            if max_diff == 0 and primaer["Datum_ISO"] == w["Datum_ISO"]:
                match_typ = "exakt"
            elif max_diff == 0:
                match_typ = "teil_datum"
            elif max_diff <= 14:
                match_typ = f"datum_diff_{max_diff}d"
            else:
                match_typ = f"monat_oder_tag_diff_{max_diff}d"

            dubletten.append({
                "ID": w["ID"],
                "Haupteintrag": primaer["ID"],
                "Buecher": " + ".join(sorted((primaer["Signatur"], w["Signatur"]))),
                "Match_Typ": match_typ,
                "Max_Datum_Diff_Tage": str(max_diff),
                "Datum_Haupteintrag": primaer["Datum_ISO"],
                "Datum_Varianten": " | ".join(date_variants) if len(date_variants) > 1 else "",
                "Kind_Haupteintrag": primaer["Kind_Vorname"],
                "Vater_Haupteintrag": f"{primaer['Vater_Vorname']} {primaer['Vater_Nachname']}".strip(),
                "Mutter_Haupteintrag": f"{primaer['Mutter_Vorname']} {primaer['Mutter_Nachname']}".strip(),
            })

    stats = {
        "roh": len(rows),
        "bereinigt": len(bereinigt),
        "dubletten_zeilen": len(dubletten),
        "kollisionen": kollisionen,
        "kombinationen": dict(combos),
    }
    return bereinigt, dubletten, stats


if __name__ == "__main__":
    D = os.path.dirname(os.path.abspath(__file__))
    quelle = os.path.join(D, "taufen_datteln_alle.csv")
    if not os.path.exists(quelle):
        quelle = os.path.join(D, "taufen_datteln.csv")
    with open(quelle, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh, delimiter=";"))
    bereinigt, dubletten, stats = dedupliziere(rows)
    print(f"Roh: {stats['roh']} -> Bereinigt: {stats['bereinigt']} ({stats['dubletten_zeilen']} Dubletten, {stats['kollisionen']} Kollisionen)")
    for k, v in sorted(stats["kombinationen"].items()):
        print(f"  {' + '.join(k)}: {v}")
    nicht_exakt = [d for d in dubletten if d["Match_Typ"] != "exakt"]
    print(f"Nicht-exakte Daten: {len(nicht_exakt)}")
    for d in nicht_exakt:
        print(" ", d)
