"""Namensstammbaum Horneburg: Weitergabe der Rufnamen von Paten an Taufkinder.

Kein Stammbaum der Abstammung. Eine Linie bedeutet: Das Kind trägt einen Rufnamen seines Paten,
und der Pate ist nach Name und Lebenszeit einer Person im OFB zugeordnet.

Die Zuordnung Pate -> Person entsteht nur hier für die Auswertung. Sie ist rechnerisch, wurde nicht
von Hand geprüft und geht nicht in das OFB, das PID-Register oder den GEDCOM-Export ein.

    gestuetzt   genau eine Person des OFB passt nach Name und Lebenszeit, und sie ist nah mit dem Kind
                verwandt oder trägt mindestens zwei übereinstimmende Vornamen
    vorschlag   nur ein Rufname, der Familienname und die Lebenszeit passen, die Lesung hat ein „?“,
                der Vorname ist eine Kurzform (Dina), oder mehrere Personen passen und eine davon ist
                nah verwandt bzw. als einzige mit Taufe belegt, während die übrigen dieselbe sein können
Alles andere bleibt ohne Zuordnung, ebenso jede Taufe mit einem Stellvertreter. Die Gegenprobe (python3 website/namensstammbaum.py) verschiebt die
Patendaten um 100 Jahre und zeigt, wie viele Zuordnungen dann noch allein durch Zufall entstehen.
"""
import re
from collections import Counter, defaultdict

MIN_ALTER, MAX_ALTER = 7, 80     # Alter des Paten bei der Taufe
VORHER, NACHHER = 20, 30         # ohne Taufe: Jahre vor dem ersten und nach dem letzten Beleg im OFB
ELTERNALTER = 16                 # jüngstes Alter bei Heirat oder Geburt eines Kindes
ZUSATZ = {"johann", "johanna", "maria", "anna"}   # Taufnamen-Zusätze, keine Rufnamen (AGENTS.md, Regel 4)
ZUSATZ_FORMEN = {
    "johann": "johan joan joann joannes johannes joes jois joïs jo joh joa jan hans",
    "johanna": "joanna johana joana", "maria": "mar marie m", "anna": "an ann a",
}
# Ergänzt vornamen_formen.csv nur für diese Auswertung. Theodor und Dietrich setzt auch horneburg/ofb.py gleich.
WEITERE_FORMEN = {
    "Theodor": "Dietrich Diederich Diderich Dietherich Diethrich Dirich", "Joseph": "Joseph.", "Vincenz": "Vincent Vincentz",
    "Mechtild": "Mechtilt Mechtildt Mechell", "Christoph": "Christophel Christoffer Christoffel", "Elisabeth": "Elisabet Elizabeht",
}
KURZFORMEN_NIE = {"louise", "luise", "helene", "elise"}   # eigenständige Formen, keine Zweifelsfälle
TITEL = re.compile(r"^(?:d|dna|dnus|dns|dom|domina|domicella|dominus|rdus|rda|adm|praen|praenob|pl|r|rev|revdus|fraw|frau|herr|h|"
                   r"virgo|jungfer|jgfr|wwe|witwe|wittwe|pastor|vicar|vicarius|capellan)$", re.I)
# Trennt Geburts-, Ehe- und Beinamen: „Schroder vidua Overbeck“, „Wegmann geb. Lucks“, „Türich genannt Schulte Hubbert“
BEINAME = re.compile(r"\b(?:gt|gnt|gen|genan[nd]?t|genandt|zugenannt|modo|alias|cond|con[d]?[ui]ct(?:a|us|ae)|dict(?:a|us|ae)|vulgo|sive|"
                     r"nunc|geb|geborne|geborene|nata|vidua|vid|uxor|ux|relicta|conjux|coniux|wittwe|witwe|wwe|ehefrau|frau)\b\.?", re.I)
# Stellvertreter bei der Taufe. In der Patenspalte steht je nach Eintrag der Vertreter oder der eigentliche Pate
# („Wulff levavit pro Adolpho Planckerman“), deshalb wird bei diesen Taufen niemand zugeordnet.
VERTRETUNG = re.compile(r"\bpro\b(?! temp)|\bloco\b|\bvices?\b(?! Datteln)|\bnomine\b(?! proprio)|vertr[aei]t|stellv|levav|\bhielt\b|\bhob\b|"
                        r"in dessen namen|für sie stand|für seinen Vater", re.I)
ORT = re.compile(r"(?:,|\b(?:zu|zur|in|aus|ex|de parochia)\b).*$")


