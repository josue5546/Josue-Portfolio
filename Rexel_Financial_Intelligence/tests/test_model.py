import csv
from pathlib import Path
import unittest
from model import simuler

DATA = Path(__file__).resolve().parents[1] / "data"

def rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

class SimulationTests(unittest.TestCase):
    def setUp(self):
        h = {r["hypothese"]: float(r["valeur"]) for r in rows("hypotheses_modele.csv")}
        ca = next(float(r["ca_estime_meur"]) for r in rows("estimations_ca_annuel.csv") if r["annee"] == "2027")
        self.base = (ca, h["marge_operationnelle_pct"], h["marge_flux_operationnels_pct"], h["taux_capex_pct"])

    def test_scenarios_reference(self):
        for r in rows("scenarios_2027.csv"):
            with self.subTest(scenario=r["scenario"]):
                v = simuler(*self.base, float(r["variation_ca_pct"]),
                            float(r["variation_marge_op_points"]), float(r["variation_marge_flux_points"]))
                for c in v:
                    self.assertAlmostEqual(v[c], float(r[c]), places=7)

    def test_sensibilite(self):
        central = simuler(*self.base)
        personnalise = simuler(*self.base, 10, 0, 0, 0)
        self.assertAlmostEqual(personnalise["ca_meur"], 1.10 * central["ca_meur"])
        self.assertAlmostEqual(personnalise["fcf_proxy_meur"], 1.10 * central["fcf_proxy_meur"])
        self.assertAlmostEqual(personnalise["fcf_proxy_meur"],
                               personnalise["flux_operationnels_meur"] - personnalise["capex_meur"])

    def test_hypotheses_invalides(self):
        with self.assertRaises(ValueError):
            simuler(*self.base, -100)
        with self.assertRaises(ValueError):
            simuler(*self.base, variation_capex_points=-10)

if __name__ == "__main__":
    unittest.main()
