"""Regressionstests mit künstlichen Einträgen, ohne Netz und ohne produktive Schreibzugriffe."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from bestand import bereiche, bildliste, fertig, letzter, sichern, tabelle
from bilder import ausschnitte
from kurz import folge, langzeile, lesen, schema
from paket import auswahl, ROOT
from pruefe_rohdaten import pruefen

KOPF = "#DAT_KB022|6|8|0.00|1.00\n"
ZEILE = "01|29ten April|18400429|Test|m|A|B|Ort|C|D|E|F||Vater_Stand|@31/1840~18400428~1 Uhr~e~Weber?~Pfr.|150 250"
SONST = "!02|Totgeburt|30. April|18400430||Nr. 32/1840|250 320"


def taufe(text):
    return lesen(KOPF + text, "DAT_KB022", 6, "taufen")


class Kurztest(unittest.TestCase):
    def test_rueckweg(self):
        r = taufe(ZEILE).eintraege[0]
        self.assertEqual(langzeile(r, 6, "taufen"),
            "DAT_KB022-006-01|6|8|29ten April|1840-04-29|Test|m|A|B|Ort|C|D|E|F||Vater_Stand|"
            "Nr. 31/1840; geb. 28.4.1840 1 Uhr; ehelich; Vater Weber?; Taufender Pfr.|0.00 0.15 1.00 0.25")

    def test_sonstiges(self):
        r = taufe("\n".join([ZEILE, SONST, ZEILE.replace("01|", "03|").replace("31/", "33/")]))
        self.assertEqual(len(r.sonstiges), 1)
        self.assertTrue(r.eintraege[1]["ID"].endswith("-03"))
        self.assertEqual(list(folge(r.nummern, (30, 1840))), [])
        self.assertEqual(len(list(folge([(34, 1840)], (32, 1840)))), 1)
        self.assertFalse(list(folge([(1, 1841)], (34, 1840))))

    def test_fehler(self):
        for z in [ZEILE + "|", ZEILE.replace("18400429", "18400231"),
                  ZEILE.replace("150 250", "999 998"), ZEILE.replace("Vater_Stand", ""),
                  ZEILE.replace("|m|", "|A|"), ZEILE + "\n" + ZEILE,
                  ZEILE.replace("~e~", "~x~"), "", "!||||||"]:
            with self.subTest(z=z), self.assertRaises(ValueError):
                taufe(z)
        with self.assertRaises(ValueError):
            lesen(KOPF+ZEILE, "DAT_KB022", 7, "taufen")

    def test_zeitfolge(self):
        for geb in ["geboren Fünfzehnten /15/ Januar", "geb. 15.1.1861"]:
            r = taufe(ZEILE.replace("18400429", "18610114").replace("@31/1840~18400428~1 Uhr~e~Weber?~Pfr.", geb))
            self.assertIn("vor möglicher Geburt", r.hinweise[0])

    def test_seitenwechsel(self):
        r = taufe(ZEILE + "\n#DAT_KB022|6|9|0.48|1.00\n" +
                  ZEILE.replace("01|", "02|").replace("150 250", "5 1000").replace("18400429", "1840-04"))
        self.assertEqual(r.eintraege[1]["Ausschnitt"], "0.48 0.005 1.00 1.00")
        self.assertEqual(r.eintraege[1]["KB_Seite"], "9")

    def test_pakete(self):
        self.assertEqual(auswahl([1, 2, 4, 5, 6, 8], {1, 4}, 3), [2, 5, 6])

    def test_teilerfassung(self):
        with tempfile.TemporaryDirectory() as d:
            ordner = Path(d)
            self.assertEqual(bereiche(ordner, "KB016"), [])
            (ordner / "teilerfassung.csv").write_text("Signatur;von;bis;Grund\nKB016;105;120;Test\nKB016;130;131;\n", encoding="utf-8")
            self.assertEqual(bereiche(ordner, "KB016"), [(105, 120, "Test"), (130, 131, "")])
            self.assertEqual(bereiche(ordner, "KB014"), [])

    def test_bildliste_p7(self):
        scans, index = bildliste(ROOT / "ahsen", "P7_867")
        self.assertEqual((scans.name, len(index)), ("LAV_P7_00867", 558))
        self.assertTrue(index[104]["Link"].endswith("[page]=104"))
        self.assertTrue(index[104]["Bild_URL"].endswith("_0104.jpg"))

    def test_formate(self):
        self.assertEqual([len(schema(a)) for a in ["taufen", "sterbefaelle", "heiraten"]], [16, 16, 18])


class Bestandstest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.basis = Path(tmp.name)
        self.ort = self.basis / "waltrop"
        self.ordner = self.ort / "agenten"
        self.ordner.mkdir(parents=True)
        for name in ("sterbefaelle_waltrop.csv", "sterbefaelle_waltrop_sonstiges.csv"):
            with (ROOT / "waltrop" / name).open("rb") as f:
                (self.ort / name).write_bytes(f.readline())
        self.tod = lesen("#WAL_KB028|5|2|0.04|0.96\n"
                         "01|1. Mai|18800501|18800504|A|B|m|1 J.|Ort||||||Nr. 1/1880|150 256\n"
                         "!02|Totgeburt|2. Mai|18800502||Nr. 2/1880|256 350", "WAL_KB028", 5, "sterbefaelle")

    def speichern(self):
        sichern(self.ort, self.ordner, "sterbefaelle", "KB028", 5, "Testlink", self.tod)

    def test_direkt(self):
        self.speichern()
        self.assertEqual(fertig(self.ordner / "fortschritt.txt", "KB028"), {5})
        self.assertEqual(letzter(self.ort, "sterbefaelle", "KB028", 6), ((2, 1880), "1880-05-01"))
        r = next(tabelle(self.ort / "sterbefaelle_waltrop.csv"))
        self.assertEqual((r["Link"], r["ID"]), ("Testlink", "WAL_KB028-005-01"))
        with self.assertRaises(ValueError):
            self.speichern()

    def test_abbruch(self):
        vorher = {p: p.read_bytes() for p in self.ort.glob("*.csv")}
        ersetzen = Path.replace
        def fehler(p, ziel):
            if ziel.name == "fortschritt.txt":
                raise OSError("Schreibfehler")
            return ersetzen(p, ziel)
        with patch.object(Path, "replace", fehler), self.assertRaises(OSError):
            self.speichern()
        self.assertEqual(vorher, {p: p.read_bytes() for p in self.ort.glob("*.csv")})
        self.assertFalse((self.ordner / "fortschritt.txt").exists())

    def test_rohdaten(self):
        p = self.ordner / "KB022_1_006-006.txt"
        z = langzeile(taufe(ZEILE).eintraege[0], 6, "taufen").replace("DAT_KB022", "WAL_KB022_1")
        p.write_text(z, encoding="utf-8")
        self.assertFalse(list(pruefen(self.basis)))
        p.write_text(z + "|\n" + z, encoding="utf-8")
        self.assertEqual(len(list(pruefen(self.basis))), 2)

    def test_bilder(self):
        p = self.basis / "test.jpg"
        Image.new("RGB", (360, 250)).save(p)
        for layout, n in [(False, 4), (True, 6)]:
            ordner = self.basis / str(n)
            ausschnitte(p, ordner, layout)
            self.assertEqual(len(list(ordner.glob("*.jpg"))), n)

    def test_nativ(self):
        p = self.basis / "gross.jpg"
        Image.new("RGB", (3000, 2400)).save(p)
        for nativ, breite in [(False, 900), (True, 1560)]:
            ordner = self.basis / f"n{nativ}"
            ausschnitte(p, ordner, False, nativ=nativ)
            with Image.open(ordner / "L1.jpg") as im:
                self.assertEqual(im.width, breite)
        ausschnitte(p, self.basis / "d", False, [0.1, 0.1, 0.2, 0.15], nativ=True)
        with Image.open(self.basis / "d" / "detail.jpg") as im:
            self.assertEqual(im.width, 1450)


if __name__ == "__main__":
    unittest.main()
