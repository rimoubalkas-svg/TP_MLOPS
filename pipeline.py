"""
pipeline.py - orchestration MLOps du TP2
Enchaine preparer -> entrainer -> evaluer sous MLflow (runs imbriques),
puis enregistre le modele dans le registry SI le F1 >= seuil_f1.
"""

import sys
import subprocess
import json
import yaml
import joblib
import mlflow
import mlflow.sklearn


# ---------------------------------------------------------------------------
# 1. Parametres
# ---------------------------------------------------------------------------
# encoding="utf-8-sig" pour ignorer un eventuel BOM UTF-8 (bug classique sous
# Windows PowerShell 5.1 avec Set-Content -Encoding UTF8)
with open("params.yaml", encoding="utf-8-sig") as f:
    P = yaml.safe_load(f)

print("Interpreteur parent :", sys.executable)          # diagnostic


# ---------------------------------------------------------------------------
# 2. Configuration MLflow
# ---------------------------------------------------------------------------
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp2-pipeline")


# ---------------------------------------------------------------------------
# 3. Run parent + runs enfants
# ---------------------------------------------------------------------------
with mlflow.start_run(run_name="pipeline"):

    for etape in ["preparer", "entrainer", "evaluer"]:
        with mlflow.start_run(run_name=etape, nested=True):
            print(f"  -> execution de src/{etape}.py")
            # IMPORTANT : sys.executable = le python du venv courant
            subprocess.run(
                [sys.executable, f"src/{etape}.py"],
                check=True,
            )

    # -----------------------------------------------------------------------
    # 4. Metriques + artefacts
    # -----------------------------------------------------------------------
    with open("reports/metrics.json", encoding="utf-8") as f:
        mets = json.load(f)

    mlflow.log_params({**P["preparation"], **P["entrainement"]})
    mlflow.log_metrics(mets)
    mlflow.log_artifact("reports/confusion.png")

    # -----------------------------------------------------------------------
    # 5. Regle de validation : on n'enregistre que si F1 >= seuil
    # -----------------------------------------------------------------------
    seuil = P["validation"]["seuil_f1"]

    if mets["f1"] >= seuil:
        mlflow.sklearn.log_model(
            joblib.load("models/model.pkl"),
            name="model",
            registered_model_name="fraude-tp2",
            serialization_format="pickle",       # evite les soucis de skops trust
        )
        print(f"modele accepte (F1 {mets['f1']} >= {seuil}) et enregistre")
    else:
        mlflow.set_tag("statut", "refuse")
        raise SystemExit(f"modele refuse : F1 {mets['f1']} < seuil {seuil}")