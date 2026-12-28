import random

from models.equipe import Equipe
from models.manche import Manche
from models.question import Question
from models.soiree_quiz import SoireeQuiz

class Partie:


    def __init__(self, soiree: SoireeQuiz, manche: Manche, banque: list[Question]):
        self.__soiree = soiree 
        self.__manche = manche 
        self.__tirer_questions(banque)
        self.__index = 0
        self.__reponse_visible = False
        self.__gagnantes =[set() for _ in self.__manche.questions]

    def __tirer_questions(self, banque: list[Question]) -> None:

        manquantes = self.__soiree.nb_questions_par_manche - len(self.__manche.questions)
        if manquantes <= 0:
            return
        
        disponibles = [q for q in banque if q.est_disponible(self.__soiree.date)]
        if len(disponibles) < manquantes:
            raise ValueError("Il n'y a plus assez de questions disponibles.")
        for question in random.sample(disponibles, manquantes):
            self.__manche.poser_question(question, self.__soiree.date)

    def a_juste(self, equipe: Equipe) -> bool:
        return equipe.id in self.__gagnantes[self.__index]


    def basculer_equipe(self, equipe: Equipe) -> None:
        if self.a_juste(equipe):
            self.__gagnantes[self.__index].remove(equipe.id)
        else:
            self.__gagnantes[self.__index].add(equipe.id)


    def points(self, equipe: Equipe) -> int:
        total = 0
        for case in self.__gagnantes:
            if equipe.id in case:
                total += 1
        return total

    def reveler_reponse(self) -> None:
        self.__reponse_visible = True

    def question_suivante(self) -> None:
        if self.est_derniere_question:
            raise ValueError("C'était la dernière question de la manche.")
        self.__index += 1
        self.__reponse_visible = False

    def question_precedente(self) -> None:
        if self.__index == 0:
            raise ValueError("C'est déjà la première question.")
        self.__index -= 1
        self.__reponse_visible = True 
    
    
    def terminer(self) -> None:
        if self.__manche.scores:
            raise ValueError("les scores de la manche sont déjà saisis")
        for equipe in self.__soiree.equipes:
            self.__soiree.enregistrer_score_equipe(equipe, self.__manche.numero, self.points(equipe))


    @staticmethod
    def prochaine_manche(soiree: SoireeQuiz) -> Manche | None:
        for manche in soiree.manches:
            if not manche.scores and not manche.est_a_miser and not manche.est_eclaire:
                return manche
        return None


    @property
    def soiree(self) -> SoireeQuiz:
        return self.__soiree

    @property
    def manche(self) -> Manche:
        return self.__manche

    @property
    def question(self) -> Question:
        "question en cours de la partie"
        return self.__manche.questions[self.__index]

    @property
    def numero_question(self) -> int:
        return self.__index + 1

    @property
    def nb_questions(self) -> int:
        return len(self.__gagnantes)

    @property
    def reponse_visible(self) -> bool:
        return self.__reponse_visible

    @property
    def est_derniere_question(self) -> bool:
        return self.numero_question == self.nb_questions