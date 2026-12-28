from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"

class ApplicationTests(unittest.TestCase):
    def test_navigation_et_simulation(self):
        app = AppTest.from_file(str(APP), default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "19 414,6 M€")
        app.radio(key="type_periode").set_value("S1").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "9 988,9 M€")
        app.selectbox(key="annee_periode_S1").set_value(2018).run()
        self.assertFalse(app.exception)
        self.assertTrue(app.warning)
        for page in ("Performance financière", "Prévisions", "Simulateur 2027", "Sources et méthode"):
            app.radio(key="navigation").set_value(page).run()
            self.assertFalse(app.exception, f"Erreur dans {page}")
            if page == "Performance financière":
                app.slider(key="fenetre").set_value((2020, 2025)).run()
                self.assertFalse(app.exception)
            if page == "Simulateur 2027":
                self.assertEqual(app.metric[3].value, "771,8 M€")
                app.radio(key="scenario").set_value("Prudent").run()
                self.assertEqual(app.metric[3].value, "540,1 M€")
                app.radio(key="scenario").set_value("Favorable").run()
                self.assertEqual(app.metric[3].value, "1 023,8 M€")
                app.radio(key="scenario").set_value("Personnalisé").run()
                app.slider(key="vca").set_value(10.0).run()
                self.assertEqual(app.metric[0].value, "22 355,2 M€")
                self.assertFalse(app.exception)

if __name__ == "__main__":
    unittest.main()
