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

class TestRechercherCapitaine(unittest.TestCase):
    def setUp(self):
        self.cafe = Cafe("Test")
        self.capitaine = self.cafe.creer_capitaine("Dupont", "Jean", "0470")

    def test_recherche_exacte_renvoie_le_capitaine(self):
        self.assertIs(self.cafe.rechercher_capitaine("Dupont", "Jean"), self.capitaine)

    def test_recherche_insensible_a_la_casse_et_aux_espaces(self):
        self.assertIs(self.cafe.rechercher_capitaine("  DUPONT ", " jean"), self.capitaine)

    def test_capitaine_absent_renvoie_none(self):
        self.assertIsNone(self.cafe.rechercher_capitaine("Martin", "Paul"))

    def test_nom_identique_prenom_different_renvoie_none(self):
        self.assertIsNone(self.cafe.rechercher_capitaine("Dupont", "Paul"))

    def test_cafe_sans_capitaine_renvoie_none(self):
        self.assertIsNone(Cafe("Vide").rechercher_capitaine("Dupont", "Jean"))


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
