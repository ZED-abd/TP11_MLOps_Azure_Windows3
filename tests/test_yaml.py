"""Rejouer la vérification hors ligne du TP, sans modifier les YAML du dépôt."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ValidationAzureML(unittest.TestCase):
    def verifier(self, dossier, code):
        resultat = subprocess.run(
            [sys.executable, str(ROOT / "verifier_yaml.py")],
            cwd=dossier, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(resultat.returncode, code, resultat.stdout + resultat.stderr)
        return resultat.stdout

    def test_ressources_valides(self):
        sortie = self.verifier(ROOT, 0)
        self.assertEqual(sortie.count(" OK "), 8, sortie)

    def test_deux_erreurs_du_sujet(self):
        with TemporaryDirectory() as dossier:
            copie = Path(dossier)
            shutil.copytree(ROOT / "azure", copie / "azure")
            shutil.copytree(ROOT / "src", copie / "src")
            (copie / "data").mkdir()
            (copie / "data/transactions.csv").touch()
            for nom, avant, apres in (
                ("compute.yml", "min_instances:", "min_instance:"),
                ("deploy-bleu.yml", "instance_count: 1", "instance_count: deux"),
            ):
                fichier = copie / "azure" / nom
                texte = fichier.read_text(encoding="utf-8")
                self.assertIn(avant, texte)
                fichier.write_text(texte.replace(avant, apres), encoding="utf-8")
            sortie = self.verifier(copie, 1)
            self.assertEqual(sortie.count("ERREUR"), 2, sortie)
            self.assertRegex(sortie, r"compute\.yml\s+ERREUR\s+champ inconnu : min_instance\b")
            self.assertRegex(sortie, r"deploy-bleu\.yml\s+ERREUR\s+instance_count\b")
