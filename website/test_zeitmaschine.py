import json
from pathlib import Path
import sys
import tempfile
import unittest

import bauen
import zeitmaschine


class JahresdatenTest(unittest.TestCase):
    def test_horneburg(self):
        sys.path.insert(0, str(bauen.HOR))
        self.addCleanup(sys.path.remove, str(bauen.HOR))
        ereignisse = bauen.ereignisse()["Horneburg"]
        with tempfile.TemporaryDirectory() as ordner:
            ziel = Path(ordner)
            import berufe
            bauen.ds_zeitmaschine(ziel, ereignisse, berufe.nennungen())

            def laden(datei):
                return json.loads((ziel / "zeitmaschine" / f"{datei}.json").read_text(encoding="utf-8"))

            self.assertEqual(laden("index"), {"von": 1642, "bis": 1938})
            jahr = laden(1842)
            anzahl = [sum(e["art"] in arten for e in jahr["ereignisse"])
                      for arten in ({"Taufe"}, {"Heirat", "Aufgebot"}, {"Tod", "Begräbnis"})]
            self.assertEqual(anzahl, [28, 5, 10])
            # Weitere Verknüpfungen dürfen die Anzahl offener Fälle verändern.
            ofb = bauen.hor_ofb("ofb_personen.csv")
            taufen = {e["id"] for e in jahr["ereignisse"] if e["art"] == "Taufe"}
            self.assertEqual(jahr["forschung"]["kinder"], sorted(
                p["PID"] for p in ofb if p["Taufe_ID"] in taufen and not p["Heiraten"] and not p["Tod_ID"]))
            self.assertEqual(len(list((ziel / "zeitmaschine").glob("*.json"))), 298)
            self.assertEqual(laden(1643)["ereignisse"], [])
            quellen_id = "HOR_KB005-010-10"
            tod = next(e for e in laden(1799)["ereignisse"] if e["id"] == quellen_id)
            self.assertEqual((tod["art"], tod["datum"]), ("Tod", "1799-12-31"))
            self.assertFalse(any(e["id"] == quellen_id for e in laden(1800)["ereignisse"]))
            pids = {p["PID"] for p in ofb}
            gesehen = []
            for j in range(1642, 1939):
                daten = laden(j)
                self.assertEqual(daten["jahr"], j)
                im_jahr = {p["id"] for p in daten["personen"]}
                self.assertEqual(len(im_jahr), len(daten["personen"]))
                self.assertTrue(im_jahr <= pids)
                for e in daten["ereignisse"]:
                    gesehen.append(e["id"])
                    self.assertTrue(all(r["id"] in im_jahr for r in e["personen"]))
                for fund in daten["zeitungen"]:
                    self.assertEqual(bauen.jahr(fund["datum"]), j)
                for p in daten["personen"]:
                    if p["art"] == "spanne":
                        self.assertTrue(p["von"] < j < p["bis"])
            self.assertCountEqual(gesehen, [z["ID"] for _, d, z in ereignisse if bauen.jahr(d)])

    def test_eigene_belege(self):
        for belege, erwartet in [
            ([("Begräbnis", "1700"), ("Aufgebot", "1699")], set()),
            ([("Taufe", "1700"), ("Tod", "1750"), ("Tod", "1751")], {1700}),
            ([("Taufe", "1700"), ("Tod", "1699")], {1700}),
            ([("Heirat", "1750"), ("Tod", "1788-06-01")], {1750, 1788}),
        ]:
            self.assertEqual(bauen.eigene_jahre("", belege), erwartet)

    def test_offene_faelle_mit_rollen(self):
        offen = dict(Typ="Tod->Person", Quelle="H:B", Ziel="T:Taufe:V", Entscheidung="")
        gesperrt = dict(offen, Ziel="*", Entscheidung="VERBOTEN")
        jahre = {"H": 1730, "Taufe": 1703}
        nach_jahr = zeitmaschine.offen_nach_jahr([offen, offen], [], jahre)
        self.assertEqual(len(nach_jahr[1730]), 1)
        self.assertEqual(len(nach_jahr[1703]), 1)
        self.assertFalse(zeitmaschine.offen_nach_jahr([offen], [gesperrt], jahre))
        for entscheidung in ("J", "N", "VERBOTEN"):
            erledigt = dict(offen, Entscheidung=entscheidung)
            self.assertFalse(zeitmaschine.offen_nach_jahr([offen], [erledigt], jahre))


if __name__ == "__main__":
    unittest.main()