class Vornamen:
    """Bringt lateinische, deutsche und abgekürzte Vornamen auf eine Form (nur Auswertung)."""

    def __init__(self, formen, kurzformen, vorkommende):
        self.formen = dict(formen)
        for haupt, varianten in WEITERE_FORMEN.items():
            for v in varianten.split():
                self.formen[v.lower().strip(".")] = haupt
        for haupt, varianten in ZUSATZ_FORMEN.items():
            for v in [haupt, *varianten.split()]:
                self.formen[v] = haupt.capitalize()
        zahl = defaultdict(Counter)
        for t in vorkommende:
            zahl[self._grob(t)][t] += 1
        self.haupt = {k: c.most_common(1)[0][0] for k, c in zahl.items()}
        self.kurz = {z["Kurzform"].lower(): z["Vollformen"].split("|") for z in kurzformen
                     if z["Kurzform"].lower() not in KURZFORMEN_NIE}
        self.bekannt = {t.lower() for t in vorkommende} | set(self.formen) | set(self.kurz)

    @staticmethod
    def _grob(t):
        s = t.lower()
        s = re.sub(r"(?<=[a-z]{3})us$", "", s)
        for a, b in (("th", "t"), ("ph", "f"), ("ck", "k"), ("c", "k"), ("y", "i"), ("ie", "i")):
            s = s.replace(a, b)
        s = re.sub(r"(.)\1+", r"\1", s)
        return re.sub(r"[ae]$", "a", s)

    def form(self, t):
        t = t.strip(".,;?")
        return self.formen.get(t.lower()) or self.formen.get(self.haupt.get(self._grob(t), t).lower()) \
            or self.haupt.get(self._grob(t), t)

    def rufnamen(self, vn):
        """Rufnamen ohne die Zusätze Johann(a), Maria und Anna. Kurzformen fehlen hier (siehe moegliche)."""
        teile = [t.strip(".,;?") for t in re.split(r"[\s\-]+", vn or "") if re.search(r"[^\W\d_]", t)]
        return {f for f in map(self.form, teile) if f.lower() not in ZUSATZ}

    def alle(self, vn):
        return {self.form(t) for t in re.split(r"[\s\-]+", vn or "") if re.search(r"[^\W\d_]", t)}

    def moegliche(self, vn):
        """Vollformen zu Kurzformen im Namen, z. B. Dina -> Bernardine, Leonardine …"""
        teile = [t.strip(".,;?").lower() for t in (vn or "").split()]
        return {self.form(v) for t in teile for v in self.kurz.get(t, [])}


def name_teilen(text, vornamen):
    """„D. Adolphus Theodorus Wulff“ -> („Adolphus Theodorus“, [„Wulff“])"""
    woerter = (text or "").replace("(?)", "?").split()
    while woerter and TITEL.match(woerter[0].strip(".,?")) and len(woerter) > 1:
        woerter.pop(0)
    vn = []
    while len(woerter) > 1 and woerter[0].lower().strip(".,?") in vornamen.bekannt:
        vn.append(woerter.pop(0))
    if not vn and len(woerter) > 1:
        vn.append(woerter.pop(0))
    return " ".join(vn), familiennamen(" ".join(woerter))


def familiennamen(text):
    teile = []
    for teil in BEINAME.split((text or "").replace("?", "").replace("(", " ").replace(")", " ")):
        teil = ORT.sub("", teil).strip(" .,;")
        if len(teil) > 2 and teil.lower() not in ("nn", "n.n"):
            teile.append(teil)
    return teile


def jahr(d):
    return int(d[:4]) if re.match(r"\d{4}", d or "") else None


class Person:
    def __init__(self, z):
        self.pid, self.name = z["PID"], " ".join(t for t in (z["Vorname"], z["Familienname"]) if t)
        self.anzeige_vorname = z["Vorname"]
        self.familienname = z["Familienname"]
        self.geschlecht = z["Geschlecht"]
        self.taufe, self.taufe_id = z["Taufe"], z["Taufe_ID"]
        self.tod = z["Tod"]
        self.eltern_fam = z["Eltern_Familie"]
        self.ehen = [f for f in re.split(r"[,\s]+", z["Ehe_Familien"]) if f]
        self.vornamen, self.familie, self.rufnamen = {z["Vorname"]}, {z["Familienname"]}, set()
        self.jahre = [int(j) for j in re.findall(r"\b(1\d{3})-\d\d", z["Heiraten"])]   # Heiraten, Geburten der Kinder

    def geburt(self):
        """Mögliche Geburtsjahre (von, bis)."""
        t = jahr(self.taufe)
        if t:
            return t, t
        if not self.jahre:
            return None
        return max(self.jahre) - (50 if self.geschlecht == "w" else 75), min(self.jahre) - ELTERNALTER

    def kann_pate_sein(self, datum):
        j, g = jahr(datum), self.geburt()
        if not g or g[0] > j - MIN_ALTER or g[1] < j - MAX_ALTER:
            return False
        if not self.taufe and not min(self.jahre) - VORHER <= j <= max(self.jahre) + NACHHER:
            return False
        return not self.tod or self.tod[:len(datum)] >= datum[:len(self.tod)]


    def kann_sein(self, getauft):
        """Kann diese Person ohne Taufe die getaufte sein? (Geburtsjahr möglich, Tod nicht widersprüchlich)"""
        if self is getauft:
            return True
        g = self.geburt()
        return not self.taufe and bool(g) and g[0] <= jahr(getauft.taufe) <= g[1] \
            and not (self.tod and getauft.tod and self.tod != getauft.tod)


