import os
import tempfile
import unittest
from services.sauvegarde import Sauvegarde


class TestVerifierSupportExterne(unittest.TestCase):
    def test_chemin_vide_renvoie_false(self):
        self.assertFalse(Sauvegarde().verifier_support_externe(""))

    def test_chemin_compose_d_espaces_renvoie_false(self):
        self.assertFalse(Sauvegarde().verifier_support_externe("   "))

    def test_chemin_inexistant_renvoie_false(self):
        self.assertFalse(Sauvegarde().verifier_support_externe("/chemin/qui/nexiste/pas"))

    def test_fichier_au_lieu_d_un_dossier_renvoie_false(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "fichier.txt")
            open(chemin, "w").close()
            self.assertFalse(Sauvegarde().verifier_support_externe(chemin))

    def test_dossier_accessible_en_ecriture_renvoie_true(self):
        with tempfile.TemporaryDirectory() as dossier:
            self.assertTrue(Sauvegarde().verifier_support_externe(dossier))


if __name__ == "__main__":
    unittest.main()
