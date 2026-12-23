"""Prüfungen mit synthetischen Familiennetzen."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ortsstammbaum import Stammbaum, erzeugen, groesste_gruppen


def knoten(kennung, teil=1, aus=False):
    return [kennung, kennung, 0, 0, kennung.startswith("F"), 1, teil, None, aus]


class TestOrtsstammbaum(unittest.TestCase):
    def test_mehrfachehen(self):
        netz = [knoten(i) for i in ("P1", "P2", "P3", "F1", "F2", "K1", "K2")]
        kanten = [(0, 3), (1, 3), (0, 4), (2, 4), (3, 5), (4, 6)]
        baum = Stammbaum(netz, range(len(netz)), kanten)
        baum.verteilen(100, 8)
        self.assertEqual(baum.herkunft, {5: 3, 6: 4})
        self.assertEqual(baum.partner[0], [3, 4])
        self.assertEqual(len(baum.spalten), 2)
        self.assertNotEqual(baum.nummer[3], baum.nummer[4])
        self.assertEqual(sorted(i for z in baum.zeilen.values() for i in z), [0, 1, 2, 5, 6])
        self.assertEqual(baum.wege, {3: [5], 4: [6]})

    def test_unterschiedliche_weglaengen(self):
        netz = [knoten(i) for i in ("P1", "F1", "P2", "F2", "P3", "P4", "F3")]
        baum = Stammbaum(netz, range(7), [(0, 1), (1, 2), (2, 3), (3, 4), (1, 5), (4, 6), (5, 6)])
        baum.verteilen(100, 8)
        self.assertEqual(baum.stufe[4], baum.stufe[5])
        self.assertEqual(baum.spruenge, [(1, 5)])
        for f, ziele in baum.wege.items():
            for i in ziele:
                self.assertEqual(baum.stufe[i], baum.stufe[f]+1)

    def test_gemeinsame_grenze_bei_gleichstand(self):
        gruppen = [dict(id=f"g{i}", personen=30-i, namen=["Gruppe"]) for i in range(1, 16)]
        gruppen += [dict(id="t1", personen=31, namen=["Teilgruppe"]),
                    dict(id="t2", personen=16, namen=["B"])]
        erwartet = ["t1"] + [f"g{i}" for i in range(1, 14)] + ["t2"]
        for reihenfolge in (gruppen, list(reversed(gruppen))):
            self.assertEqual([g["id"] for g in groesste_gruppen(reihenfolge)], erwartet)

    def test_auswahlgrenze_und_kleine_gruppen(self):
        netz = [knoten("P1"), knoten("F1"), knoten("P2", 2, True), knoten("P3", None)]
        netz[-1][5] = 2
        personen = {p[0]: dict(Vorname="Anna", Familienname=p[0], Taufe="", Tod="")
                    for p in netz if not p[4]}
        daten = dict(knoten=netz, kanten=[(0, 1), (1, 2)], heiraten={"F1": "1800"},
                      gruppen=[dict(id="g1", art="g", nr=1, namen=["P1"], von=1800, bis=1800, personen=1),
                               dict(id="t1", art="t", nr=1, namen=["P1"], von=1800, bis=1800, personen=1)])
        with TemporaryDirectory() as pfad:
            katalog = {g["id"]: g for g in erzeugen(Path(pfad), "Horneburg", daten, personen)}
            self.assertEqual(list(katalog), ["g1", "t1"])
            self.assertEqual(katalog["g1"]["auswaertig"], 1)
            self.assertEqual(katalog["t1"]["namen"], ["P1"])
            self.assertEqual(katalog["t1"]["generationen"], 1)
            self.assertEqual(len(list(Path(pfad).rglob("*.pdf"))), 2)
            for gruppe in katalog:
                pdf = Path(pfad) / "ortsstammbaeume" / "horneburg" / (gruppe + ".pdf")
                self.assertTrue(pdf.read_bytes().startswith(b"%PDF-"))

    def test_widerspruch(self):
        netz = [knoten("P1"), knoten("F1")]
        with self.assertRaises(ValueError):
            Stammbaum(netz, [0, 1], [(0, 1), (1, 0)])