def personen_laden(lies, hor, vornamen, schluessel, auswaertig):
    personen = {z["PID"]: Person(z) for z in auswaertig(lies(hor / "ofb_personen.csv"))}
    familien = {z["FID"]: z for z in auswaertig(lies(hor / "ofb_familien.csv"))}
    taufen = {z["ID"]: z for z in lies(hor / "taufen.csv")}
    heiraten = {z["ID"]: z for d in ("heiraten.csv", "standesamt_heiraten.csv") for z in lies(hor / d)}
    tode = {z["ID"]: z for d in ("sterbefaelle.csv", "standesamt_sterbefaelle.csv") for z in lies(hor / d)}
    kind_pid = {}
    for z in lies(hor / "pid_register.csv"):
        art, eintrag, rolle = (z["Erwaehnung"].split(":") + ["", ""])[:3]
        p = personen.get(z["PID"])
        if not p:
            continue
        q, felder = None, ()
        if art == "T" and eintrag in taufen:
            q = taufen[eintrag]
            felder = {"K": ("Kind_Vorname", "Vater_Nachname"), "V": ("Vater_Vorname", "Vater_Nachname"),
                      "M": ("Mutter_Vorname", "Mutter_Nachname")}.get(rolle)
            if rolle == "K":
                kind_pid[eintrag] = p.pid
            elif jahr(q["Datum_ISO"]):
                p.jahre.append(jahr(q["Datum_ISO"]))
        elif art == "H" and eintrag in heiraten:
            q = heiraten[eintrag]
            felder = {"B": ("Br_VN", "Br_NN"), "F": ("Braut_VN", "Braut_NN")}.get(rolle)
        elif art == "S" and eintrag in tode:
            q, felder = tode[eintrag], ("VN", "NN")
        if q and felder:
            p.vornamen.add(q.get(felder[0]) or "")
            p.familie.add(q.get(felder[1]) or "")
    for f in familien.values():   # Ehename der Frau
        if f["Mann"] in personen and f["Frau"] in personen:
            personen[f["Frau"]].familie |= personen[f["Mann"]].familie
    for p in personen.values():
        p.rufnamen = set().union(*(vornamen.rufnamen(v) for v in p.vornamen))
        p.alle_vornamen = set().union(*(vornamen.alle(v) for v in p.vornamen))
        p.schluessel = {schluessel("Horneburg", t) for n in p.familie for t in familiennamen(n)}
    return personen, familien, taufen, kind_pid


def verwandte(personen, familien):
    """Liefert eine Funktion: nahe Verwandtschaft des Paten zum Kind nach den OFB-Familien, sonst ''."""
    kinder = {f: [k for k in re.split(r"[,\s]+", z["Kinder"]) if k in personen] for f, z in familien.items()}

    def eltern(pid):
        f = familien.get(personen[pid].eltern_fam) if pid in personen else None
        return [p for p in (f["Mann"], f["Frau"]) if p in personen] if f else []

    def geschwister(pid):
        return {k for e in eltern(pid) for f in personen[e].ehen for k in kinder.get(f, [])} - {pid}

    def partner(pid):
        return {p for f in personen[pid].ehen if f in familien for p in (familien[f]["Mann"], familien[f]["Frau"])
                if p in personen} - {pid}

    def grad(kind, pate):
        w = personen[pate].geschlecht == "w"
        el = eltern(kind)
        if pate in geschwister(kind):
            return "Schwester" if w else "Bruder"
        for e in el:
            seite = "väterlicherseits" if personen[e].geschlecht == "m" else "mütterlicherseits"
            if pate in eltern(e):
                return ("Großmutter " if w else "Großvater ") + seite
            onkel = geschwister(e)
            if pate in onkel:
                return ("Tante " if w else "Onkel ") + seite
            if any(pate in partner(o) for o in onkel):
                return ("angeheiratete Tante " if w else "angeheirateter Onkel ") + seite
        return ""
    return eltern, grad


