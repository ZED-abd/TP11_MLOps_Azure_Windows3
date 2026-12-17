"""Verifie les fichiers YAML du dossier azure/ avec le SDK Azure ML, sans compte ni connexion.
Usage : python verifier_yaml.py"""
import logging
import re

logging.disable(logging.WARNING)                             # masque les avis "experimental"
from azure.ai.ml import (load_compute, load_data, load_environment, load_job,  # noqa: E402
                         load_online_deployment, load_online_endpoint)

FICHIERS = [("compute.yml", load_compute, "name size min_instances max_instances"),
            ("data.yml", load_data, "name version type"),
            ("env.yml", load_environment, "name version image"),
            ("job.yml", load_job, "type compute environment experiment_name"),
            ("job-v2.yml", load_job, "display_name max_depth"),
            ("endpoint.yml", load_online_endpoint, "name auth_mode"),
            ("deploy-bleu.yml", load_online_deployment, "name model instance_type instance_count"),
            ("deploy-vert.yml", load_online_deployment, "name model instance_type instance_count")]


def raison(texte):                                           # resume l'erreur du SDK en une ligne
    champ = re.search(r'"(\w+)":\s*\[\s*"Unknown field', texte)
    valeur = re.search(r"Value '([^']+)' passed is not in set \[([^\]]+)\]", texte.replace("\\", ""))
    if champ:
        return f"champ inconnu : {champ.group(1)}"
    if valeur:
        return f"valeur '{valeur.group(1)}' refusee, attendu : {valeur.group(2)}"
    autre = re.search(r'"(\w+)":\s*\[\s*"([^"]+)"', texte)        # ex. "Not a valid integer."
    if autre:
        return f"{autre.group(1)} : {autre.group(2)}"
    return texte.splitlines()[0][:100]


def lire(objet, champ):
    if champ == "max_depth":                                 # hyperparametre lu dans inputs
        return objet._to_dict()["inputs"]["max_depth"]
    return getattr(objet, champ)


erreurs = 0
for fichier, charger, champs in FICHIERS:
    try:
        objet = charger(source=f"azure/{fichier}")
        valeurs = "  ".join(f"{c}={lire(objet, c)}" for c in champs.split())
        print(f"{fichier:16} OK      {valeurs}")
    except Exception as e:                                   # faute de frappe, champ inconnu...
        erreurs += 1
        print(f"{fichier:16} ERREUR  {raison(str(e))}")
print("aucune erreur : vous pouvez lancer les commandes az ml" if erreurs == 0
      else f"{erreurs} fichier(s) a corriger AVANT toute commande az ml (rien n'a ete facture)")

if erreurs:
    raise SystemExit(1)
