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