#!/usr/bin/env python3
"""Klärung und Zusammenführung von Dubletten in den sich überschneidenden Dattelner Kirchenbüchern.

Verhältnis der sich überschneidenden Dattelner Taufbücher (St. Amandus):
- KB012 (1775–1784): laufendes Taufbuch; überschneidet sich 11/1781–05/1784 mit KB016.
- KB013 (1784–1802): laufendes Taufbuch; überschneidet sich 05/1784–05/1802 mit KB016.
- KB016 (1781–1831): Parallel-Taufbuch nach Verordnung von 1779; eigenständig 05/1802–12/1825
  (solange KB014 1802–1811 nicht erfasst ist), überschneidet sich 11/1781–05/1802 mit KB012/KB013
  und 1826–1831 mit KB019.
- KB019 (1826–1839): neueres Tabellen-Taufbuch; dient ab 1826 als kanonischer Haupteintrag.

Verhältnis der sich überschneidenden Dattelner Heiratsbücher (St. Amandus):
- KB017 (1781–1831): lateinisches Heiratsbuch; überschneidet sich 1826–1831 vollständig mit KB020.
- KB020 (1826–1859): ausführlicheres deutsches Heiratsbuch (mit Beruf/Wohnort); dient ab 1826
  als kanonischer Haupteintrag.

Aufruf:
  python3 datteln/dubletten.py
(wird auch direkt von datteln/datteln2csv.py und datteln/heiraten2csv.py genutzt)
"""
import csv
import os
import re
from collections import Counter, defaultdict
from datetime import date
from difflib import SequenceMatcher

# Priorität für den kanonischen Haupteintrag (kleiner = bevorzugt)
BUCH_PRIO = {
    "KB012": 1,
    "KB013": 1,
    "KB019": 1,
    "KB022": 1,
    "KB024": 1,
    "KB028": 1,
    "KB016": 2,
}

# Buchpaare mit zeitlicher Überlappung (Taufen)
UEBERLAPPUNGEN = [
    ("KB012", "KB016"),
    ("KB013", "KB016"),
    ("KB016", "KB019"),
]

# Manuell geprüfte 1:1-Paare, bei denen ein Eintrag vollständig unlesbar ist:
# DAT_KB013-072-01 (Nachtrag „XX“ zwischen 10. und 13. Juni 1790, „baptizatus“, sonst durch Tinte unlesbar)
# = DAT_KB016-042-16 (11. Juni 1790, Henr. Wilh., Eltern Wilh. Rüping × Mar. Elis. Hamphof).
FESTE_PAARE = [
    ("DAT_KB013-072-01", "DAT_KB016-042-16"),
]

# Priorität und Überlappungen für Heiraten
HEIRAT_PRIO = {
    "KB020": 1,
    "KB025": 1,
    "KB017": 2,
}

HEIRAT_UEBERLAPPUNGEN = [
    ("KB017", "KB020"),
]

_GENANNT = re.compile(
    r",?\s*\b(?:condict\w*|cond\.?|cdta?\.?|cdtus|cdti|dict\w*|dt[aiou]?\.?|genannt|gen\.?:?|gt\.?|geboren|geb\.?|nata|natus|sive|vel|alias|vulgo)\b\.?\s*",
    re.I,
)