def paten_zuordnen(text, kind, datum, eltern, nach_name, vornamen, schluessel, grad):
    """Sucht den Paten im OFB. Rückgabe (Person, Art, Verwandtschaft, weitere Kandidaten) oder (None, '', '', Kandidaten)."""
    vn, nn = name_teilen(text, vornamen)
    ruf, kurz, alle = vornamen.rufnamen(vn), vornamen.moegliche(vn), vornamen.alle(vn)
    if not (ruf or kurz) or not nn:
        return None, "", "", []
    kandidaten = list({p.pid: p for t in nn for p in nach_name.get(schluessel("Horneburg", t), [])
                       if p.pid != kind and p.pid not in eltern and p.rufnamen & (ruf | kurz) and p.kann_pate_sein(datum)}.values())
    voll = [p for p in kandidaten if ruf and ruf <= p.rufnamen]
    auswahl = voll or kandidaten
    nah = [p for p in auswahl if grad(kind, p.pid)]
    getauft = [p for p in auswahl if p.taufe]
    klar = "?" not in text and bool(voll)
    if len(auswahl) == 1:
        p = auswahl[0]
        if nah:
            art = "gestuetzt" if klar else "vorschlag"
        elif voll and len(alle) > 1 and alle <= p.alle_vornamen:
            art = "gestuetzt" if klar else "vorschlag"
        elif len(alle) == 1:
            art = "vorschlag"
        else:
            return None, "", "", kandidaten      # Doppelname passt nur teilweise: nicht besser als Zufall
    elif len(nah) == 1:
        p, art = nah[0], "vorschlag"
    elif voll and len(alle) > 1 and len(getauft) == 1 and alle <= getauft[0].alle_vornamen \
            and all(q.kann_sein(getauft[0]) for q in auswahl):
        p, art = getauft[0], "vorschlag"
    else:
        return None, "", "", kandidaten
    return p, art, grad(kind, p.pid), [q for q in auswahl if q is not p]


def berechnen(lies, hor, formen, schluessel, versatz=0):
    """versatz verschiebt die Patendaten um Jahre: Gegenprobe, wie viele Zuordnungen durch Zufall entstehen."""
    roh = lies(hor / "taufen.csv")
    worte = [t.strip(".,;?") for z in roh for t in z["Kind_Vorname"].split() if len(t.strip(".,;?")) > 2]
    vornamen = Vornamen(formen, lies(hor / "vornamen_kurzformen.csv"), worte)
    ohne_auswaertige = lambda zeilen: [z for z in zeilen if z.get("Auswaertig") != "J"]
    personen, familien, taufen, kind_pid = personen_laden(lies, hor, vornamen, schluessel, ohne_auswaertige)
    eltern, grad = verwandte(personen, familien)
    nach_name = defaultdict(list)
    for p in personen.values():
        for k in p.schluessel:
            nach_name[k].append(p)
    doppelt = {z["ID_verworfen"] for z in lies(hor / "doppelt.csv")}

    linien = []       # je Taufe und weitergegebenem Rufnamen höchstens eine Linie
    zahlen = Counter()
    for tid, z in taufen.items():
        kind = kind_pid.get(tid)
        if tid in doppelt or not kind or not jahr(z["Datum_ISO"]):
            continue
        namen = vornamen.rufnamen(z["Kind_Vorname"])
        paten = [z[f] for f in ("Pate1", "Pate2", "Pate3") if z[f].strip(" ?")]
        if not namen or not paten:
            continue
        zahlen["taufen"] += 1
        vertretung = bool(VERTRETUNG.search(z["Bemerkung"]) or any(re.search(r"\bfür\b", t) or VERTRETUNG.search(t) for t in paten))
        gefunden = {}
        datum = str(jahr(z["Datum_ISO"]) + versatz) + z["Datum_ISO"][4:]
        for text in paten:
            vn, _ = name_teilen(text, vornamen)
            gemeinsam = namen & (vornamen.rufnamen(vn) | vornamen.moegliche(vn))
            if not gemeinsam:
                continue
            p, art, grund, weitere = paten_zuordnen(text, kind, datum, eltern(kind), nach_name, vornamen, schluessel, grad)
            if vertretung or p and not gemeinsam & p.rufnamen:
                p, art, grund, weitere = None, "", "", []
            for n in sorted(gemeinsam):
                neu = dict(name=n, kind=kind, taufe=tid, text=text, pate=p.pid if p else "", art=art if p else "", verwandt=grund, weitere=[q.pid for q in weitere])
                alt = gefunden.get(n)
                rang = lambda x: ("", "vorschlag", "gestuetzt").index(x["art"])
                if not alt or rang(neu) > rang(alt):
                    gefunden[n] = neu
        zahlen["mit_patenname"] += bool(gefunden)
        zahlen["vertretung"] += bool(gefunden) and vertretung
        zahlen["verknuepft"] += any(g["pate"] for g in gefunden.values())
        linien += gefunden.values()
    return linien, personen, taufen, zahlen, vornamen.rufnamen


