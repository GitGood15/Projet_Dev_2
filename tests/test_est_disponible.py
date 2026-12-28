import unittest
from datetime import date
from models.question import Question


class TestEstDisponible(unittest.TestCase):
    def test_question_jamais_posee_est_disponible(self):
        q = Question("Q ?", "R", "T", 1)
        self.assertTrue(q.est_disponible(date(2026, 1, 1)))

    def test_question_posee_depuis_moins_d_un_an_n_est_pas_disponible(self):
        q = Question("Q ?", "R", "T", 1, derniere_utilisation=date(2025, 3, 10))
        self.assertFalse(q.est_disponible(date(2026, 3, 9)))

    def test_question_disponible_exactement_un_an_apres(self):
        q = Question("Q ?", "R", "T", 1, derniere_utilisation=date(2025, 3, 10))
        self.assertTrue(q.est_disponible(date(2026, 3, 10)))

    def test_question_posee_le_29_fevrier_disponible_le_1er_mars(self):
        q = Question("Q ?", "R", "T", 1, derniere_utilisation=date(2024, 2, 29))
        self.assertFalse(q.est_disponible(date(2025, 2, 28)))
        self.assertTrue(q.est_disponible(date(2025, 3, 1)))

    def test_question_posee_il_y_a_longtemps_est_disponible(self):
        q = Question("Q ?", "R", "T", 1, derniere_utilisation=date(2020, 1, 1))
        self.assertTrue(q.est_disponible(date(2026, 1, 1)))


if __name__ == "__main__":
    unittest.main()
