"""Generationen und einseitige A0-Tafeln aus dem veröffentlichten Familiennetz.

Interne Schlüssel sind die Knotenindizes im Netz. Familien ohne Eltern im
Ausschnitt erhalten eine eigene Zeile, nie eine erfundene Elternperson.
"""
from collections import defaultdict
from datetime import date
from itertools import permutations
import math
from pathlib import Path
import string

import numpy as np
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import lil_matrix


def generationen(bloecke, verbindungen):
    """Partner bleiben zusammen. Entlang jeder Eltern-Kind-Kante mindestens
    eine Stufe, bei unterschiedlich langen Abstammungswegen so wenig
    zusätzliche Stufen wie möglich (Differenzbedingungen mit ganzzahliger Lösung).
    """
    stufe = dict.fromkeys(bloecke, 0)
    if not verbindungen:
        return stufe
    # In einem Baum genügt die eindeutige relative Generation.
    nachbarn = defaultdict(list)
    for a, b in verbindungen:
        nachbarn[a].append((b, 1))
        nachbarn[b].append((a, -1))
    offen = set(bloecke)
    for start in bloecke:
        if start not in offen:
            continue
        folge = [start]
        offen.remove(start)
        for a in folge:
            for b, schritt in nachbarn[a]:
                if b in offen:
                    offen.remove(b)
                    stufe[b] = stufe[a] + schritt
                    folge.append(b)
        tiefste = min(stufe[i] for i in folge)
        for i in folge:
            stufe[i] -= tiefste
    if all(stufe[b] == stufe[a] + 1 for a, b in verbindungen):
        return stufe

    nr = {a: i for i, a in enumerate(bloecke)}
    n = len(nr)
    m = lil_matrix((len(verbindungen) + n, n + 1))
    for j, (a, b) in enumerate(verbindungen):
        m[j, nr[a]] += 1
        m[j, nr[b]] -= 1
    # Zuerst Sprünge minimieren, bei Gleichstand die Gesamtbreite.
    kosten = -np.asarray(m.sum(axis=0)).ravel() * (n + 1)
    kosten[n] = 1
    for i in range(n):
        m[len(verbindungen) + i, i] = 1
        m[len(verbindungen) + i, n] = -1
    loesung = linprog(kosten, A_ub=m.tocsr(), b_ub=np.r_[-np.ones(len(verbindungen)), np.zeros(n)])
    if not loesung.success:
        raise ValueError("Keine eindeutige Generationenfolge möglich. Eltern- und Partnerzuordnungen prüfen.")
    stufe = {i: round(loesung.x[j]) for i, j in nr.items()}
    if len(nr) > 200:
        return ausgleichen(bloecke, verbindungen, stufe)
    return stufe


def ausgleichen(bloecke, verbindungen, stufe):
    """Bei dicht besetzten Tafeln unter gleich kurzen Lösungen die mit
    der kleinsten Maximalbelegung wählen. Reine Kindblöcke folgen den Eltern.
    """
    breite = max(stufe.values()) + 1
    # Negative Schlüssel bezeichnen ausschließlich Geschwister ohne eigene Familie.
    eltern = dict.fromkeys(a for a in bloecke if a >= 0)
    start = {a: i * breite for i, a in enumerate(eltern)}
    kinder = {b: a for a, b in verbindungen if b not in eltern}
    paare = [(a, b) for a, b in verbindungen if b in eltern]
    n = len(start) * breite
    m = lil_matrix((len(start) + len(paare)*breite + breite, n+1))
    kosten = np.zeros(n+1)
    kosten[-1] = 1
    for j, i in enumerate(start.values()):
        m[j, i:i+breite] = 1
    # Für jede Trennstelle t liegt entweder a vor t oder b nach t.
    j = len(start)
    gewicht = sum(map(len, bloecke.values())) + 1
    for a, b in paare:
        u, v = start[a], start[b]
        for t in range(breite):
            m[j, u+t:u+breite] = 1
            m[j, v:v+t+1] = 1
            kosten[u+t] -= t * gewicht
            kosten[v+t] += t * gewicht
            j += 1
    grenzen = np.r_[np.ones(n), np.inf]
    for a, zeilen in bloecke.items():
        i = start[kinder.get(a, a)]
        for t in range(breite):
            ziel = t + int(a in kinder)
            if ziel == breite:
                # Kein Kind hinter der letzten Spalte.
                grenzen[i+t] = 0
            else:
                m[j+ziel, i+t] += len(zeilen)
    m[j:, -1] = -1
    unten = np.r_[np.ones(len(start)), np.full(j+breite-len(start), -np.inf)]
    oben = np.r_[np.ones(j), np.zeros(breite)]
    ergebnis = milp(kosten, integrality=np.ones(n+1), bounds=Bounds(0, grenzen),
                    constraints=LinearConstraint(m.tocsr(), unten, oben), options={"time_limit": 10})
    if not ergebnis.success:
        return stufe
    for a, i in start.items():
        stufe[a] = int(ergebnis.x[i:i+breite].argmax())
    return stufe


