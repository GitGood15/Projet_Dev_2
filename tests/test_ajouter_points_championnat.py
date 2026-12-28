import unittest
from models.capitaine import Capitaine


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


if __name__ == "__main__":
    unittest.main()
