import json
import mlflow
from pathlib import Path

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp8-explicabilite")

with open("reports/xai_metrics.json") as f:
    metrics = json.load(f)

with mlflow.start_run(run_name="xai-foret-v1"):

    fichiers = [
        "shap_global.png",
        "shap_benali.png",
        "shap_montant.png",
        "pdp_ice.png",
        "monotonie.png"
    ]

    for fichier in fichiers:
        chemin = Path("reports") / fichier
        if not chemin.exists():
            raise FileNotFoundError(f"Graphique manquant : {chemin}")

        mlflow.log_artifact(
            str(chemin),
            artifact_path="explications"
        )

    mlflow.log_metrics(metrics)
    mlflow.log_artifact("MODEL_CARD.md")
    mlflow.set_tag("revue", "a valider par le metier")

print("Explications et fiche modele journalisees !")
