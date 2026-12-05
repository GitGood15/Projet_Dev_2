import os
import tempfile
import unittest

from services.sauvegarde import Sauvegarde
from models.score import Score

class TestCalculerScoreMiser(unittest.TestCase):
    def test_mise_correcte_ajoute_la_mise(self):
        s = Score()
        self.assertEqual(s.calculer_score_miser(True, 4), 4)
        self.assertEqual(s.mise, 4)
        self.assertTrue(s.bonne_reponse_mise)

    def test_mise_incorrecte_retranche_la_mise(self):
        s = Score()
        self.assertEqual(s.calculer_score_miser(False, 3), -3)
        self.assertFalse(s.bonne_reponse_mise)

    def test_points_precedents_sont_ignores(self):
        s = Score(10)
        self.assertEqual(s.calculer_score_miser(True, 2), 2)

    def test_bornes_1_et_5_sont_acceptees(self):
        for mise in (1, 5):
            with self.subTest(mise=mise):
                self.assertEqual(Score().calculer_score_miser(True, mise), mise)

    def test_mise_hors_bornes_renvoie_une_erreur_sans_modifier_le_score(self):
        for mise in (0, 6):
            with self.subTest(mise=mise):
                s = Score(10)
                with self.assertRaises(ValueError):
                    s.calculer_score_miser(True, mise)
                self.assertEqual(s.points_base, 10)
                self.assertEqual(s.mise, 0)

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
