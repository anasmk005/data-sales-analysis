import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analysis import compute_kpis, load_sales


class SalesAnalysisTest(unittest.TestCase):
    def test_kpis_from_sample_data(self):
        csv_path = Path(__file__).resolve().parents[1] / "data" / "sales.csv"
        with sqlite3.connect(":memory:") as connection:
            self.assertEqual(load_sales(connection, csv_path), 14)
            report = compute_kpis(connection)
        self.assertEqual(report["nombre_commandes"], 14)
        self.assertGreater(report["chiffre_affaires_total"], 0)
        self.assertIn("Électronique", report["chiffre_affaires_par_categorie"])
        self.assertEqual(len(report["chiffre_affaires_par_mois"]), 3)


if __name__ == "__main__":
    unittest.main()
