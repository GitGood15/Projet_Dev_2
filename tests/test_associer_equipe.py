import unittest
from models.capitaine import Capitaine
from models.equipe import Equipe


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


if __name__ == "__main__":
    unittest.main()
