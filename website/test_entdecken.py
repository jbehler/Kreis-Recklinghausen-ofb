"""Tests für Suchindizes und datengetriebene Einstiegsgeschichten."""
import json
import tempfile
import unittest
from pathlib import Path

import bauen
import entdecken


class EntdeckenTests(unittest.TestCase):
    def test_berufe_zaehlen_keine_auswaertigen_aber_nicht_verknuepfte(self):
        zeilen = [
            {"Person": "I00001", "Berufsfeld": "Bergbau", "Beruf": "Bergmann", "Schreibweise": "Bergmann", "Jahr": "1885"},
            {"Person": "M:HOR_KB008_1-001-01:Vater", "Berufsfeld": "Bergbau", "Beruf": "Bergmann", "Schreibweise": "Hauer", "Jahr": "1892"},
            {"Person": "A00001", "Berufsfeld": "Bergbau", "Beruf": "Bergmann", "Schreibweise": "Bergmann", "Jahr": "1895"},
        ]
        daten = entdecken._berufe_daten(lambda _pfad: zeilen, {"I00001": "Johann Schulte"})
        feld = next(d for d in daten if d["typ"] == "feld" and d["name"] == "Bergbau")
        self.assertEqual(feld["nennungen"], 2)
        self.assertEqual(feld["personen"], 2)
        self.assertEqual(feld["beispiele"], [["I00001", "Johann Schulte", 1885]])

    def test_orte_zaehlen_interne_querverweise_nur_einmal(self):
        zeilen = [
            {"Quelle_ID": "WAL_KB022_1-001-01", "Ziel_Ort": "Waltrop", "Ziel_Art": "Tod", "Ziel_Datum": "1901-02-03", "Person": "A", "Hinweis": "intern"},
            {"Quelle_ID": "HOR_KB007-001-01", "Ziel_Ort": "Waltrop", "Ziel_Art": "Heirat", "Ziel_Datum": "1890-05-01", "Person": "B", "Hinweis": "eingehend"},
            {"Quelle_ID": "WAL_KB022_1-002-01", "Ziel_Ort": "Meckinghoven", "Ziel_Art": "Tod", "Ziel_Datum": "1910-03-04", "Person": "C", "Hinweis": "ausgehend"},
            {"Quelle_ID": "WAL_KB022_1-003-01", "Ziel_Ort": "unbekannt (Sterbeort)", "Ziel_Art": "Tod", "Ziel_Datum": "1912", "Person": "D", "Hinweis": "ignorieren"},
        ]
        orte, qv = entdecken._orte_daten(lambda _pfad: zeilen)
        namen = {o["ort"]: o for o in orte}
        self.assertNotIn("unbekannt (Sterbeort)", namen)
        self.assertEqual(namen["Waltrop"]["anzahl"], 2)
        self.assertTrue(namen["Waltrop"]["ofb"])
        self.assertFalse(namen["Meckinghoven"]["ofb"])
        # 1 intern + 1 eingehend + 1 ausgehend = 3 (intern nicht doppelt!)
        self.assertEqual(qv["gesamt"]["Waltrop"], 3)
        self.assertEqual(qv["ein"]["Waltrop"], 1)
        self.assertEqual(qv["aus"]["Waltrop"], 1)

    def test_bauen_erzeugt_alle_dateien_und_ansichten(self):
        import kreisnetz
        alias, aktiv = kreisnetz.zuordnungen(bauen.lies)
        namen = bauen.Namen()
        erg = bauen.mit_kreis(bauen.ereignisse())
        with tempfile.TemporaryDirectory() as tmp:
            ziel = Path(tmp)
            wolke, _ = bauen.ds_familien(erg, ziel, namen, alias)
            daten = entdecken.bauen(
                ziel,
                erg=erg,
                wolke=wolke,
                lies=bauen.lies,
                hor_ofb=bauen.hor_ofb,
                ist_totgeburt=bauen.ist_totgeburt,
                ahsen_pids=bauen.ahsen_pids,
                aktiv_kreis=aktiv,
            )
            self.assertTrue((ziel / "entdecken.json").exists())
            for ort in ("horneburg", "datteln", "ahsen", "oer"):
                pfad = ziel / f"suche_personen_{ort}.json"
                self.assertTrue(pfad.exists())
                personen = json.loads(pfad.read_text(encoding="utf-8"))
                self.assertGreater(len(personen), 100)
                # Keine auswärtigen Personen (A...) im Horneburger Suchindex
                if ort == "horneburg":
                    self.assertFalse(any(p[0].startswith("A") for p in personen))
            for ansicht in bauen.ANSICHTEN:
                self.assertGreaterEqual(len(daten["geschichten"][ansicht]), 3)
                self.assertGreaterEqual(len(daten["beispiele"][ansicht]), 3)


if __name__ == "__main__":
    unittest.main()
