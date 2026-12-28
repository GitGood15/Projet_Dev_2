import os
import tempfile
import unittest
from services.sauvegarde import Sauvegarde


class TestImporterDonnees(unittest.TestCase):
    def test_fichier_existant_renvoie_son_contenu(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "sauvegarde.json")
            with open(chemin, "w", encoding="utf-8") as f:
                f.write('{"nom": "Test"}')
            self.assertEqual(Sauvegarde().importer_donnees(chemin), '{"nom": "Test"}')

    def test_fichier_inexistant_renvoie_une_erreur(self):
        with self.assertRaises(FileNotFoundError):
            Sauvegarde().importer_donnees("/chemin/qui/nexiste/pas.json")

    def test_chemin_vide_renvoie_une_erreur(self):
        with self.assertRaises(FileNotFoundError):
            Sauvegarde().importer_donnees("")

    def test_dossier_au_lieu_de_fichier_renvoie_une_erreur(self):
        with tempfile.TemporaryDirectory() as dossier:
            with self.assertRaises(FileNotFoundError):
                Sauvegarde().importer_donnees(dossier)

    def test_contenu_utf8_est_lu_correctement(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "sauvegarde.json")
            with open(chemin, "w", encoding="utf-8") as f:
                f.write('{"nom": "Le Comptoir des Curieux é"}')
            self.assertIn("é", Sauvegarde().importer_donnees(chemin))


if __name__ == "__main__":
    unittest.main()
