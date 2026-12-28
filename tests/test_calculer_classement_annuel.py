import unittest
from models.capitaine import Capitaine
from models.championnat_annuel import ChampionnatAnnuel


def creer_capitaine(nom, points):
    cap = Capitaine(nom, "Prénom", "0470000000")
    for pts in points:
        cap.ajouter_points_championnat(pts)
    return cap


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
