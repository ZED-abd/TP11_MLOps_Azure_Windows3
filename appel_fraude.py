"""Envoie le dossier de Mme Benali N fois au point de terminaison et resume les reponses. Azure (A) : python appel_fraude.py URL_SCORING --cle CLE [--n 200] [--deploiement vert] [--montant -5]
Local (B) : python appel_fraude.py http://127.0.0.1:5010/score [--n 200]"""
import argparse
import collections
import statistics
import time

import requests

p = argparse.ArgumentParser()
p.add_argument("url")
p.add_argument("--cle", default=None)                        # cle du point de terminaison Azure
p.add_argument("--n", type=int, default=1)
p.add_argument("--deploiement", default=None)                # forcer bleu ou vert
p.add_argument("--montant", type=float, default=1800.0)      # pour tester une valeur absurde
a = p.parse_args()

entetes = {"Content-Type": "application/json"}
if a.cle:
    entetes["Authorization"] = f"Bearer {a.cle}"
if a.deploiement:
    entetes["azureml-model-deployment"] = a.deploiement
CORPS = {"input_data": {"columns": ["montant", "anciennete", "freq_24h", "nuit"],
                        "index": [0], "data": [[a.montant, 30, 4, 1]]}}   # montant : un nombre decimal

compte, durees = collections.Counter(), []
for _ in range(a.n):
    debut = time.perf_counter()
    r = requests.post(a.url, json=CORPS, headers=entetes, timeout=30)
    durees.append((time.perf_counter() - debut) * 1000)
    compte[(r.status_code, r.headers.get("azureml-model-deployment", "?"))] += 1
print("reponses (code, deploiement) :", dict(sorted(compte.items())))
if r.ok:
    print("probabilite de fraude de Mme Benali :", round(r.json()[0][1], 4))
else:
    print("derniere reponse :", r.status_code, r.text[:200])
print(f"latence vue du client : mediane {statistics.median(durees):.0f} ms sur {a.n} appel(s)")
