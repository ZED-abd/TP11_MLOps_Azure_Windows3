# TP11 · Détection de fraude avec MLflow et Azure ML

Ce projet entraîne deux forêts aléatoires sur 5 000 transactions synthétiques.
Le modèle bleu utilise une profondeur maximale de 12, le vert de 8. Tous deux
utilisent 300 arbres et le même échantillon de test. Les prédictions sont des
probabilités, dans l'ordre « normale, fraude ».

## Reproduire la partie commune sous Windows

Dans PowerShell, depuis la racine du dépôt, activer l'environnement Python
du module. Sur le poste du TP, il se trouve dans `..\..\.venv`.
Pour une installation séparée, utiliser Python 3.13 et installer les dépendances
avec `python -m pip install -r requirements.txt`.

```powershell
python donnees.py
python src/pipeline_azure.py --data data/transactions.csv --sortie_modele sorties/modele_v1
python verifier_yaml.py
python couts.py
```

Pour un nouvel entraînement, choisir un dossier de sortie vide. Le modèle est
exporté au format MLflow avec `predict_proba` et une signature d'entrée.
Les huit ressources de `azure/` sont vérifiées hors ligne. Le neuvième fichier,
`conda.yml`, décrit les dépendances de l'environnement référencé par `env.yml`.
Le contrôle de schéma ne réserve aucune machine.

## Vérifier une copie propre du dépôt

Après installation des dépendances, lancer `python -B -m unittest discover -s tests -v`.
Les tests régénèrent les données dans un dossier temporaire, vérifient les
5 000 transactions dont 568 fraudes et comparent les colonnes à `requete.json`.
Ils contrôlent aussi les huit configurations Azure ML et reproduisent les
deux erreurs du sujet sur des copies. Aucun abonnement Azure n'est requis.

Pour l'entraînement, `python donnees.py` crée automatiquement `data/` si nécessaire
et réécrit `transactions.csv`. Git conserve les [cinq captures du parcours B](bilan-tp11.md#captures-du-parcours-b).
Les données régénérées, les modèles, les journaux et le rendu nominatif restent locaux.

## Tester les deux versions en local

Depuis la racine du dépôt, ouvrir cinq terminaux avec le même environnement
actif. Dans le premier, démarrer le registre.

```powershell
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db
```

Dans le deuxième, enregistrer les modèles dans un registre neuf. Si les
versions 1 et 2 existent déjà, vérifier leur profondeur dans MLflow avant de
les réutiliser. Chaque nouvel entraînement crée une version supplémentaire.

```powershell
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
python src/pipeline_azure.py --data data/transactions.csv --nom_registre detection-fraude
python src/pipeline_azure.py --data data/transactions.csv --max_depth 8 --nom_registre detection-fraude
```

Dans les terminaux 3 et 4, définir la même variable `MLFLOW_TRACKING_URI`,
puis lancer respectivement `python local/servir.py 1 5011` et
`python local/servir.py 2 5012`. Dans le cinquième, exécuter
`python local/routeur.py`. Le routeur relit la répartition à chaque appel.

Dans le deuxième terminal, tester le bleu, la répartition 90/10, le vert forcé
et le retour au bleu.

```powershell
$url = "http://127.0.0.1:5010/score"
python appel_fraude.py $url --n 20
try {
    '{"bleu":90,"vert":10}' | Set-Content -Encoding ascii local/trafic.json
    python appel_fraude.py $url --n 200
    python appel_fraude.py $url --deploiement vert
} finally {
    '{"bleu":100,"vert":0}' | Set-Content -Encoding ascii local/trafic.json
}
python appel_fraude.py $url --n 20
python appel_fraude.py $url --montant -5
```

Arrêter le routeur, les deux serveurs puis MLflow avec Ctrl+C. Consulter le
[bilan](bilan-tp11.md) pour les mesures. Les coûts calculés correspondent
aux hypothèses du sujet. Les fichiers YAML de déploiement utilisent le gabarit
DS3_v2 du cours et nécessitent une vérification des quotas avant toute création.
Avant toute opération facturable, vérifier le solde et l'échéance dans
[Azure Éducation](https://portal.azure.com/#view/Microsoft_Azure_Education/EducationMenuBlade/~/overview).
Comparer le crédit restant au coût estimé dans la région retenue, en tenant
compte des frais qui ne sont pas encore affichés. La constante `CREDIT` de
`couts.py` représente le crédit initial du scénario pédagogique.
