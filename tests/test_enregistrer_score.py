import unittest
from models.capitaine import Capitaine
from models.equipe import Equipe
from models.manche import Manche


def creer_equipe(nom="Les Curieux"):
    return Equipe(nom, 4, Capitaine("Dupont", "Jean", "0470000000"))


class TestEnregistrerScore(unittest.TestCase):
    def test_manche_classique_enregistre_les_points(self):
        m = Manche(1, False)
        eq = creer_equipe()
        score = m.enregistrer_score(eq, 6, 0, True)
        self.assertEqual(score.calculer_points_manche(), 6)
        self.assertIs(m.score_pour(eq), score)
        self.assertEqual(eq.calculer_score_total(), 6)

    def test_manche_a_miser_perdue_retranche_la_mise(self):
        m = Manche(2, True)
        score = m.enregistrer_score(creer_equipe(), 0, 3, False)
        self.assertEqual(score.calculer_points_manche(), -3)
        self.assertEqual(score.mise, 3)
        self.assertFalse(score.bonne_reponse_mise)

    def test_manche_a_miser_gagnee_ajoute_la_mise(self):
        m = Manche(2, True)
        score = m.enregistrer_score(creer_equipe(), 0, 5, True)
        self.assertEqual(score.calculer_points_manche(), 5)

    def test_points_negatifs_en_manche_classique_renvoient_une_erreur(self):
        m = Manche(1, False)
        eq = creer_equipe()
        with self.assertRaises(ValueError):
            m.enregistrer_score(eq, -1, 0, True)
        self.assertIsNone(m.score_pour(eq))

    def test_equipe_deja_scoree_renvoie_une_erreur(self):
        m = Manche(1, False)
        eq = creer_equipe()
        m.enregistrer_score(eq, 3, 0, True)
        with self.assertRaises(ValueError):
            m.enregistrer_score(eq, 4, 0, True)
        self.assertEqual(eq.calculer_score_total(), 3)

    def test_equipe_none_renvoie_une_erreur(self):
        with self.assertRaises(ValueError):
            Manche(1, False).enregistrer_score(None, 3, 0, True)

    def test_mise_hors_bornes_renvoie_une_erreur(self):
        m = Manche(2, True)
        with self.assertRaises(ValueError):
            m.enregistrer_score(creer_equipe(), 0, 9, True)
        self.assertEqual(m.scores, [])


if __name__ == "__main__":
    unittest.main()
