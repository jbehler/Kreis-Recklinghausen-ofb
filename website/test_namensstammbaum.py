"""python -m unittest discover -s website -p "test_namensstammbaum.py" """
import unittest

import bauen
import namensstammbaum as ns


def person(pid, vn, nn, *, taufe="", tod="", heirat="", g="m"):
    p = ns.Person({"PID": pid, "Vorname": vn, "Familienname": nn, "Geschlecht": g, "Taufe": taufe, "Taufe_ID": "", "Tod": tod,
                   "Eltern_Familie": "", "Ehe_Familien": "", "Heiraten": heirat})
    p.rufnamen, p.alle_vornamen = V.rufnamen(vn), V.alle(vn)
    return p


V = ns.Vornamen(bauen.vornamen_formen(), [{"Kurzform": "Dina", "Vollformen": "Bernardina|Leonardina"}],
                "Theodorus Adolphus Adolph Henricus Maria Anna Catharina Bernardina Leonardina Agnes Clara".split())


def zuordnen(text, personen, datum="1750-01-01", verwandt=()):
    schluessel = lambda ort, n: bauen.namensschluessel(n)
    nach_name = {}
    for p in personen:
        for t in ns.familiennamen(p.familienname):
            nach_name.setdefault(schluessel("", t), []).append(p)
    p, art, _, weitere = ns.paten_zuordnen(text, "K", datum, [], nach_name, V, schluessel, lambda k, i: "Onkel" if i in verwandt else "")
    return (p and p.pid), art, [q.pid for q in weitere]


class Namen(unittest.TestCase):
    def test_formen(self):
        self.assertEqual(V.rufnamen("Joes Henr. Adolphus?"), {"Heinrich", "Adolf"})
        self.assertEqual(V.rufnamen("Anna Maria"), set())
        self.assertEqual(V.rufnamen("Diederich"), V.rufnamen("Theodorus"))

    def test_teilen(self):
        self.assertEqual(ns.name_teilen("D. Adolphus Theodorus Wulff", V), ("Adolphus Theodorus", ["Wulff"]))
        self.assertEqual(ns.name_teilen("Agnes Schroder vidua Overbeck", V), ("Agnes", ["Schroder", "Overbeck"]))
        self.assertEqual(ns.name_teilen("Clara Middeldorff genannt Halstrick zu Horneburg", V), ("Clara", ["Middeldorff", "Halstrick"]))
        self.assertEqual(ns.name_teilen("Anna Catharina Dörlemans cond. Besse", V)[1], ["Dörlemans", "Besse"])


    def test_vertretung(self):
        for t in ("Wulff levavit pro Adolpho Planckerman", "Pate2 pro absente Joanne Henrico Möllers", "Pate1 vertreten durch Theodor Möller",
                  "für abwesenden Pate2 hob Wilhelmus Rombeck", "Pate1 nomine Petri Elfert"):
            self.assertTrue(ns.VERTRETUNG.search(t), t)
        for t in ("pro tempore Pastor", "vocatur nomine proprio", "Kreuz beim Namen", "ehelich; Vater Lehrer"):
            self.assertFalse(ns.VERTRETUNG.search(t), t)


class Zuordnung(unittest.TestCase):
    def test_zwei_vornamen_gestuetzt(self):
        self.assertEqual(zuordnen("Theodorus Adolphus Wulff", [person("1", "Theodorus Adolphus", "Wulf", taufe="1720-01-01")]), ("1", "gestuetzt", []))

    def test_ein_vorname_nur_vorschlag(self):
        p = person("1", "Adolphus", "Wulff", taufe="1720-01-01")
        self.assertEqual(zuordnen("Adolphus Wulff", [p])[1], "vorschlag")
        self.assertEqual(zuordnen("Adolphus Wulff", [p], verwandt="1")[1], "gestuetzt")
        self.assertEqual(zuordnen("Adolphus Wulff?", [p], verwandt="1")[1], "vorschlag")

    def test_lebenszeit(self):
        for daten in ({"taufe": "1745-01-01"}, {"taufe": "1660-01-01"}, {"taufe": "1720-01-01", "tod": "1749-12-31"}, {}):
            self.assertEqual(zuordnen("Adolphus Wulff", [person("1", "Adolphus", "Wulff", **daten)])[0], None, daten)

    def test_mehrdeutig_bleibt_offen(self):
        zwei = [person("1", "Adolphus", "Wulff", taufe="1720-01-01"), person("2", "Adolphus", "Wulff", taufe="1722-01-01")]
        self.assertEqual(zuordnen("Adolphus Wulff", zwei), (None, "", ["1", "2"]))

    def test_vermutlich_dieselbe_person(self):
        zwei = [person("1", "Theodorus Adolphus", "Wulff", taufe="1691-01-01"),
                person("2", "Theodorus Adolphus", "Wulff", heirat="1727-01-01 (X)")]
        self.assertEqual(zuordnen("Theodorus Adolphus Wulff", zwei), ("1", "vorschlag", ["2"]))
        zwei[1] = person("2", "Theodorus Adolphus", "Wulff", heirat="1700-01-01 (X)")   # für die Taufe 1691 zu alt
        self.assertIsNone(zuordnen("Theodorus Adolphus Wulff", zwei, "1725-01-01")[0])

    def test_doppelname_teilweise_offen(self):
        self.assertIsNone(zuordnen("Henricus Adolphus Wulff", [person("1", "Adolphus", "Wulff", taufe="1720-01-01")])[0])


class Bestand(unittest.TestCase):
    def test_datensatz(self):
        d = ns.datensatz(bauen.lies, bauen.HOR, bauen.vornamen_formen(), bauen.Namen().schluessel)
        eltern = {(x["name"], x["kind"]): x["pate"] for x in d["linien"]}
        self.assertEqual(len(eltern), len(d["linien"]), "höchstens eine Linie je Name und Kind")
        self.assertNotIn("HOR_KB002_1-012-13", {x["taufe"] for x in d["linien"]}, "Stellvertreter")
        for name, kind in eltern:
            gesehen, i = set(), kind
            while i:
                self.assertNotIn(i, gesehen, "Kreis in der Weitergabe")
                gesehen.add(i)
                i = eltern.get((name, i))
        for x in d["linien"]:
            self.assertLessEqual(d["personen"][x["pate"]]["jahr"], int(x["datum"][:4]))
        for z in d["gegenprobe"]:
            self.assertGreater(z["echt"]["gestuetzt"], 4 * z["zufall"]["gestuetzt"])


if __name__ == "__main__":
    unittest.main()