def _norm(s: str) -> str:
    s = (s or "").strip().lower()
    if s in ("[ohne namen]", "[nicht genannt]", "[leer]", "ohne namen", "nicht genannt", "ohne vorname", "?"):
        return ""
    for a, b in (
        ("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"),
        ("æ", "ae"), ("ë", "e"), ("ï", "i"), ("j", "i"), ("y", "i"),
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


def _nn_teile(s: str) -> list[str]:
    teile = [t.strip() for t in _GENANNT.split(s or "") if t.strip()]
    erweitert = list(teile)
    for t in teile:
        erstes = t.split()[0]
        if erstes != t and len(erstes) >= 4:
            erweitert.append(erstes)
    return erweitern_dedup(erweitert)


def erweitern_dedup(xs: list[str]) -> list[str]:
    return list(dict.fromkeys(xs))


def _sim_nn(a: str, b: str):
    """Familiennamen-Ähnlichkeit sowohl vollständig als auch über Genannt-/Geboren-Bestandteile."""
    vals = []
    s0 = _sim(a, b)
    if s0 is not None:
        vals.append(s0)
    ta, tb = _nn_teile(a), _nn_teile(b)
    for pa in ta:
        for pb in tb:
            s = _sim(pa, pb)
            if s is not None:
                vals.append(s)
    return max(vals) if vals else None


def _parse_iso(s: str):
    s = (s or "").strip().rstrip("?")
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", s)
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def _day_from_quelle(s: str):
    m = re.match(r"^\s*(\d{1,2})\b", s or "")
    return int(m.group(1)) if m else None


def _paten_sim(a: dict, b: dict) -> float:
    pa = " ".join(filter(None, (a.get("Pate1", ""), a.get("Pate2", ""))))
    pb = " ".join(filter(None, (b.get("Pate1", ""), b.get("Pate2", ""))))
    return _sim(pa, pb) or 0.0


def _ist_unlesbar(r: dict) -> bool:
    return (
        not _norm(r.get("Kind_Vorname", ""))
        and not _norm(r.get("Vater_Nachname", ""))
        and not _norm(r.get("Mutter_Nachname", ""))
    )


def _pair_score(a: dict, b: dict):
    da, db = a["_d"], b["_d"]

    if not da or not db:
        ya, yb = (a["Datum_ISO"] or "")[:7], (b["Datum_ISO"] or "")[:7]
        if len(ya) == 7 and ya == yb and ya[:4].isdigit() and ya[5:7].isdigit():
            sf = _sim_nn(a["Vater_Nachname"], b["Vater_Nachname"])
            sm = _sim_nn(a["Mutter_Nachname"], b["Mutter_Nachname"])
            sk = _sim(a["Kind_Vorname"], b["Kind_Vorname"])
            sv = _sim(a["Vater_Vorname"], b["Vater_Vorname"])
            sp = _paten_sim(a, b)
            if ((sf or 0) >= 0.70 or (sm or 0) >= 0.70) and ((sk or 0) >= 0.60 or sp >= 0.55):
                return 3.0 + (sf or 0) + (sm or 0) + (sk or 0) + sp * 0.5, "teil_datum", 0
            if sp >= 0.65 and ((sk or 0) >= 0.60 or (sv or 0) >= 0.60):
                return 2.5 + sp + (sk or 0), "teil_datum", 0
            return -1.0, None, None

        # Nur Jahr in einem Buch (z. B. KB016 ohne wiederholten Monat), Tag in Datum_Quelle stimmt überein
        y4a, y4b = (a["Datum_ISO"] or "")[:4], (b["Datum_ISO"] or "")[:4]
        if len(y4a) == 4 and y4a == y4b and y4a.isdigit():
            day_ok = (
                (da is not None and _day_from_quelle(b.get("Datum_Quelle", "")) == da.day)
                or (db is not None and _day_from_quelle(a.get("Datum_Quelle", "")) == db.day)
            )
            if day_ok:
                sf = _sim_nn(a["Vater_Nachname"], b["Vater_Nachname"])
                sm = _sim_nn(a["Mutter_Nachname"], b["Mutter_Nachname"])
                sk = _sim(a["Kind_Vorname"], b["Kind_Vorname"])
                sp = _paten_sim(a, b)
                if ((sf or 0) >= 0.75 or (sm or 0) >= 0.75) and ((sk or 0) >= 0.70 or sp >= 0.65):
                    return 2.8 + (sf or 0) + (sm or 0) + (sk or 0) + sp * 0.5, "teil_datum", 0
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

    sf = _sim_nn(a["Vater_Nachname"], b["Vater_Nachname"])
    sm = _sim_nn(a["Mutter_Nachname"], b["Mutter_Nachname"])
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
        sp = _paten_sim(a, b)
        if sp >= 0.55 and ((sf or 0) >= 0.40 or (sm or 0) >= 0.40 or (sv or 0) >= 0.55 or (sk or 0) >= 0.45):
            return 9.5 + sp + avg_name * 0.5, date_kind, dd
    elif dd <= 14:
        if avg_name >= 0.70 and ((sf or 0) >= 0.65 or (sm or 0) >= 0.65):
            return 5.0 - dd * 0.1 + avg_name + (sv or 0) * 0.2, date_kind, dd
        if sk is None and (sf or 0) >= 0.65 and (sm or 0) >= 0.80:
            return 4.5 - dd * 0.1 + ((sf or 0) + (sm or 0)) / 2, date_kind, dd
        if dd <= 5:
            sp = _paten_sim(a, b)
            if sp >= 0.60 and ((sk or 0) >= 0.45 or (sv or 0) >= 0.55 or (sf or 0) >= 0.60 or (sm or 0) >= 0.60):
                return 4.0 - dd * 0.1 + sp + avg_name * 0.5, date_kind, dd
    else:
        if avg_name >= 0.80 and (sf or 0) >= 0.75 and (sm or 0) >= 0.75:
            return 2.0 + avg_name + (sv or 0) * 0.2, date_kind, dd

    return -1.0, None, None


def dedupliziere(rows: list[dict]):
    """Gruppiert Dubletten über sich überschneidende Taufbücher.

    Gibt zurück:
      - bereinigt: Liste kanonischer Zeilen (jeweils mit Feld 'Weitere_Quellen')
      - dubletten: Liste der zusammengeführten Dubletten-Zeilen (ID -> Haupteintrag)
      - stats: Dict mit Kennzahlen
    """
    work = []
    for r in rows:
        rc = dict(r)
        rc["_d"] = _parse_iso(r.get("Datum_ISO", ""))
        y = (r.get("Datum_ISO") or "")[:4]
        rc["_y"] = int(y) if y.isdigit() else None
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

    by_book_y = defaultdict(lambda: defaultdict(list))
    for r in work:
        by_book_y[r["Signatur"]][r["_y"]].append(r)

    for b1, b2 in UEBERLAPPUNGEN:
        cands = []
        for y, rs1 in by_book_y[b1].items():
            rs2 = []
            if y is not None:
                for yy in (y - 1, y, y + 1):
                    rs2.extend(by_book_y[b2].get(yy, []))
                rs2.extend(by_book_y[b2].get(None, []))
            else:
                for lst in by_book_y[b2].values():
                    rs2.extend(lst)
            for a in rs1:
                for b in rs2:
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

    for id1, id2 in FESTE_PAARE:
        if id1 in parent and id2 in parent:
            union(id1, id2)

    clusters = defaultdict(list)
    for r in work:
        clusters[find(r["ID"])].append(r)

    bereinigt = []
    dubletten = []
    kollisionen = 0
    combos = Counter()

    def member_prio(m):
        return (1 if _ist_unlesbar(m) else 0, BUCH_PRIO.get(m["Signatur"], 99), m["ID"])

    def cluster_sort_key(members):
        p = sorted(members, key=member_prio)[0]
        return (p.get("Datum_ISO") or "9999", p["ID"])

    for members in sorted(clusters.values(), key=cluster_sort_key):
        sigs = [m["Signatur"] for m in members]
        if len(sigs) != len(set(sigs)):
            kollisionen += 1
        combos[tuple(sorted(sigs))] += 1

        members_sorted = sorted(members, key=member_prio)
        primaer = members_sorted[0]
        weitere = members_sorted[1:]

        out_row = {k: v for k, v in primaer.items() if k not in ("_d", "_y")}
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


def _heirat_pair_score(a: dict, b: dict):
    da, db = a["_d"], b["_d"]
    sb = _sim_nn(a["Br_NN"], b["Br_NN"])
    sf = _sim_nn(a["Braut_NN"], b["Braut_NN"])
    sbv = _sim(a["Br_VN"], b["Br_VN"])
    sfv = _sim(a["Braut_VN"], b["Braut_VN"])

    if not da or not db:
        ya, yb = (a["Datum_ISO"] or "")[:7], (b["Datum_ISO"] or "")[:7]
        if len(ya) == 7 and ya == yb and ya[:4].isdigit() and ya[5:7].isdigit():
            if (sb or 0) >= 0.70 and (sf or 0) >= 0.70:
                return 3.0 + (sb or 0) + (sf or 0) + ((sbv or 0) + (sfv or 0)) * 0.2, "teil_datum", 0
        return -1.0, None, None

    dd = abs((da - db).days)
    same_y = da.year == db.year
    same_yd = same_y and da.day == db.day

    if dd == 0:
        if ((sb or 0) >= 0.55 and (sf or 0) >= 0.55) or ((sb or 0) >= 0.80 and (sfv or 0) >= 0.60) or ((sf or 0) >= 0.80 and (sbv or 0) >= 0.60):
            return 10.0 + (sb or 0) + (sf or 0) + ((sbv or 0) + (sfv or 0)) * 0.2, "exakt", 0
    elif dd <= 14:
        if (sb or 0) >= 0.70 and (sf or 0) >= 0.70:
            return 5.0 - dd * 0.1 + (sb or 0) + (sf or 0) + ((sbv or 0) + (sfv or 0)) * 0.2, f"diff_{dd}d", dd
    elif same_yd and abs(da.month - db.month) <= 4:
        # Fehlendes Monatswort in einem Buch (z. B. KB017 „25ta“ ohne „Octobris“ -> Julius geerbt)
        if (sb or 0) >= 0.85 and (sf or 0) >= 0.85:
            return 2.5 + (sb or 0) + (sf or 0) + ((sbv or 0) + (sfv or 0)) * 0.2, f"monat_diff_{dd}d", dd

    return -1.0, None, None


def dedupliziere_heiraten(rows: list[dict]):
    """Gruppiert Dubletten über sich überschneidende Heiratsbücher (KB017 × KB020, 1826–1831)."""
    work = []
    for r in rows:
        rc = dict(r)
        rc["_d"] = _parse_iso(r.get("Datum_ISO", ""))
        y = (r.get("Datum_ISO") or "")[:4]
        rc["_y"] = int(y) if y.isdigit() else None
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

    by_book_y = defaultdict(lambda: defaultdict(list))
    for r in work:
        by_book_y[r["Signatur"]][r["_y"]].append(r)

    for b1, b2 in HEIRAT_UEBERLAPPUNGEN:
        cands = []
        for y, rs1 in by_book_y[b1].items():
            rs2 = []
            if y is not None:
                for yy in (y - 1, y, y + 1):
                    rs2.extend(by_book_y[b2].get(yy, []))
                rs2.extend(by_book_y[b2].get(None, []))
            else:
                for lst in by_book_y[b2].values():
                    rs2.extend(lst)
            for a in rs1:
                for b in rs2:
                    sc, kind, dd = _heirat_pair_score(a, b)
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

    def member_prio(m):
        return (HEIRAT_PRIO.get(m["Signatur"], 99), m["ID"])

    def cluster_sort_key(members):
        p = sorted(members, key=member_prio)[0]
        return (p["ID"],)

    for members in sorted(clusters.values(), key=cluster_sort_key):
        sigs = [m["Signatur"] for m in members]
        if len(sigs) != len(set(sigs)):
            kollisionen += 1
        combos[tuple(sorted(sigs))] += 1

        members_sorted = sorted(members, key=member_prio)
        primaer = members_sorted[0]
        weitere = members_sorted[1:]

        out_row = {k: v for k, v in primaer.items() if k not in ("_d", "_y")}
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
                "Braeutigam_Haupteintrag": f"{primaer['Br_VN']} {primaer['Br_NN']}".strip(),
                "Braut_Haupteintrag": f"{primaer['Braut_VN']} {primaer['Braut_NN']}".strip(),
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
    print(f"Taufen Roh: {stats['roh']} -> Bereinigt: {stats['bereinigt']} ({stats['dubletten_zeilen']} Dubletten, {stats['kollisionen']} Kollisionen)")
    for k, v in sorted(stats["kombinationen"].items()):
        print(f"  {' + '.join(k)}: {v}")

    hquelle = os.path.join(D, "heiraten_datteln_alle.csv")
    if not os.path.exists(hquelle):
        hquelle = os.path.join(D, "heiraten_datteln.csv")
    if os.path.exists(hquelle):
        with open(hquelle, encoding="utf-8-sig") as fh:
            hrows = list(csv.DictReader(fh, delimiter=";"))
        hber, hdub, hstats = dedupliziere_heiraten(hrows)
        print(f"Heiraten Roh: {hstats['roh']} -> Bereinigt: {hstats['bereinigt']} ({hstats['dubletten_zeilen']} Dubletten, {hstats['kollisionen']} Kollisionen)")
        for k, v in sorted(hstats["kombinationen"].items()):
            print(f"  {' + '.join(k)}: {v}")
        for d in hdub:
            if d["Match_Typ"] != "exakt":
                print("  Heirat nicht-exakt:", d)

