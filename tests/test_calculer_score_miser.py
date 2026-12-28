import unittest
from models.score import Score


class TestCalculerScoreMiser(unittest.TestCase):
    def test_mise_correcte_ajoute_la_mise(self):
        s = Score()
        self.assertEqual(s.calculer_score_miser(True, 4), 4)
        self.assertEqual(s.mise, 4)
        self.assertTrue(s.bonne_reponse_mise)

    def test_mise_incorrecte_retranche_la_mise(self):
        s = Score()
        self.assertEqual(s.calculer_score_miser(False, 3), -3)
        self.assertFalse(s.bonne_reponse_mise)

    def test_points_precedents_sont_ignores(self):
        s = Score(10)
        self.assertEqual(s.calculer_score_miser(True, 2), 2)

    def test_bornes_1_et_5_sont_acceptees(self):
        for mise in (1, 5):
            with self.subTest(mise=mise):
                self.assertEqual(Score().calculer_score_miser(True, mise), mise)

    def test_mise_hors_bornes_renvoie_une_erreur_sans_modifier_le_score(self):
        for mise in (0, 6):
            with self.subTest(mise=mise):
                s = Score(10)
                with self.assertRaises(ValueError):
                    s.calculer_score_miser(True, mise)
                self.assertEqual(s.points_base, 10)
                self.assertEqual(s.mise, 0)


if __name__ == "__main__":
    unittest.main()
