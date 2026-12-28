import unittest
from models.cafe import Cafe


class TestRechercherCapitaine(unittest.TestCase):
    def setUp(self):
        self.cafe = Cafe("Test")
        self.capitaine = self.cafe.creer_capitaine("Dupont", "Jean", "0470")

    def test_recherche_exacte_renvoie_le_capitaine(self):
        self.assertIs(self.cafe.rechercher_capitaine("Dupont", "Jean"), self.capitaine)

    def test_recherche_insensible_a_la_casse_et_aux_espaces(self):
        self.assertIs(self.cafe.rechercher_capitaine("  DUPONT ", " jean"), self.capitaine)

    def test_capitaine_absent_renvoie_none(self):
        self.assertIsNone(self.cafe.rechercher_capitaine("Martin", "Paul"))

    def test_nom_identique_prenom_different_renvoie_none(self):
        self.assertIsNone(self.cafe.rechercher_capitaine("Dupont", "Paul"))

    def test_cafe_sans_capitaine_renvoie_none(self):
        self.assertIsNone(Cafe("Vide").rechercher_capitaine("Dupont", "Jean"))


if __name__ == "__main__":
    unittest.main()
