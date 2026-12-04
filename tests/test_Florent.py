import unittest

from models.capitaine import Capitaine
from models.equipe import Equipe
from models.championnat_annuel import ChampionnatAnnuel


# Fonction utilitaire pour créer un capitaine avec ses points
def creer_capitaine(nom, points):
    cap = Capitaine(nom, "Prénom", "0470000000")
    for pts in points:
        cap.ajouter_points_championnat(pts)
    return cap


class TestAjouterPointsChampionnat(unittest.TestCase):
    def setUp(self):
        # Création d'un capitaine utilisé dans chaque test
        self.capitaine = Capitaine("Dupont", "Jean", "0470000000")

    def test_points_positifs_sont_ajoutes(self):
        self.capitaine.ajouter_points_championnat(12)
        self.assertEqual(self.capitaine.points_soirees, [12])

    def test_zero_point_est_ignore(self):
        self.capitaine.ajouter_points_championnat(0)
        self.assertEqual(self.capitaine.points_soirees, [])

    def test_points_negatifs_sont_ignores(self):
        self.capitaine.ajouter_points_championnat(-4)
        self.assertEqual(self.capitaine.points_soirees, [])

    def test_ordre_d_ajout_est_conserve(self):
        self.capitaine.ajouter_points_championnat(5)
        self.capitaine.ajouter_points_championnat(8)
        self.assertEqual(self.capitaine.points_soirees, [5, 8])

    def test_valeur_ignoree_ne_modifie_pas_l_historique(self):
        self.capitaine.ajouter_points_championnat(5)
        self.capitaine.ajouter_points_championnat(0)
        self.assertEqual(self.capitaine.points_soirees, [5])


class TestAssocierEquipe(unittest.TestCase):
    def setUp(self):
        self.capitaine = Capitaine("Dupont", "Jean", "0470000000")
        self.capitaine.ajouter_points_championnat(12)
        self.equipe = Equipe("Les Curieux", 4, self.capitaine)

    def test_equipe_valide_ne_leve_pas_d_erreur(self):
        # Vérifie qu'une équipe valide peut être associée
        self.capitaine.associer_equipe(self.equipe)

    def test_equipe_none_renvoie_une_erreur(self):
        # Une équipe vide ne peut pas être associée
        with self.assertRaises(ValueError):
            self.capitaine.associer_equipe(None)

    def test_equipe_valide_ne_modifie_pas_les_points(self):
        self.capitaine.associer_equipe(self.equipe)
        self.assertEqual(self.capitaine.points_soirees, [12])

    def test_equipe_reste_liee_au_meme_capitaine(self):
        self.capitaine.associer_equipe(self.equipe)
        self.assertIs(self.equipe.capitaine, self.capitaine)


class TestCalculerClassementAnnuel(unittest.TestCase):
    def test_classement_par_points_top10_decroissants(self):
        # Création de trois capitaines avec des scores différents
        a = creer_capitaine("A", [10, 10])    # Total : 20
        b = creer_capitaine("B", [15])        # Total : 15
        c = creer_capitaine("C", [5, 5, 5])  # Total : 15
        champ = ChampionnatAnnuel(2026, [b, c, a])
        self.assertEqual(champ.calculer_classement_annuel(), [a, b, c])

    def test_aucun_capitaine_renvoie_liste_vide(self):
        # Vérifie le cas où aucun capitaine n'est inscrit
        self.assertEqual(ChampionnatAnnuel(2026).calculer_classement_annuel(), [])

    def test_egalite_conserve_l_ordre_d_origine(self):
        # En cas d'égalité, l'ordre de départ doit être conservé
        c = creer_capitaine("C", [15])
        b = creer_capitaine("B", [15])
        champ = ChampionnatAnnuel(2026, [c, b])
        self.assertEqual(champ.calculer_classement_annuel(), [c, b])

    def test_seuls_les_10_meilleurs_resultats_comptent(self):
        # Les points au-delà des 10 meilleurs résultats ne comptent pas
        a = creer_capitaine("A", [1] * 12)    # Top 10 = 10
        b = creer_capitaine("B", [11])        # Top 10 = 11
        champ = ChampionnatAnnuel(2026, [a, b])
        self.assertEqual(champ.calculer_classement_annuel(), [b, a])

    def test_liste_des_capitaines_non_modifiee(self):
        # Vérifie que le calcul du classement ne change pas la liste originale
        a = creer_capitaine("A", [10, 10])
        b = creer_capitaine("B", [15])
        champ = ChampionnatAnnuel(2026, [b, a])
        champ.calculer_classement_annuel()
        self.assertEqual(champ.capitaines, [b, a])


if __name__ == "__main__":
    unittest.main()