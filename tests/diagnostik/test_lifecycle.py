"""Enhetstester för diagnostikens livscykel (PLAN_PROBLEMREGISTER fas 3.7).

Körs utan Home Assistant:  py -m unittest discover -s tests/diagnostik -v
"""

import importlib.util
import sys
import unittest
from pathlib import Path

_PATH = Path(__file__).resolve().parents[2] / "custom_components" / "diagnostik" / "lifecycle.py"
_spec = importlib.util.spec_from_file_location("diagnostik_lifecycle", _PATH)
lc = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = lc
_spec.loader.exec_module(lc)

MIN, TIM, DYGN = lc.MINUT, lc.TIMME, lc.DYGN


def problem(pid="tillganglighet.light.hall", niva="varning", kritisk=False, omrade="belysning"):
    return lc.Problem(id=pid, regel=pid.split(".")[0], omrade=omrade, niva=niva, titel=pid,
                      entity_id=pid.split(".", 1)[1], kritisk=kritisk)


class TestLivscykel(unittest.TestCase):
    def setUp(self):
        self.l = lc.Liggare()
        self.t = 1_000_000.0

    def steg(self, sek, *aktiva):
        self.t += sek
        self.l.uppdatera(list(aktiva), self.t)

    def test_nytt_problem_ar_nytt(self):
        self.steg(0, problem())
        self.assertEqual(self.l.lage("tillganglighet.light.hall", self.t), "nytt")
        self.assertEqual(len(self.l.problemlista(self.t)), 1)

    def test_kvittens_och_paminnelse_varning(self):
        p = problem(niva="varning")
        self.steg(0, p)
        self.l.kvittera(p.id, self.t)
        self.steg(6 * DYGN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "kvitterat")
        self.steg(1 * DYGN + MIN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")

    def test_kvittens_och_paminnelse_fel(self):
        p = problem(niva="fel")
        self.steg(0, p)
        self.l.kvittera(p.id, self.t)
        self.steg(23 * TIM, p)
        self.assertEqual(self.l.lage(p.id, self.t), "kvitterat")
        self.steg(2 * TIM, p)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")

    def test_info_paminner_aldrig(self):
        p = problem(niva="info")
        self.steg(0, p)
        self.l.kvittera(p.id, self.t)
        self.steg(365 * DYGN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "kvitterat")

    def test_flapp_inom_30_min_behaller_kvittens(self):
        p = problem()
        self.steg(0, p)
        self.l.kvittera(p.id, self.t)
        self.steg(MIN)              # försvinner
        self.steg(20 * MIN, p)      # tillbaka inom 30 min
        self.assertEqual(self.l.lage(p.id, self.t), "kvitterat")

    def test_aterkomst_efter_30_min_ar_ny_forekomst(self):
        p = problem()
        self.steg(0, p)
        self.l.kvittera(p.id, self.t)
        self.steg(MIN)
        self.steg(10 * MIN)
        self.steg(25 * MIN, p)      # 35 min efter att det försvann
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")

    def test_atgardat_rensas_efter_30_min(self):
        p = problem()
        self.steg(0, p)
        self.steg(MIN)
        self.assertIn(p.id, self.l.poster)
        self.steg(31 * MIN)
        self.assertNotIn(p.id, self.l.poster)

    def test_tystnad_doljer_och_loper_ut(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta(p.id, "1d", "trasig", self.t)
        self.assertEqual(self.l.problemlista(self.t), [])
        self.assertEqual(len(self.l.tystade(self.t)), 1)
        self.steg(DYGN + MIN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")

    def test_tystnad_overlever_flapp_och_atgard(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta(p.id, "tills_vidare", "vet om det", self.t)
        self.steg(MIN)
        self.steg(2 * DYGN)
        self.steg(MIN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "tystat")

    def test_kritisk_kan_inte_tystas_tills_vidare(self):
        p = problem(kritisk=True)
        self.steg(0, p)
        with self.assertRaises(lc.DiagnostikFel):
            self.l.tysta(p.id, "tills_vidare", "", self.t)
        self.l.tysta(p.id, "7d", "", self.t)
        self.assertEqual(self.l.lage(p.id, self.t), "tystat")

    def test_forslag_att_hava(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta(p.id, "tills_vidare", "", self.t)
        self.steg(MIN)
        self.steg(2 * DYGN)
        self.assertFalse(self.l.tystade(self.t)[0]["foreslas_havas"])
        self.steg(DYGN)
        self.assertTrue(self.l.tystade(self.t)[0]["foreslas_havas"])

    def test_hav_av_atgardat_tar_bort_posten(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta(p.id, "tills_vidare", "", self.t)
        self.steg(TIM)
        self.l.hav(p.id)
        self.assertNotIn(p.id, self.l.poster)

    def test_hav_av_aktivt_gor_det_nytt(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta(p.id, "7d", "", self.t)
        self.l.hav(p.id)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")

    def test_kvittera_alla(self):
        a, b = problem("a.light.x"), problem("b.light.y")
        self.steg(0, a, b)
        self.l.tysta(b.id, "7d", "", self.t)
        self.assertEqual(self.l.kvittera_alla(self.t), 1)
        self.assertEqual(self.l.lage(a.id, self.t), "kvitterat")

    def test_kvittera_inaktivt_ger_fel(self):
        with self.assertRaises(lc.DiagnostikFel):
            self.l.kvittera("finns.inte", self.t)

    def test_rensa_borttagen_entitet(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta(p.id, "tills_vidare", "", self.t)
        self.steg(MIN)
        self.assertEqual(self.l.rensa_entiteter({"light.annan"}), [p.id])
        self.assertNotIn(p.id, self.l.poster)

    def test_aktiv_entitet_rensas_inte(self):
        p = problem()
        self.steg(0, p)
        self.assertEqual(self.l.rensa_entiteter(set()), [])

    def test_sortering_varst_forst(self):
        self.steg(0, problem("a.x.i", "info"), problem("b.x.f", "fel"), problem("c.x.v", "varning"))
        self.assertEqual([r["niva"] for r in self.l.problemlista(self.t)], ["fel", "varning", "info"])

    def test_lagring_rundtur(self):
        p = problem()
        self.steg(0, p)
        self.l.kvittera(p.id, self.t)
        ny = lc.Liggare.fran_lagring(self.l.till_lagring())
        ny.uppdatera([p], self.t + MIN)
        self.assertEqual(ny.lage(p.id, self.t + MIN), "kvitterat")

    def test_trasig_lagring_ignoreras(self):
        ny = lc.Liggare.fran_lagring({"poster": [{"okant": 1}]})
        self.assertEqual(ny.poster, {})

    # ------------------------------------------------ tystnad per entitet
    def test_entitetstystnad_galler_framtida_problem(self):
        self.l.tysta_entitet("light.hall", "tills_vidare", "migrerad", self.t)
        p = problem()
        self.steg(MIN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "tystat")
        self.assertEqual(self.l.problemlista(self.t), [])

    def test_enhetsproblem_tystas_bara_om_alla_entiteter_ar_tystade(self):
        p = lc.Problem(id="tillganglighet.enhet.x", regel="tillganglighet", omrade="givare", niva="info",
                       titel="X", entity_id="sensor.a", entiteter=["sensor.a", "sensor.b"])
        self.l.tysta_entitet("sensor.a", "7d", "", self.t)
        self.steg(0, p)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")
        self.l.tysta_entitet("sensor.b", "7d", "", self.t)
        self.assertEqual(self.l.lage(p.id, self.t), "tystat")

    def test_entitetstystnad_loper_ut(self):
        self.l.tysta_entitet("light.hall", "1d", "", self.t)
        p = problem()
        self.steg(0, p)
        self.steg(DYGN + MIN, p)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")
        self.assertNotIn("light.hall", self.l.entitetstystnader)

    def test_kritisk_entitet_kan_inte_tystas_tills_vidare(self):
        with self.assertRaises(lc.DiagnostikFel):
            self.l.tysta_entitet("binary_sensor.lacka", "tills_vidare", "", self.t, kritisk=True)

    def test_hav_entitet(self):
        self.l.tysta_entitet("light.hall", "tills_vidare", "", self.t)
        self.l.hav_entitet("light.hall")
        p = problem()
        self.steg(0, p)
        self.assertEqual(self.l.lage(p.id, self.t), "nytt")
        with self.assertRaises(lc.DiagnostikFel):
            self.l.hav_entitet("light.hall")

    def test_entitetstystnad_foreslas_havas_efter_3_dygn_ok(self):
        p = problem()
        self.steg(0, p)
        self.l.tysta_entitet("light.hall", "tills_vidare", "", self.t)
        self.steg(MIN)
        rad = [r for r in self.l.tystade(self.t) if r["id"] == "entitet.light.hall"][0]
        self.assertFalse(rad["foreslas_havas"])
        self.steg(3 * DYGN)
        rad = [r for r in self.l.tystade(self.t) if r["id"] == "entitet.light.hall"][0]
        self.assertTrue(rad["foreslas_havas"])

    def test_entitetstystnad_sparas_och_rensas(self):
        self.l.tysta_entitet("light.hall", "tills_vidare", "x", self.t)
        ny = lc.Liggare.fran_lagring(self.l.till_lagring())
        self.assertTrue(ny.entitet_tystad("light.hall", self.t))
        ny.rensa_entiteter({"light.annan"})
        self.assertFalse(ny.entitet_tystad("light.hall", self.t))

    def test_okand_niva_avvisas(self):
        with self.assertRaises(ValueError):
            problem(niva="kritiskt")


if __name__ == "__main__":
    unittest.main()
