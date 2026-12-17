"""Sert une version du modele du registre MLflow local, avec le meme format qu'Azure ML
(parcours B).
Usage : python local/servir.py VERSION PORT      (ex. : python local/servir.py 1 5011)"""
import sys

import mlflow.pyfunc
import pandas as pd
import uvicorn
from fastapi import FastAPI

VERSION, PORT = sys.argv[1], int(sys.argv[2])
modele = mlflow.pyfunc.load_model(f"models:/detection-fraude/{VERSION}")   # charge une seule fois
app = FastAPI(title=f"detection-fraude v{VERSION}")


@app.get("/health")
def health():
    return {"statut": "ok", "version_modele": VERSION}


@app.post("/score")
def score(corps: dict):
    entree = corps["input_data"]                     # meme format qu'un endpoint Azure ML
    X = pd.DataFrame(entree["data"], columns=entree["columns"])
    return modele.predict(X).tolist()                # [[P(normale), P(fraude)], ...]


uvicorn.run(app, host="127.0.0.1", port=PORT)
