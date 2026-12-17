"""Repartiteur local : joue le role du point de terminaison Azure ML (parcours B).
Il relit local/trafic.json a chaque requete et envoie chaque appel au deploiement bleu ou vert.
Usage : python local/routeur.py      (ecoute sur le port 5010)"""
import json
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

DEPLOIEMENTS = {"bleu": "http://127.0.0.1:5011", "vert": "http://127.0.0.1:5012"}


class Routeur(BaseHTTPRequestHandler):
    def do_POST(self):
        with open("local/trafic.json") as f:
            trafic = json.load(f)                            # relu a chaque appel
        noms = [n for n in DEPLOIEMENTS if trafic.get(n, 0) > 0]
        nom = random.choices(noms, weights=[trafic[n] for n in noms])[0]
        if self.headers.get("azureml-model-deployment") in DEPLOIEMENTS:   # deploiement force
            nom = self.headers["azureml-model-deployment"]
        corps = self.rfile.read(int(self.headers["Content-Length"]))
        debut = time.perf_counter()
        r = requests.post(DEPLOIEMENTS[nom] + "/score", data=corps, timeout=10,
                          headers={"Content-Type": "application/json"})
        duree = (time.perf_counter() - debut) * 1000
        print(f"{nom:4} {r.status_code} {duree:6.1f} ms", flush=True)   # le journal
        self.send_response(r.status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("azureml-model-deployment", nom)    # meme en-tete qu'Azure ML
        self.end_headers()
        self.wfile.write(r.content)

    def log_message(self, *args):                            # pas de journal HTTP par defaut
        pass


print("repartiteur sur le port 5010, deploiements :", DEPLOIEMENTS, flush=True)
ThreadingHTTPServer(("127.0.0.1", 5010), Routeur).serve_forever()