def gegenprobe(lies, hor, formen, schluessel):
    """Anteil der Taufen mit Patennamen, denen ein Pate zugeordnet wird: mit richtigen und mit um 100 Jahre
    verschobenen Daten. Verglichen werden jeweils dieselben Taufen, deren verschobenes Jahr noch im Zeitraum der Bücher liegt."""
    zeilen = []
    for versatz, von, bis in ((-100, 1780, 1890), (100, 1680, 1790)):
        zeile = {"von": von, "bis": bis}
        for spalte, v in (("echt", 0), ("zufall", versatz)):
            linien, _, taufen, *_ = berechnen(lies, hor, formen, schluessel, v)
            linien = [x for x in linien if von <= jahr(taufen[x["taufe"]]["Datum_ISO"]) <= bis]
            alle = len({x["taufe"] for x in linien})
            zeile[spalte] = {a: round(100 * len({x["taufe"] for x in linien if x["art"] == a}) / alle, 1)
                             for a in ("gestuetzt", "vorschlag")}
        zeilen.append(zeile)
    return zeilen


def datensatz(lies, hor, formen, schluessel):
    """Daten für die Website: Personen, Linien (Pate -> Kind) und Taufen, deren Namenspate nicht zugeordnet ist."""
    linien, personen, taufen, zahlen, rufnamen = berechnen(lies, hor, formen, schluessel)
    verknuepft = [x for x in linien if x["pate"]]
    erste = {}      # erstes belegtes Jahr als Pate
    for x in verknuepft:
        j = jahr(taufen[x["taufe"]]["Datum_ISO"])
        erste[x["pate"]] = min(j, erste.get(x["pate"], j))
    gebraucht = {x[f] for x in verknuepft for f in ("pate", "kind")} | {q for x in verknuepft for q in x["weitere"]}
    beteiligt = {(x["name"], x[f]) for x in verknuepft for f in ("pate", "kind")}

    def person(p):
        t = jahr(p.taufe)
        # Ohne Taufe steht die Person beim ersten Beleg (Heirat, Kind oder Patenschaft), nicht bei einer geschätzten Geburt.
        return {"name": p.name, "familie": p.familienname, "jahr": t or min([*p.jahre, *([erste[p.pid]] if p.pid in erste else [])]),
                "taufe": p.taufe, "tod": p.tod, "frau": p.geschlecht == "w"}

    def linie(x):
        z = taufen[x["taufe"]]
        return {"name": x["name"], "kind": x["kind"], "pate": x["pate"], "art": x["art"], "verwandt": x["verwandt"],
                "weitere": x["weitere"], "text": x["text"], "taufe": x["taufe"], "datum": z["Datum_ISO"], "link": z["Link"]}

    def anders_genannt(name, p):
        """Vorname aus einem anderen Eintrag, wenn der Rufname im Anzeigenamen der Person fehlt."""
        if name in rufnamen(p.anzeige_vorname):
            return ""
        return next((v for v in sorted(p.vornamen) if name in rufnamen(v)), "")
    auch = {}
    for name, pid in sorted(beteiligt):
        if v := anders_genannt(name, personen[pid]):
            auch.setdefault(name, {})[pid] = v
    return {
        "zahlen": dict(zahlen), "gegenprobe": gegenprobe(lies, hor, formen, schluessel),
        "personen": {i: person(personen[i]) for i in sorted(gebraucht)},
        "linien": [linie(x) for x in verknuepft],
        "auch": auch,      # Rufname -> Person -> Vorname in einem anderen Eintrag
        # Herkunft des Namens bei den ältesten Gliedern: Pate steht im Taufeintrag, ist aber nicht zugeordnet
        "offen": [linie(x) for x in linien if not x["pate"] and (x["name"], x["kind"]) in beteiligt],
        "ohne_zuordnung": dict(Counter(x["name"] for x in linien if not x["pate"])),
    }


if __name__ == "__main__":
    import bauen
    for z in gegenprobe(bauen.lies, bauen.HOR, bauen.vornamen_formen(), bauen.Namen().schluessel):
        print(z)
