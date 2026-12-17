"""Vérifier la génération du jeu du TP dans un répertoire vide."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class GenerationDonnees(unittest.TestCase):
    def test_transactions_et_schema_de_prediction(self):
        requete = json.loads((ROOT / "requete.json").read_text(encoding="utf-8"))
        with TemporaryDirectory() as dossier:
            subprocess.run(
                [sys.executable, str(ROOT / "donnees.py")],
                cwd=dossier, check=True, timeout=60,
            )
            fichier = Path(dossier) / "data" / "transactions.csv"
            with fichier.open(encoding="utf-8", newline="") as flux:
                lecteur = csv.DictReader(flux)
                self.assertEqual(lecteur.fieldnames, [*requete["input_data"]["columns"], "fraude"])
                classes = [ligne["fraude"] for ligne in lecteur]

        self.assertEqual(len(classes), 5000)
        self.assertEqual(set(classes), {"0", "1"})
        self.assertEqual(classes.count("1"), 568)
