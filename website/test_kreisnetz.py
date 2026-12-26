"""Prüfung der Ortszuordnungen und der Schutzregeln beim Website-Bau."""
import csv
import unittest

import kreisnetz as k


def lies(pfad):
    with pfad.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


class Zuordnungen(unittest.TestCase):
    def setUp(self):
        self.orte = {"I1": "Horneburg", "OER1": "Oer", "DAT1": "Datteln", "I2": "Horneburg"}
        self.register = {ort: {} for ort in self.orte.values()}
        for pid, ort in self.orte.items():
            self.register[ort]["T:" + pid + ":K"] = pid

    def zeile(self, a, b, status="AUTO"):
        return dict(Ort_1=self.orte[a], PID_1=a, Erwaehnung_1="T:" + a + ":K",
                    Ort_2=self.orte[b], PID_2=b, Erwaehnung_2="T:" + b + ":K",
                    Status=status, Begruendung=f"Gleicher Eintrag [[{a}]] [[{b}]]")

    def verbinde(self, *zeilen):
        return k.identitaeten(zeilen, self.register, {}, self.orte)[0]

    def test_vorschlag_bleibt_offen(self):
        self.assertEqual(self.verbinde(self.zeile("I1", "OER1", "Vorschlag")), {})

    def test_sperre_ueber_dritten_ort(self):
        a = self.zeile("I1", "OER1")
        b = self.zeile("OER1", "DAT1", "J")
        self.assertEqual(self.verbinde(b, a), {"OER1": "I1", "DAT1": "I1"})
        for status in ("N", "VERBOTEN"):
            with self.assertRaisesRegex(ValueError, "Gesperrte"):
                self.verbinde(a, self.zeile("I1", "DAT1", status), b)

    def test_ortsdublette(self):
        with self.assertRaisesRegex(ValueError, "desselben Orts"):
            self.verbinde(self.zeile("I1", "DAT1"), self.zeile("I2", "DAT1"))

    def test_falsche_rolle_oder_fehlender_beleg(self):
        for feld, wert in (("Erwaehnung_2", "T:OER1:V"), ("Begruendung", "Ohne Quelle")):
            with self.assertRaises(ValueError):
                self.verbinde(self.zeile("I1", "OER1") | {feld: wert})

    def test_verlauf(self):
        self.assertEqual(k.nachfolger("alt", {"alt": "mittel", "mittel": "I1"}, self.orte), "I1")
        for verlauf in ({"alt": ""}, {"alt": "alt"}):
            with self.assertRaises(ValueError):
                k.nachfolger("alt", verlauf, self.orte)

    def test_lebensdaten(self):
        a = dict(daten=["1840-03-01", "1840-03-02", ""])
        for werte in (["1840-03-02", "", ""], ["", "", "1839-01-01"]):
            with self.assertRaises(ValueError):
                k.lebensdaten(["a", "b"], {"a": a, "b": dict(daten=werte)}, {})

    def test_abstammung(self):
        f = {"f": dict(eltern=("a", "b"), kinder={"c"})}
        for g in (dict(eltern=("d", "e"), kinder={"c"}), dict(eltern=("c", "e"), kinder={"a"})):
            with self.assertRaises(ValueError):
                k.pruefe_eltern(f | {"g": g}, ["c"])

    def test_elternpaar_mit_kindern_aus_beiden_orten(self):
        def netz(fid, namen):
            return dict(knoten=[[i, "", 0, 0, False] for i in namen] + [[fid, "", 0, 0, True]],
                        kanten=[[0, 3], [1, 3], [3, 2]], _aus={fid: 0}, heiraten={})
        netze = {"Oer": netz("F", "abc"), "Ahsen": netz("G", "xyz")}
        self.assertEqual(len(k.familiennetz(netze, {"x": "a"})), 2)
        f = k.familiennetz(netze, {"x": "a", "y": "b"})
        self.assertEqual(len(f), 1)
        self.assertEqual(f["F"]["kinder"], {"c", "z"})

    def test_register_im_projekt(self):
        register, verlauf, orte = {}, {}, {}
        for ort in k.ORTE:
            pfad = k.WURZEL / ort.lower()
            register[ort] = {z["Erwaehnung"]: z["PID"] for z in lies(pfad / "pid_register.csv")}
            orte.update({pid: ort for pid in register[ort].values()})
            if (pfad / "pid_verlauf.csv").exists():
                verlauf.update({z["PID"]: z["Nachfolger"] for z in lies(pfad / "pid_verlauf.csv")})
        alias, _ = k.identitaeten(lies(k.WURZEL / "kreis/verknuepfungen.csv"), register, verlauf, orte)
        self.assertEqual(alias["OER03763"], "I05220")
        self.assertEqual(alias["AHS02957"], "I06426")
        self.assertEqual(alias["DAT04085"], "I04131")
        self.assertNotIn("AHS02899", alias)


if __name__ == "__main__":
    unittest.main()