def reihenfolge(spalten, kanten):
    """Nahe Verwandte in benachbarten Zeilen anordnen. Eine spektrale
    Startreihenfolge vermeidet weit auseinandergerissene Familienzweige.
    Anschließend von beiden Seiten nach den Nachbarpositionen sortieren.
    """
    nr = {a: i for i, a in enumerate(sum(spalten, []))}
    nachbarn = defaultdict(list)
    matrix = np.zeros((len(nr), len(nr)))
    for a, b in kanten:
        nachbarn[a].append(b)
        nachbarn[b].append(a)
        i, j = nr[a], nr[b]
        matrix[i, i] += 1
        matrix[j, j] += 1
        matrix[i, j] -= 1
        matrix[j, i] -= 1
    if len(nr) < 3:
        return
    achse = np.linalg.eigh(matrix)[1][:, 1]
    if achse[np.argmax(abs(achse))] < 0:
        achse = -achse
    pos = {a: achse[i] for a, i in nr.items()}
    for spalte in spalten:
        spalte.sort(key=pos.get)
        for j, a in enumerate(spalte):
            pos[a] = (j + .5) / len(spalte)
    for lauf in range(16):
        for spalte in spalten[::1 if lauf % 2 else -1]:
            def mitte(a):
                werte = [pos[i] for i in nachbarn[a]]
                return (sum(werte) + pos[a] * .35) / (len(werte) + .35)
            spalte.sort(key=mitte)
            for j, a in enumerate(spalte):
                pos[a] = (j + .5) / len(spalte)


def zeilenpositionen(spalten, zeilen, verbindungen, hoehe, abstand):
    """Freiraum so verteilen, dass Kinder auf Höhe der Eltern stehen können.
    Variable ist die Oberkante eines Partner- oder Geschwisterblocks.
    """
    punkte = sum(spalten, [])
    nr = {i: j for j, i in enumerate(punkte)}
    n = len(nr)
    umfang = {i: len(zeilen[i]) * abstand for i in punkte}
    platz = [sum(umfang[i] + abstand * .22 for i in sp) for sp in spalten]
    grenzen = [(0, hoehe - umfang[i]) for i in punkte]
    if len(verbindungen) < 2:
        return {i: (hoehe - platz[t]) / 2 + sum(umfang[j] + abstand * .22 for j in sp[:q])
                for t, sp in enumerate(spalten) for q, i in enumerate(sp)}
    # Abstand zwischen aufeinanderfolgenden Blöcken und Betrag der
    # Differenz zwischen verbundenen Zeilen als lineare Nebenbedingungen.
    m = lil_matrix((n + 2 * len(verbindungen), n + len(verbindungen)))
    rechts = np.zeros(m.shape[0])
    for sp in spalten:
        for i, j in zip(sp, sp[1:]):
            m[nr[i], nr[i]] = 1
            m[nr[i], nr[j]] = -1
            rechts[nr[i]] = -umfang[i] - .22 * abstand
    for q, (a, b, delta) in enumerate(verbindungen):
        for k, faktor in enumerate((1, -1)):
            j = n + 2*q + k
            m[j, nr[a]] = faktor
            m[j, nr[b]] = -faktor
            m[j, n+q] = -1
            rechts[j] = faktor * delta * abstand
    ergebnis = linprog(np.r_[np.zeros(n), np.ones(len(verbindungen))], A_ub=m.tocsr(), b_ub=rechts,
                       bounds=grenzen + [(0, None)] * len(verbindungen))
    if not ergebnis.success:
        raise ValueError("Die Generationen passen nicht auf die Tafel.")
    y = ergebnis.x[:n]
    rand = (hoehe - max(y[nr[i]] + umfang[i] for i in punkte) - y.min()) / 2
    return {i: y[j] + rand for i, j in nr.items()}


