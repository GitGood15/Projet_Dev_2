import unittest
from datetime import date
from models.cafe import Cafe
from models.question import Question
from models.soiree_quiz import SoireeQuiz


class TestSupprimerQuestion(unittest.TestCase):
    def test_question_existante_est_supprimee(self):
        cafe = Cafe("Test")
        q = Question("Q ?", "R", "T", 1)
        cafe.ajouter_question(q)
        cafe.supprimer_question(q.id)
        self.assertEqual(cafe.questions, [])

    def test_seule_la_question_indiquee_est_supprimee(self):
        cafe = Cafe("Test")
        q1 = Question("Q1 ?", "R1", "T", 1)
        q2 = Question("Q2 ?", "R2", "T", 2)
        cafe.ajouter_question(q1)
        cafe.ajouter_question(q2)
        cafe.supprimer_question(q2.id)
        self.assertEqual(cafe.questions, [q1])

    def test_identifiant_inconnu_renvoie_une_erreur(self):
        cafe = Cafe("Test")
        q = Question("Q ?", "R", "T", 1)
        cafe.ajouter_question(q)
        with self.assertRaises(ValueError):
            cafe.supprimer_question("inexistant")
        self.assertEqual(cafe.questions, [q])

    def test_soiree_en_cours_renvoie_une_erreur(self):
        cafe = Cafe("Test")
        q = Question("Q ?", "R", "T", 1)
        cafe.ajouter_question(q)
        cafe.ajouter_soiree(SoireeQuiz.creer_soiree(date(2026, 3, 14), 1, 5))
        with self.assertRaises(ValueError):
            cafe.supprimer_question(q.id)
        self.assertEqual(cafe.questions, [q])

    def test_suppression_annulable(self):
        cafe = Cafe("Test")
        q = Question("Q ?", "R", "T", 1)
        cafe.ajouter_question(q)
        cafe.supprimer_question(q.id)
        cafe.restaurer_etat_precedent()
        self.assertEqual([x.id for x in cafe.questions], [q.id])


if __name__ == "__main__":
    unittest.main()
