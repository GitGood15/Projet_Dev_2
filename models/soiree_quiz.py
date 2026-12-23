from datetime import date
from models.equipe import Equipe
from models.manche import Manche


class SoireeQuiz:
    def __init__(self, date_soiree: date, nb_manches: int, nb_questions_par_manche: int, en_cours: bool = True):
        if nb_manches < 1:
            raise ValueError("Une soirée doit comporter au moins 1 manche.")
        if nb_questions_par_manche < 1:
            raise ValueError("Une manche doit comporter au moins 1 question.")

        self.__date = date_soiree
        self.__nb_manches = nb_manches
        self.__nb_questions_par_manche = nb_questions_par_manche
        self.__en_cours = en_cours


        self.__manches = []
        self.__equipes = []

    @property
    def date(self) -> date:
        return self.__date

    @property
    def nb_manches(self) -> int:
        return self.__nb_manches

    @property
    def nb_questions_par_manche(self) -> int:
        return self.__nb_questions_par_manche

    @property
    def en_cours(self) -> bool:
        return self.__en_cours

    @property
    def manches(self) -> list:
        return list(self.__manches)

    @property
    def equipes(self) -> list:
        return list(self.__equipes)

    @classmethod
    def creer_soiree(cls, date_soiree: date, nb_manches: int, nb_questions: int) -> 'SoireeQuiz':
        """Méthode statique de fabrique d'une soirée quiz."""
        return cls(date_soiree, nb_manches, nb_questions, True)

    def inscrire_equipe(self, e: Equipe) -> None:
        """Inscrit une équipe à la soirée en empêchant les doublons."""
        if e is None:
            raise ValueError("L'équipe ne peut pas être nulle.")

        for equipe_existante in self.__equipes:
            if equipe_existante.id == e.id or equipe_existante.capitaine.id == e.capitaine.id:
                raise ValueError("Cette équipe ou ce capitaine est déjà inscrit à la soirée.")

        self.__equipes.append(e)

    def ajouter_manche(self, m: Manche) -> None:
        """Ajoute une manche à la soirée."""
        if m is None:
            raise ValueError("La manche ne peut pas être nulle.")
        if len(self.__manches) >= self.__nb_manches:
            raise ValueError("Le nombre maximum de manches configuré pour la soirée est atteint.")
        if m.est_eclaire and len(self.__manches) != self.__nb_manches - 1:
            raise ValueError("La manche éclaire doit être la dernière manche de la soirée.")
        if self.__manches and self.__manches[-1].est_eclaire:
            raise ValueError("Aucune manche ne peut être ajoutée après la manche éclaire.")
        
        self.__manches.append(m)

    def preparer_manche_eclaire(self) -> tuple[Manche, list[Equipe]]:
        """Fixe les trois premières équipes après la fin des manches précédentes."""
        if not self.__manches or not self.__manches[-1].est_eclaire:
            raise ValueError("La dernière manche de cette soirée n'est pas une manche éclaire.")
        manche = self.__manches[-1]
        if not self.__equipes:
            raise ValueError("Aucune équipe n'est inscrite à cette soirée.")
        for precedente in self.__manches[:-1]:
            if any(precedente.score_pour(equipe) is None for equipe in self.__equipes):
                raise ValueError(
                    f"Les scores de la manche {precedente.numero} doivent être saisis avant la manche éclaire."
                )
        if not manche.equipes_qualifiees_ids:
            qualifies = self.calculer_classement_soiree()[:3]
            manche.definir_equipes_qualifiees(qualifies)
        equipes_par_id = {e.id: e for e in self.__equipes}
        qualifies = [equipes_par_id[eid] for eid in manche.equipes_qualifiees_ids
                     if eid in equipes_par_id]
        return manche, qualifies
        
    def definir_manche_a_miser(self, numero: int) -> Manche:
        """Une seule manche à miser par soirée. Les mises déjà jouées ne sont pas déplacées."""
        cible = next((m for m in self.__manches if m.numero == numero), None)
        if cible is None:
            raise ValueError(f"La manche numéro {numero} n'existe pas dans cette soirée.")
        if cible.est_eclaire:
            raise ValueError("La manche éclaire ne peut pas être une manche à miser.")
        
        for manche in self.__manches:
            if manche is not cible and manche.est_a_miser:
                if manche.scores:
                    raise ValueError(
                        f"La manche {manche.numero} est déjà la manche à miser et des mises y sont enregistrées."
                    )
                manche.definir_est_a_miser(False)
        cible.definir_est_a_miser(True)
        return cible

    def obtenir_manche(self, manche_num: int) -> Manche:
        manche = next((m for m in self.__manches if m.numero == manche_num), None)
        if manche is None:
            raise ValueError(f"La manche numéro {manche_num} n'existe pas dans cette soirée.")
        return manche

    def enregistrer_score_equipe(self, e: Equipe, manche_num: int, pts: int) -> None:
        """Enregistre le score d'une équipe pour une manche donnée."""
        if e not in self.__equipes:
            raise ValueError("L'équipe n'est pas inscrite à cette soirée.")

        manche_cible = self.obtenir_manche(manche_num)
        if manche_cible.est_eclaire:
            raise ValueError("Enregistrez les réponses de la manche éclaire avec le buzzer.")
        if manche_cible.est_a_miser:
            raise ValueError("Cette manche est une manche à miser : encodez la mise, pas un score classique.")
        if pts < 0 or pts > self.__nb_questions_par_manche:
            raise ValueError(
                f"Un score de manche classique doit être compris entre 0 et {self.__nb_questions_par_manche}."
            )

        manche_cible.enregistrer_score(e, pts, 0, True)

    def modifier_score_equipe(self, e: Equipe, manche_num: int, nouveaux_pts: int) -> None:
        """Corrige un score déjà encodé et met à jour le classement."""
        if e not in self.__equipes:
            raise ValueError("L'équipe n'est pas inscrite à cette soirée.")

        manche_cible = self.obtenir_manche(manche_num)
        if manche_cible.est_eclaire:
            raise ValueError("Les réponses de la manche éclaire ne se corrigent pas comme un score classique.")
        if not manche_cible.est_a_miser and (
            nouveaux_pts < 0 or nouveaux_pts > self.__nb_questions_par_manche
        ):
            raise ValueError(
                f"Un score de manche classique doit être compris entre 0 et {self.__nb_questions_par_manche}."
            )

        score_trouve = manche_cible.score_pour(e)
        if score_trouve is None:
            raise ValueError("Aucun score n'a encore été encodé pour cette équipe sur cette manche.")

        score_trouve.modifier_points(nouveaux_pts)

    def calculer_classement_soiree(self) -> list:
        """Calcule le classement selon les points cumulés et le départage subsidiaire."""
        return sorted(
            self.__equipes,
            key=lambda eq: (eq.calculer_score_total(), eq.vainqueur_subsidiaire),
            reverse=True
        )

    def departager_egalite(self, e1: Equipe, e2: Equipe, gagnante: Equipe) -> None:
        """Départage deux équipes ex æquo via la question subsidiaire."""
        if e1 not in self.__equipes or e2 not in self.__equipes:
            raise ValueError("Les deux équipes doivent participer à cette soirée.")
        if e1.calculer_score_total() != e2.calculer_score_total():
            raise ValueError("Les deux équipes ne sont pas à égalité de points.")
        if gagnante not in (e1, e2):
            raise ValueError("L'équipe gagnante doit être l'une des deux équipes à égalité.")

        e1.definir_vainqueur_subsidiaire(gagnante == e1)
        e2.definir_vainqueur_subsidiaire(gagnante == e2)

    def correspond_critere(self, critere: str, valeur: str) -> bool:
        """Vérifie si la soirée correspond à un critère de recherche."""
        crit = critere.strip().lower()
        val = valeur.strip().lower()

        if crit == "date":
            date_iso = self.__date.isoformat()
            date_fr = self.__date.strftime("%d/%m/%Y")
            return val in date_iso or val in date_fr

        if crit == "equipe":
            return any(val in eq.nom_soiree.lower() for eq in self.__equipes)

        if crit == "capitaine":
            for eq in self.__equipes:
                cap = eq.capitaine
                nom_complet = f"{cap.prenom} {cap.nom}".lower()
                if val in cap.nom.lower() or val in cap.prenom.lower() or val in nom_complet:
                    return True
            return False

        return False

    def obtenir_classement_detaille(self) -> list:
        """Retourne la liste des scores de toutes les équipes classées."""
        scores_detailles = []
        for eq in self.calculer_classement_soiree():
            scores_detailles.extend(eq.scores)
        return scores_detailles

    def cloturer_soiree(self) -> None:
        """Clôture la soirée et attribue les points de championnat aux capitaines."""
        if not self.__en_cours:
            raise ValueError("Cette soirée est déjà clôturée.")

        self.__en_cours = False
        classement_final = self.calculer_classement_soiree()

        for rang, eq in enumerate(classement_final):
            points_championnat = max(5, 20 - 2 * rang)
            eq.capitaine.ajouter_points_championnat(points_championnat)
