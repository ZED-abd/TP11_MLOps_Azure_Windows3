"""Entrainement du modele de fraude : le meme script sur Azure ML (parcours A) et en local
(parcours B). Azure  : python pipeline_azure.py --data CHEMIN --sortie_modele DOSSIER   (fournis par job.yml)
Local  : python src/pipeline_azure.py --data data/transactions.csv --nom_registre detection-fraude"""
import argparse

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

p = argparse.ArgumentParser()
p.add_argument("--data", type=str, required=True)            # le jeu de donnees transactions
p.add_argument("--n_estimators", type=int, default=300)
p.add_argument("--max_depth", type=int, default=12)
p.add_argument("--sortie_modele", type=str, default=None)    # parcours A : sortie du job
p.add_argument("--nom_registre", type=str, default=None)     # parcours B : registre MLflow local
a = p.parse_args()

df = pd.read_csv(a.data)
X, y = df.drop(columns="fraude"), df["fraude"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)   # decoupage du TP02

m = RandomForestClassifier(n_estimators=a.n_estimators, max_depth=a.max_depth,
                           random_state=42).fit(Xtr, ytr)
pred = m.predict(Xte)
benali = pd.DataFrame([{"montant": 1800.0, "anciennete": 30, "freq_24h": 4, "nuit": 1}])
p_benali = float(m.predict_proba(benali)[0, 1])
options = dict(input_example=Xte[:3],
               pyfunc_predict_fn="predict_proba",            # le service renverra les probabilites
               skops_trusted_types=["sklearn.tree._tree.Tree"])

with mlflow.start_run():                                     # sur Azure : le run du job
    mlflow.log_params({"n_estimators": a.n_estimators, "max_depth": a.max_depth})
    mlflow.log_metrics({"f1": f1_score(yte, pred), "precision": precision_score(yte, pred),
                        "recall": recall_score(yte, pred), "proba_benali": p_benali})
    if a.sortie_modele:                                      # parcours A : dossier de sortie du job
        mlflow.sklearn.save_model(m, a.sortie_modele, **options)
    else:                                                    # parcours B : registre MLflow local
        mlflow.sklearn.log_model(m, name="model", registered_model_name=a.nom_registre,
                                 **options)

print("F1 =", round(f1_score(yte, pred), 4), "| proba Mme Benali =", round(p_benali, 4))
