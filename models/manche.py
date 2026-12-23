from models.equipe import Equipe
from models.score import Score

class Manche:
    def __init__(self, numero : int, est_a_miser : bool, est_eclaire: bool = False, 
                 equipes_qualifiees_ids: list[str] | None = None):
        if numero < 1:
            raise ValueError("Le numéro de la manche doit être supérieur ou égal à 1.")
        if est_a_miser and est_eclaire:
            raise ValueError("Une manche ne peut pas être à miser et éclaire en même temps.")
        self.__numero = numero
        self.__est_a_miser = est_a_miser
        self.__est_eclaire = est_eclaire
        self.__equipes_qualifiees_ids = list(equipes_qualifiees_ids or [])
        
        self.__scores = []
        self.__questions = []
        
    @property
    def numero(self) -> int:
        return self.__numero
    
    @property
    def est_a_miser(self) -> bool:
        return self.__est_a_miser
    
    @property
    def scores(self) -> list:
        return list(self.__scores)

    @property
    def questions(self) -> list:
        return list(self.__questions)
        
    @property
    def est_eclaire(self) -> bool:
        return self.__est_eclaire

    @property
    def equipes_qualifiees_ids(self) -> list[str]:
        return list(self.__equipes_qualifiees_ids)
    
    def definir_est_a_miser(self, est_a_miser: bool) -> None:
        """Désigne ou retire cette manche comme manche à miser."""
        self.__est_a_miser = est_a_miser

    def score_pour(self, e: Equipe):
        """Retourne le score déjà encodé pour cette équipe, s'il existe."""
        if e is None:
            return None
        for score in self.__scores:
            if score in e.scores:
                return score
        return None

    def poser_question(self, question, date_soiree) -> None:
        """Associe une question à la manche et bloque sa réutilisation pendant un an."""
        if question is None:
            raise ValueError("La question ne peut pas être nulle.")
        if any(q.id == question.id for q in self.__questions):
            raise ValueError("Cette question est déjà posée dans cette manche.")
        if not question.est_disponible(date_soiree):
            raise ValueError("Cette question ne peut pas être reposée avant un an.")
        question.marquer_utilisee(date_soiree)
        self.__questions.append(question)

    def lier_question(self, question) -> None:
        """Rattache une question déjà enregistrée, sans modifier sa date d'utilisation."""
        if question is not None and all(q.id != question.id for q in self.__questions):
            self.__questions.append(question)

    def enregistrer_score(self, e: Equipe, pts: int, mise: int, correcte: bool) -> Score:
        if e is None:
            raise ValueError("L'équipe ne peut pas être nulle.")
        if self.__est_eclaire:
            raise ValueError("Utilisez enregistrer_reponse_eclaire pour cette manche.")
        if self.score_pour(e) is not None:
            raise ValueError(
                "Un score est déjà encodé pour cette équipe sur cette manche. Modifiez le score existant."
            )

        if self.__est_a_miser:
            score = Score(0, mise, correcte)
            score.calculer_score_miser(correcte, mise)
        else:
            if pts < 0:
                raise ValueError("Dans une manche classique, le score ne peut pas être négatif.")
            score = Score(pts, 0, correcte)

        self.__scores.append(score)
        e.ajouter_score(score)
        return score

    def definir_equipes_qualifiees(self, equipes: list[Equipe]) -> None:
        if not self.__est_eclaire:
            raise ValueError("Cette manche n'est pas une manche éclaire.")
        if self.__equipes_qualifiees_ids:
            raise ValueError("Les équipes qualifiées sont déjà fixées.")
        if not equipes or len(equipes) > 3:
            raise ValueError("La manche éclaire doit compter entre une et trois équipes qualifiées.")
        self.__equipes_qualifiees_ids = [e.id for e in equipes]

    def est_qualifiee(self, equipe: Equipe) -> bool:
        return equipe is not None and equipe.id in self.__equipes_qualifiees_ids

    def enregistrer_reponse_eclaire(self, equipe: Equipe, correcte: bool) -> Score:
        """Ajoute les points d'une réponse éclaire, sans limiter les réponses par équipe."""
        if not self.__est_eclaire:
            raise ValueError("Cette manche n'est pas une manche éclaire.")
        if not self.est_qualifiee(equipe):
            raise ValueError("Seules les équipes qualifiées peuvent répondre à la manche éclaire.")
        score = Score(2 if correcte else -1, 0, correcte)
        self.__scores.append(score)
        equipe.ajouter_score(score)
        return score
