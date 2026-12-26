"""Kreisstatistik und Ortsnetz mit Nachbarorten."""
import csv
import tempfile
import unittest
from pathlib import Path

import bauen
import kreisnetz


class Kreisansicht(unittest.TestCase):
    def test_jahre_und_monate_aus_einzelereignissen(self):
        # Die fünf einzelnen Taufen erreichen nur gemeinsam die Mindestzahl.
        lokal = {ort: [("Taufen", "1829-07-02", {})] for ort in bauen.ORTE}
        erg = bauen.mit_kreis(lokal)
        self.assertNotIn("Kreis", lokal)
        with tempfile.TemporaryDirectory() as tmp:
            ziel = Path(tmp)
            bauen.ds_jahre(erg, ziel)
            bauen.ds_monate(erg, ziel)
            with (ziel / "jahre.csv").open(encoding="utf-8") as f:
                summen = {z["Ort"]: int(z["Taufen"]) for z in csv.DictReader(f)}
            self.assertEqual(summen.pop("Kreis"), sum(summen.values()))
            self.assertEqual(summen["Waltrop"], 1)
            with (ziel / "monate.csv").open(encoding="utf-8") as f:
                self.assertEqual(list(csv.reader(f))[1:], [["Kreis", "Taufen", "1820", "7", str(len(lokal))]])

    def test_gruppen_mit_ortsbezug(self):
        def knoten(id_, gruppe, familie=False):
            return [id_, "", 0, 0, familie, gruppe]
        netz = [knoten("I1", 1), knoten("F1", 1, True), knoten("OER1", 1),
                knoten("I2", 3), knoten("DAT1", 2), knoten("DAT2", 1)]
        self.assertEqual(kreisnetz.verbundene_knoten(netz, {"I1", "I2"}),
                         {"I1", "F1", "OER1", "DAT2", "I2"})

    def test_kreis_vornamen_vor_auswahl(self):
        taufen = {ort: [{"Datum_ISO": "1831-01-02", "Geschlecht": "w", "Kind_Vorname": "Agnes"}]
                  for ort in bauen.ORTE}
        with tempfile.TemporaryDirectory() as tmp:
            bauen.ds_vornamen(bauen.mit_kreis(taufen), Path(tmp))
            with (Path(tmp) / "vornamen.csv").open(encoding="utf-8") as f:
                [zeile] = csv.DictReader(f)
            self.assertEqual(zeile["Ort"], "Kreis")
            self.assertEqual(int(zeile["Anzahl"]), len(taufen))
            self.assertEqual(int(zeile["Getauft"]), len(taufen))