class Stammbaum:
    def __init__(self, knoten, mitglieder, kanten):
        self.personen = [i for i in mitglieder if not knoten[i][4]]
        self.familien = [i for i in mitglieder if knoten[i][4]]
        self.eltern = defaultdict(list)
        self.kinder = defaultdict(list)
        self.herkunft = {}
        self.partner = defaultdict(list)
        for a, b in kanten:
            if knoten[a][4]:
                self.kinder[a].append(b)
                if b in self.herkunft:
                    raise ValueError(f"Mehrere Elternfamilien für {knoten[b][0]}")
                self.herkunft[b] = a
            else:
                self.eltern[b].append(a)
                self.partner[a].append(b)
        self._anordnen()

    def _anordnen(self):
        # Alle Familien mit gemeinsamen Partnern bilden genau einen Block.
        block = {}
        ehen = {}
        zeilen = {}
        for f in self.familien:
            if f in block:
                continue
            block[f] = f
            ehen[f] = [f]
            personen = []
            for familie in ehen[f]:
                for i in self.eltern[familie]:
                    if i in block:
                        continue
                    block[i] = f
                    personen.append(i)
                    for andere in self.partner[i]:
                        if andere not in block:
                            block[andere] = f
                            ehen[f].append(andere)
            zeilen[f] = personen or [f]

        # Geschwister ohne eigene Familie zusammenhalten, einzelne Personen
        # (z. B. aus der Suche) bleiben auch ohne Kanten erreichbar.
        for i in self.personen:
            if i not in block:
                f = self.herkunft.get(i)
                block[i] = -1-f if f is not None else i
                zeilen.setdefault(block[i], []).append(i)
        kanten = [(block[f], block[i]) for i, f in self.herkunft.items()]
        stufe = generationen(zeilen, kanten)
        # Reine Kindblöcke sind frei verschiebbar.
        for i, f in self.herkunft.items():
            if not self.partner[i]:
                stufe[block[i]] = stufe[block[f]] + 1
        spalten = [[] for _ in range(max(stufe.values()) + 1)]
        for a, t in stufe.items():
            spalten[t].append(a)
        reihenfolge(spalten, list(dict.fromkeys(kanten)))
        rang = {i: j for sp in spalten for j, i in enumerate(sp)}
        for a, familien in ehen.items():
            # Bei Mehrfachehen möglichst nebeneinander, sonst die Reihenfolge
            # der Elternfamilien einhalten. Keine Person duplizieren.
            def kosten(folge):
                abstand = sum(abs(folge.index(u)-folge.index(v))-1
                              for f in familien if len(self.eltern[f]) == 2 for u, v in [self.eltern[f]])
                vorher = [rang[block[self.herkunft[i]]] for i in folge if i in self.herkunft]
                return (abstand, sum(i > j for n, i in enumerate(vorher) for j in vorher[n+1:]))
            if 1 < len(zeilen[a]) <= 6:
                zeilen[a] = list(min(permutations(zeilen[a]), key=kosten))

        self.spalten = spalten
        self.zeilen = zeilen
        self.block = block
        self.ehen = ehen
        self.stufe = {i: stufe[a] for i, a in block.items()}
        self.spruenge = [(f, i) for i, f in self.herkunft.items() if self.stufe[i] > self.stufe[f]+1]
        self._anschluesse()

    def _anschluesse(self):
        """Eine durchgehende Leitung je langer Kante reservieren."""
        self.durchgang = {}
        for f, i in self.spruenge:
            for t in range(self.stufe[f]+1, self.stufe[i]):
                sp = self.spalten[t]
                a = self.block[i]
                ziel = self.spalten[self.stufe[i]]
                pos = round((ziel.index(a)+.5) * len(sp) / len(ziel))
                schluessel = (f, i, t)
                sp.insert(pos, schluessel)
                self.zeilen[schluessel] = [schluessel]
                self.durchgang[schluessel] = t
                self.stufe[schluessel] = t
        self.breite = max(sum(len(self.zeilen[i]) + .22 for i in sp) for sp in self.spalten)
        self.wege = defaultdict(list)
        for i, f in self.herkunft.items():
            start = f
            for t in range(self.stufe[f]+1, self.stufe[i]):
                ziel = (f, i, t)
                self.wege[start].append(ziel)
                start = ziel
            self.wege[start].append(i)

    def verteilen(self, hoehe, schritt):
        pos = {i: j+.5 for zeile in self.zeilen.values() for j, i in enumerate(zeile)}
        for a, familien in self.ehen.items():
            def mitte(f):
                p = self.eltern[f] or [a]
                return sum(pos[i] for i in p) / len(p)
            familien.sort(key=mitte)
            for j, f in enumerate(familien):
                anzahl = len(self.zeilen[a])
                pos[f] = anzahl/2 + (j - (len(familien)-1)/2) * min(1, anzahl/len(familien))
        # Bei mehreren Partnerschaften die Kinder desselben Elternteils
        # nach der Lage ihrer jeweiligen Verbindung ordnen.
        for sp in self.spalten[1:]:
            plaetze = defaultdict(list)
            for j, a in enumerate(sp):
                herkunft = {self.herkunft[i] for i in self.zeilen[a] if i in self.herkunft}
                if len(herkunft) == 1:
                    f = next(iter(herkunft))
                    plaetze[self.block[f]].append((j, pos[f], a))
            for gruppe in plaetze.values():
                for (j, _, _), (_, _, a) in zip(gruppe, sorted(gruppe, key=lambda e: e[1])):
                    sp[j] = a
        verbindungen = [(self.block.get(f, f), self.block.get(i, i), pos[i]-pos[f])
                        for f, kinder in self.wege.items() for i in kinder]
        anfang = zeilenpositionen(self.spalten, self.zeilen, verbindungen, hoehe, schritt)
        self.y = {i: anfang[self.block.get(i, i)] + wert * schritt for i, wert in pos.items()}
        self.nummer = {}
        for t, sp in enumerate(self.spalten):
            folge = [f for a in sp for f in self.ehen.get(a, [])]
            for j, f in enumerate(folge, 1):
                self.nummer[f] = string.ascii_uppercase[t] + f"{j:02d}"


