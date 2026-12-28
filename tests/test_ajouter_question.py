import unittest
from datetime import date
from models.cafe import Cafe
from models.question import Question
from models.soiree_quiz import SoireeQuiz


class TestAjouterQuestion(unittest.TestCase):
    def test_question_valide_sans_soiree_est_ajoutee(self):
        cafe = Cafe("Test")
        q = Question("Q ?", "R", "T", 1)
        cafe.ajouter_question(q)
        self.assertEqual(cafe.questions, [q])

    def test_etat_precedent_sauvegarde_avant_ajout(self):
        cafe = Cafe("Test")
        self.assertFalse(cafe.a_un_etat_precedent())
        cafe.ajouter_question(Question("Q ?", "R", "T", 1))
        self.assertTrue(cafe.a_un_etat_precedent())

    def test_question_none_renvoie_une_erreur(self):
        cafe = Cafe("Test")
        with self.assertRaises(ValueError):
            cafe.ajouter_question(None)
        self.assertEqual(cafe.questions, [])

    def test_soiree_en_cours_renvoie_une_erreur(self):
        cafe = Cafe("Test")
        cafe.ajouter_soiree(SoireeQuiz.creer_soiree(date(2026, 3, 14), 1, 5))
        with self.assertRaises(ValueError):
            cafe.ajouter_question(Question("Q ?", "R", "T", 1))
        self.assertEqual(cafe.questions, [])

    def test_soiree_cloturee_permet_l_ajout(self):
        cafe = Cafe("Test")
        soiree = SoireeQuiz.creer_soiree(date(2026, 3, 14), 1, 5)
        cafe.ajouter_soiree(soiree)
        soiree.cloturer_soiree()
        q = Question("Q ?", "R", "T", 1)
        cafe.ajouter_question(q)
        self.assertEqual(cafe.questions, [q])


if __name__ == "__main__":
    unittest.main()
