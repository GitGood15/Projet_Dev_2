import unittest
from datetime import date

from models.manche import Manche
from models.question import Question
from models.equipe import Equipe
from models.capitaine import Capitaine


def creer_capitaine():
    return Capitaine("Dupont", "Jean", "0470000000")


def creer_equipe():
    return Equipe("Les Curieux", 4, creer_capitaine())

class TestManche(unittest.TestCase):

    # Teste que poser_question ajoute correctement une question à la manche
    # et met à jour sa date de dernière utilisation
    def test_poser_question(self) -> None:
        manche = Manche(1, False)
        question = Question(
            "Quelle est la capitale de la Belgique ?",
            "Bruxelles",
            "Géographie",
            1
        )
        date_soiree = date(2026, 12, 4)

        manche.poser_question(question, date_soiree)

        self.assertEqual(len(manche.questions), 1)
        self.assertIs(manche.questions[0], question)
        self.assertEqual(question.derniere_utilisation, date_soiree)

    # Teste que score_pour retourne bien le score associé à une équipe
    def test_score_pour(self) -> None:
        manche = Manche(1, False)
        equipe = creer_equipe()

        score = manche.enregistrer_score(equipe, 10, 0, True)

        self.assertIs(manche.score_pour(equipe), score)

    # Teste que enregistrer_score ajoute correctement un score
    # à la manche et à l'équipe
    def test_enregistrer_score(self) -> None:
        manche = Manche(1, False)
        equipe = creer_equipe()

        score = manche.enregistrer_score(equipe, 15, 0, True)

        self.assertEqual(len(manche.scores), 1)
        self.assertIs(manche.scores[0], score)
        self.assertIn(score, equipe.scores)