TANNE = "#17443C"
TINTE = "#19332F"
GOLD = "#AD844B"
PAPIER = "#FFFEFA"
ROT = "#8B4027"
FARBEN = ["#206559", "#914128", "#384F83", "#753F68", "#346174", "#775020"]
SERIF = "Times-Roman"
FETT = "Times-Bold"
SANS = "Helvetica"


def schrift(text, stil):
    # Die PDF-Standardschriften sind sehr kompakt. Für Namen wie Č… oder Ł…
    # bei Bedarf die mit ReportLab gelieferte Unicode-Schrift einbetten.
    try:
        text.encode("cp1252")
        return stil
    except UnicodeEncodeError:
        name = "VeraBd" if stil == FETT else "Vera"
        if name not in pdfmetrics.getRegisteredFontNames():
            pfad = Path(reportlab.__file__).parent / "fonts" / (name + ".ttf")
            pdfmetrics.registerFont(TTFont(name, str(pfad)))
        if any(ord(c) not in pdfmetrics.getFont(name).face.charWidths for c in text):
            raise ValueError(f"Fehlendes Schriftzeichen in {text!r}")
        return name


def jahr(wert):
    return wert[:4] if wert and wert[:4].isdigit() else ""


def leitungen(baum, spalte, schritt):
    """Überlappende Geschwisterlinien bekommen getrennte senkrechte Bahnen.
    Die Ausgänge dürfen in der Höhe leicht ausweichen, damit sie an fremden
    Kinderlinien vorbeilaufen und keine scheinbaren Verbindungen entstehen.
    """
    stuecke = {}
    ziele = [(baum.y[i], f) for f, kinder in baum.wege.items() for i in kinder
             if baum.stufe[i] == spalte+1]
    for f in dict.fromkeys(f for _, f in ziele):
        y = baum.y[f]
        for versatz in (0, .13, -.13, .26, -.26):
            start = y + versatz * schritt
            if all(g == f or abs(start-yy) > schritt*.21 for yy, g in ziele):
                break
        punkte = [start] + [baum.y[i] for i in baum.wege[f]]
        stuecke[f] = (min(punkte), max(punkte), start)

    ende = []
    bahnen = {}
    for f, (oben, unten, _) in sorted(stuecke.items(), key=lambda p: p[1]):
        spur = next((i for i, y in enumerate(ende) if y + schritt*.35 < oben), len(ende))
        if spur == len(ende):
            ende.append(unten)
        ende[spur] = unten
        bahnen[f] = spur
    for f, spur in bahnen.items():
        yield f, (spur+.5)/len(ende), stuecke[f]


