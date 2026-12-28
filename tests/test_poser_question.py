import unittest
from datetime import date
from models.manche import Manche
from models.question import Question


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


if __name__ == "__main__":
    unittest.main()
