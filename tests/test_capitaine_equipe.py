import unittest

from models.capitaine import Capitaine
from models.equipe import Equipe
from models.score import Score


def creer_capitaine(nom="Dupont", prenom="Jean"):
    return Capitaine(nom, prenom, "0470000000")


class TestCapitaine(unittest.TestCase):
    #Teste vérifiant si 2 Capitaine identique ont le même id 
    def test_id_genere_unique(self) -> None:
        self.assertNotEqual(creer_capitaine().id, creer_capitaine().id)

    #Teste vérifiant si les valeurs négative ne sont bien pas prises en compte
    def test_ajouter_points_ignore_les_valeurs_non_positives(self) -> None:
        cap = creer_capitaine()
        cap.ajouter_points_championnat(0)
        cap.ajouter_points_championnat(-4)
        cap.ajouter_points_championnat(12)
        self.assertEqual(cap.points_soirees, [12])

    #Teste vérifiant que c'est bien les 10 meilleurs resultat qui sont pris en compte
    def test_top10_additionne_les_10_meilleurs_resultats(self) -> None:
        cap = creer_capitaine()
        for pts in range(1, 13):  # 1 à 12
            cap.ajouter_points_championnat(pts)
        # 12 + 11 + ... + 3 = 75
        self.assertEqual(cap.calculer_points_top10(), 75)

    #Teste vérifiant le top 10 avec moins de 10 résultat
    def test_top10_avec_moins_de_10_resultats(self) -> None:
        cap = creer_capitaine()
        cap.ajouter_points_championnat(5)
        cap.ajouter_points_championnat(8)
        self.assertEqual(cap.calculer_points_top10(), 13)

    #Teste vérifiant que les points sont bien réinitialiser
    def test_reinitialiser_points_saison(self) -> None:
        cap = creer_capitaine()
        cap.ajouter_points_championnat(10)
        cap.reinitialiser_points_saison()
        self.assertEqual(cap.points_soirees, [])

    #Teste vérifiant que associer_equipe() lève bien une erreur si aucune equiupe n'est donnée lors de son appel
    def test_associer_equipe_none_leve_une_erreur(self) -> None:
        with self.assertRaises(ValueError):
            creer_capitaine().associer_equipe(None)


class TestEquipe(unittest.TestCase):
    #Teste vérifiant que le nom est bien nétoyer et que les autres valeurs entrées soit bien correspondantes aux valeurs enregistrées
    def test_creation_valide(self) -> None:
        cap = creer_capitaine()
        eq = Equipe("  Les Curieux  ", 4, cap)
        self.assertEqual(eq.nom_soiree, "Les Curieux")
        self.assertEqual(eq.nb_participants, 4)
        self.assertIs(eq.capitaine, cap)
        self.assertFalse(eq.vainqueur_subsidiaire)
        self.assertEqual(eq.scores, [])

    #Teste vérifiant que le nom d'une Equipe ne soit pas vide lors de sa création en levant une erreur
    def test_nom_vide_leve_une_erreur(self) -> None:
        with self.assertRaises(ValueError):
            Equipe("  ", 4, creer_capitaine())

    #Teste vérifiant la levée d'erreur lorsque qu'il n'y a pas de partiipant à la creation d'une Equipe
    def test_zero_participant_leve_une_erreur(self) -> None:
        with self.assertRaises(ValueError):
            Equipe("Les Curieux", 0, creer_capitaine())

    #Teste vérifiant que chaque objet Score dans scores d'Equipe sont bien diiférent
    def test_ajouter_score_ne_duplique_pas(self) -> None:
        eq = Equipe("Les Curieux", 4, creer_capitaine())
        score = Score(3)
        eq.ajouter_score(score)
        eq.ajouter_score(score)
        self.assertEqual(len(eq.scores), 1)

    #Teste vérifiant l'addition des scores des manches
    def test_calculer_score_total_additionne_les_manches(self) -> None:
        eq = Equipe("Les Curieux", 4, creer_capitaine())
        eq.ajouter_score(Score(4))
        eq.ajouter_score(Score(-2))
        eq.ajouter_score(Score(5))
        self.assertEqual(eq.calculer_score_total(), 7)

    #Teste vérifiant que Equipe.scores est inaccessible
    def test_scores_renvoie_une_copie(self) -> None:
        eq = Equipe("Les Curieux", 4, creer_capitaine())
        eq.scores.append(Score(9))
        self.assertEqual(eq.scores, [])

    #Teste vérifiant que definir_vainqueur_subsidiaire() modifie bien l'attribut en question
    def test_definir_vainqueur_subsidiaire(self) -> None:
        eq = Equipe("Les Curieux", 4, creer_capitaine())
        eq.definir_vainqueur_subsidiaire(True)
        self.assertTrue(eq.vainqueur_subsidiaire)
        eq.definir_vainqueur_subsidiaire(False)
        self.assertFalse(eq.vainqueur_subsidiaire)


if __name__ == "__main__":
    unittest.main()
