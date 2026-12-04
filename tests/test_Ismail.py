import unittest
from datetime import date

from models.capitaine import Capitaine
from models.equipe import Equipe
from models.manche import Manche
from models.question import Question
#fonction uitilitaire
def creer_equipe(nom="Les Curieux"):
    return Equipe(nom, 4, Capitaine("Dupont", "Jean", "0470000000"))


class TestPoserQuestion(unittest.TestCase):
    def test_question_valide_est_ajoutee_et_datee(self):
        m = Manche(1, False)
        q = Question("Q ?", "R", "T", 1)
        m.poser_question(q, date(2026, 3, 14))
        self.assertEqual(m.questions, [q])
        self.assertEqual(q.derniere_utilisation, date(2026, 3, 14))

    def test_question_none_renvoie_une_erreur(self):
        m = Manche(1, False)
        with self.assertRaises(ValueError):
            m.poser_question(None, date(2026, 3, 14))
        self.assertEqual(m.questions, [])

    def test_meme_question_deux_fois_renvoie_une_erreur(self):
        m = Manche(1, False)
        q = Question("Q ?", "R", "T", 1)
        m.poser_question(q, date(2026, 3, 14))
        with self.assertRaises(ValueError):
            m.poser_question(q, date(2026, 3, 14))
        self.assertEqual(m.questions, [q])

    def test_question_posee_depuis_moins_d_un_an_renvoie_une_erreur(self):
        m = Manche(1, False)
        q = Question("Q ?", "R", "T", 1, derniere_utilisation=date(2025, 6, 1))
        with self.assertRaises(ValueError):
            m.poser_question(q, date(2026, 1, 1))
        self.assertEqual(m.questions, [])

    def test_question_disponible_apres_un_an_est_ajoutee(self):
        m = Manche(1, False)
        q = Question("Q ?", "R", "T", 1, derniere_utilisation=date(2025, 3, 10))
        m.poser_question(q, date(2026, 3, 10))
        self.assertEqual(m.questions, [q])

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