class Tafel:
    """Alle Maße in Millimetern ab der linken oberen Blattecke."""

    def __init__(self, baum, personen, daten):
        self.b = baum
        self.k = daten["knoten"]
        self.personen = {i: personen[self.k[i][0]] for i in baum.personen}
        self.ehe = daten["heiraten"]
        self.w, self.h = (841, 1189) if baum.breite > 175 else (1189, 841)
        self.oben = 88
        self.hoehe = self.h - self.oben - 40
        self.links = self.w * .116
        n = len(baum.spalten)
        self.spalte = min(390, (self.w-self.links-18)/n)
        self.x0 = self.links + (self.w-self.links-18-self.spalte*n)/2
        self.schritt = min(self.spalte*.105, (self.hoehe-2)/baum.breite, 44)
        baum.verteilen(self.hoehe, self.schritt)
        self.y = {i: y+self.oben for i, y in baum.y.items()}
        self.farben = {f: FARBEN[j % len(FARBEN)] for j, f in enumerate(baum.nummer)}
        self.einheit = min(self.schritt, self.spalte*.054)

    def x(self, t):
        return self.x0 + t*self.spalte

    def text(self, x, y, text, groesse, platz, stil=SERIF, farbe=TINTE, links=False):
        if not text:
            return
        c = self.c
        font = schrift(text, stil)
        breite = pdfmetrics.stringWidth(text, font, groesse)
        c.saveState()
        c.setFillColor(HexColor(farbe))
        c.setFont(font, groesse)
        c.translate(x, self.h-y)
        c.scale(min(1, platz/max(breite, .01)), 1)
        if links:
            c.drawString(0, 0, text)
        else:
            c.drawCentredString(0, 0, text)
        c.restoreState()

    def linie(self, x, y, x2, y2, farbe=GOLD, dicke=.3):
        self.c.setStrokeColor(HexColor(farbe))
        self.c.setLineWidth(dicke)
        self.c.line(x, self.h-y, x2, self.h-y2)

    def feld(self, x, y, w, h, farbe, rand=None):
        self.c.setFillColor(HexColor(farbe))
        if rand:
            self.c.setLineWidth(.18)
            self.c.setStrokeColor(HexColor(rand))
        self.c.rect(x, self.h-y-h, w, h, fill=1, stroke=int(bool(rand)))

    def ziel(self, name, x, y):
        self.c.bookmarkPage(name, fit="XYZ", top=(self.h-y+14)*mm, left=(x-6)*mm,
                            zoom=min(2.4, 225/self.spalte))

    def link(self, name, x, y, w, h):
        self.c.linkRect("", name, (x, self.h-y-h, x+w, self.h-y), relative=1, thickness=0)

    def kopf(self, ort, gruppe):
        w, h = self.w, self.h
        titel = {"Kreis": "Stammbaum Kreis Recklinghausen",
                 "HorneburgPlus": "Horneburg mit Nachbarorten"}.get(ort, f"Ortsstammbaum {ort}")
        art = "Teilgruppe" if gruppe["art"] == "t" else "Gruppe"
        namen = " / ".join(gruppe["namen"]) or "ohne Familiennamen"
        bezeichnung = f"{art} {gruppe['nr']}   ·   {namen}"
        self.c.setTitle(titel + " – " + bezeichnung)
        self.c.setAuthor("Ortsfamilienbücher im Kreis Recklinghausen")
        for rand in (7, 8.5):
            self.feld(rand, rand, w-2*rand, h-2*rand, PAPIER, GOLD)
        self.text(w/2, 20, "K R E I S   R E C K L I N G H A U S E N", 3.8, w*.4, SANS, ROT)
        self.text(w/2, 39, titel, 17, w*.49, FETT, TANNE)
        self.text(w/2, 50, bezeichnung, 6.4, w*.54, SERIF, TANNE)
        for x, ids, singular, plural in [(w*.125, self.b.personen, "Person", "Personen"),
                                        (w*.875, self.b.familien, "Familie", "Familien")]:
            aus = sum(bool(self.k[i][8]) for i in ids)
            wert = len(ids) - aus
            titel = singular if wert == 1 else plural
            self.text(x, 32, f"{wert:,}".replace(",", "."), 12, 72, FETT, TANNE)
            self.text(x, 41, titel, 4.7, 78, SANS, ROT)
            if aus:
                self.text(x, 48, f"zuzüglich {aus} auswärtige", 3.8, 78, SERIF, TANNE)
        self.linie(15, 56, w-15, 56)
        self.linie(15, h-34, w-15, h-34)
        info = "Nur Personen und Beziehungen innerhalb der Teilgruppe." if art == "Teilgruppe" else "Alle Personen der ausgewählten Gruppe."
        if ort in ("Ahsen", "Oer", "Kreis", "HorneburgPlus"):
            info += " Viele Zuordnungen beruhen auf einem rechnerischen Vergleich von Taufen und Heiraten."
        self.text(16, h-24, info, 4.1, w*.63, SERIF, TINTE, True)
        quelle = ("Ortsfamilienbücher im Kreis Recklinghausen" if ort in ("Kreis", "HorneburgPlus")
                  else "Ortsfamilienbuch " + ort)
        self.text(16, h-16, "Quelle   ·   " + quelle + "   ·   Kirchenbücher" +
                  (" und Standesamt Waltrop" if ort in ("Horneburg", "Kreis", "HorneburgPlus") else ""),
                  3.6, w*.6, SANS, TANNE, True)
        self.text(w*.83, h-20, f"Jörg Behler   ·   Stand {date.today():%d.%m.%Y}   ·   CC0 1.0", 4, w*.28, SANS, TANNE)

    def register(self):
        breite = self.links-27
        self.text(14, 69, "Lesehilfe", 6.2, breite, FETT, TANNE, True)
        hinweise = [
            "Von links nach rechts folgen die Generationen.",
            "Grün hinterlegt sind die Eltern und Partner.",
            "Die farbige Kennung steht bei den Eltern",
            "und vor jedem Kind derselben Familie.",
            "Daneben steht das Heiratsjahr, falls bekannt.",
            "Nur Punkte verbinden kreuzende Linien.",
            "Die Linien können Spalten überspringen.",
            "° und Unterstriche markieren Auswärtige.",
            "Leere Jahresfelder bleiben offen.",
        ]
        for j, s in enumerate(hinweise):
            self.text(14, 77+5*j, s, 3.55, breite, SERIF, TINTE, True)
        self.linie(14, 123, self.links-13, 123)
        self.text(14, 133, "Familiennamen", 6.1, breite, FETT, TANNE, True)
        self.text(14, 141, "B4 bedeutet Spalte B, Abschnitt 4.", 3.6, breite, SERIF, TINTE, True)
        self.text(14, 147, "Im PDF sind die Fundstellen anklickbar.", 3.6, breite, SERIF, TINTE, True)
        namen = defaultdict(dict)
        for i, p in self.personen.items():
            t = self.b.stufe[i]
            abschnitt = 1 + int((self.y[i]-self.oben)*10/self.hoehe)
            if p["Familienname"]:
                namen[p["Familienname"]].setdefault((t, abschnitt), i)
        spalten = 2 if len(namen) > 160 else 1
        zeilen = []
        for name in sorted(namen, key=str.casefold):
            funde = sorted(namen[name].items())
            for j in range(0, len(funde), 3):
                zeilen.append((name if not j else "", funde[j:j+3]))
        anzahl = max(1, math.ceil(len(zeilen)/spalten))
        dy = min(9, (self.h-197)/anzahl)
        w = breite/spalten
        for j, (name, funde) in enumerate(zeilen):
            x = 14 + (j//anzahl)*w
            y = 154 + (j % anzahl)*dy
            if j % anzahl % 2 == 0:
                self.feld(x, y, w-1, dy, "#F3F0E7")
            self.text(x+.3, y+.74*dy, name, dy*.66, w*.53, SERIF, TINTE, True)
            for q, ((t, nr), i) in enumerate(funde):
                xx = x+w*(.61+q*.14)
                self.text(xx, y+.72*dy, string.ascii_uppercase[t]+str(nr), dy*.58, w*.13, SANS, TANNE)
                self.link(f"p{i}", xx-w*.067, y, w*.134, dy)

    def raster(self):
        w = self.spalte
        for j in range(10):
            dy = self.hoehe/10
            y = self.oben + dy*j
            if j % 2:
                self.feld(self.links-1, y, self.w-self.links-16, dy, "#F4F5EF")
            for x in (self.links-6, self.w-13):
                self.text(x, y+dy/2+1.6, str(j+1), 4.8, 7, FETT, ROT)
        for t in range(len(self.b.spalten)):
            x = self.x(t)
            anz = sum(self.b.stufe[i] == t and not self.k[i][8] for i in self.personen)
            self.feld(x, 60, w*.86, 12, TANNE)
            self.text(x+2, 68.3, f"{string.ascii_uppercase[t]}   ·   {t+1}. Generation", 5.2, w*.53, FETT, PAPIER, True)
            self.text(x+w*.71, 68, f"{anz} Pers.", 3.6, w*.23, SANS, PAPIER)
            for dx, name, maxbreite in [(.29, "Vorname und Familienname", .43), (.587, "Taufe", .068),
                                        (.66, "Tod", .06), (.8, "Familie", .124)]:
                self.text(x+w*dx, 81, name, min(4.5, w*.031), w*maxbreite, SANS, TANNE)

    def kennung(self, x, y, f, faktor=1):
        h = self.einheit * .80 * faktor
        w = self.spalte*.068
        self.feld(x, y-h/2, w, h, self.farben[f])
        self.text(x+w/2, y+h*.28, self.b.nummer[f], h*.82, w*.94, SANS, "#FFFFFF")

    def verbinden(self):
        w, b = self.spalte, self.b
        dicke = min(.78, self.einheit*.105)
        for t in range(len(b.spalten)-1):
            x = self.x(t)
            quer, punkte = [], []
            for a, spur, (oben, unten, start) in leitungen(b, t, self.einheit):
                f = a[0] if isinstance(a, tuple) else a
                farbe = self.farben[f]
                u = x+w*(.868+.132*spur)
                y = self.oben+start
                self.linie(u, self.oben+oben, u, self.oben+unten, farbe, dicke)
                quer.append((x+w*.862, u, y, farbe))
                punkte.append((u, y, farbe))
                for i in b.wege[a]:
                    quer.append((u, x+w, self.y[i], farbe))
                    punkte.append((u, self.y[i], farbe))
            for a, end, y, farbe in quer:
                self.linie(a, y, end, y, PAPIER, dicke*2.35)
                self.linie(a, y, end, y, farbe, dicke)
            for u, y, farbe in punkte:
                self.c.setFillColor(HexColor(farbe))
                self.c.circle(u, self.h-y, dicke, stroke=0, fill=1)
        for a, t in b.durchgang.items():
            f = a[0]
            x, y = self.x(t), self.y[a]
            self.linie(x, y, x+.867*w, y, self.farben[f], dicke)
            self.kennung(x, y, f)
            self.kennung(x+w*.80, y, f)
        for f in b.familien:
            x, y = self.x(b.stufe[f]), self.y[f]
            self.ziel(f"f{f}", x, y)
            for i in b.eltern[f] or [f]:
                partner = sorted(b.partner.get(i, []), key=self.y.get)
                versatz = (partner.index(f)-(len(partner)-1)/2)*.23 if partner else 0
                yy = self.y[i] + versatz*self.schritt
                self.linie(x+w*.695, yy, x+w*.742, y, PAPIER, dicke*2.2)
                self.linie(x+w*.695, yy, x+w*.742, y, self.farben[f], dicke)
            # Mehrere Familien können nur einen bekannten Elternteil haben.
            a = b.block[f]
            faktor = min(1, len(b.zeilen[a])/len(b.ehen[a]))
            self.kennung(x+w*.741, y, f, faktor)
            h = self.einheit*.80*faktor
            self.feld(x+w*.809, y-h/2, w*.059, h, "#EFE7D5")
            self.text(x+w*.838, y+.28*h, jahr(self.ehe.get(self.k[f][0])) or "·", h*.81, w*.056, SANS, ROT)
            if b.kinder[f]:
                i = min(b.kinder[f], key=self.y.get)
                self.link(f"p{i}", x+w*.741, y-h/2, w*.068, h)


    def eintraege(self):
        w, b, dy = self.spalte, self.b, self.schritt
        for t, spalte in enumerate(b.spalten):
            x = self.x(t)
            for a in spalte:
                if a in b.durchgang:
                    continue
                reihe = b.zeilen[a]
                if a in b.ehen:
                    self.feld(x+.071*w, self.y[reihe[0]]-.46*dy, .625*w,
                              (len(reihe)-.08)*dy, "#E4F0EC", TANNE)
                for i in reihe:
                    y = self.y[i]
                    if i not in self.personen:
                        self.text(x+.38*w, y+dy*.2, "Eltern nicht in dieser Auswahl", dy*.6, w*.59)
                        continue
                    self.ziel(f"p{i}", x, y)
                    if i in b.herkunft:
                        f = b.herkunft[i]
                        self.kennung(x, y, f)
                        self.link(f"f{f}", x, y-.4*self.einheit, .068*w, .8*self.einheit)
                    if a not in b.ehen:
                        self.linie(x+.071*w, y+dy*.45, x+.695*w, y+dy*.45, "#C8C5B7", .14)
                    p = self.personen[i]
                    vn, nn = p["Vorname"], p["Familienname"]
                    if not (vn or nn):
                        vn = "?"
                    if self.k[i][8]:
                        vn = "° " + vn
                    if vn and nn:
                        vn += " "
                    size = min(dy*.80, w*.038)
                    font = schrift(vn+nn, SERIF)
                    fett = schrift(vn+nn, FETT)
                    laenge = pdfmetrics.stringWidth(vn, font, size)
                    gesamt = laenge + pdfmetrics.stringWidth(nn, fett, size)
                    taufe, tod = jahr(p["Taufe"]), jahr(p["Tod"])
                    platz = .463 if taufe else .536 if tod else .606
                    self.c.saveState()
                    self.c.translate(x+.079*w, self.h-y-size*.3)
                    self.c.scale(min(1, w*platz/max(.01, gesamt)), 1)
                    self.c.setFillColor(HexColor(TINTE))
                    self.c.setFont(font, size)
                    self.c.drawString(0, 0, vn)
                    self.c.setFont(fett, size)
                    self.c.drawString(laenge, 0, nn)
                    self.c.restoreState()
                    for dx, zeit in [(.587, taufe), (.66, tod)]:
                        self.text(x+dx*w, y+size*.28, zeit, size*.87, w*.060, SANS, TANNE)

    def schreiben(self, pfad, ort, gruppe):
        self.c = Canvas(str(pfad), pagesize=(self.w*mm, self.h*mm), invariant=True)
        self.c.scale(mm, mm)
        self.kopf(ort, gruppe)
        self.raster()
        self.register()
        self.verbinden()
        self.eintraege()
        self.c.showPage()
        self.c.save()


def groesste_gruppen(gruppen):
    """Gemeinsame Rangliste der Gruppen und Teilgruppen eines Ortes."""
    return sorted(gruppen, key=lambda g: (-g["personen"], g["id"] != "g1",
                                          " / ".join(g["namen"]), g["id"]))[:15]


def erzeugen(ziel, ort, daten, personen):
    """Mitglieder und Kanten einmalig aufteilen. Bei Teilgruppen bleiben
    beide Enden jeder gedruckten Verbindung innerhalb der Auswahl.
    """
    knoten = daten["knoten"]
    verzeichnis = ziel / "ortsstammbaeume" / ort.lower()
    verzeichnis.mkdir(parents=True, exist_ok=True)
    auswahl = groesste_gruppen(daten["gruppen"])
    mitglieder = {g["id"]: [] for g in auswahl}
    kanten = {g["id"]: [] for g in auswahl}
    for i, k in enumerate(knoten):
        for gid in (f"g{k[5]}", f"t{k[6]}"):
            if gid in mitglieder:
                mitglieder[gid].append(i)
    for a, b in daten["kanten"]:
        gruppe, teil = f"g{knoten[a][5]}", f"t{knoten[a][6]}"
        if gruppe in kanten:
            kanten[gruppe].append((a, b))
        if teil in kanten and knoten[a][6] == knoten[b][6]:
            kanten[teil].append((a, b))

    katalog = []
    for gruppe in auswahl:
        gid = gruppe["id"]
        baum = Stammbaum(knoten, mitglieder[gid], kanten[gid])
        tafel = Tafel(baum, personen, daten)
        p = list(tafel.personen.values())
        suchnamen = sorted({eintrag["Familienname"] for eintrag in p if eintrag["Familienname"]})
        tafel.schreiben(verzeichnis / (gid + ".pdf"), ort, gruppe)
        titel = " / ".join(gruppe["namen"])
        if len(p) == 1:
            titel = (p[0]["Vorname"] + " " + p[0]["Familienname"]).strip()
        aus = sum(bool(knoten[i][8]) for i in baum.personen)
        katalog.append(dict(id=gid, titel=titel or "Name unbekannt", namen=suchnamen,
                            von=gruppe["von"], bis=gruppe["bis"], personen=len(p)-aus, auswaertig=aus,
                            generationen=len(baum.spalten),
                            hauptgruppe=gruppe.get("in")))
    print(f"{ort}: {len(katalog)} Ortsstammbäume")
    return katalog
