import mlflow
import pandas as pd
from mlflow import MlflowClient

mlflow.set_tracking_uri("http://127.0.0.1:5000")
c = MlflowClient()

# Exemple d'entrée
X = pd.DataFrame([
    {
        "montant": 8500,
        "anciennete": 3,
        "freq_24h": 9,
        "nuit": 1
    }
])

# --- 1. Promouvoir la v2 en production ---
c.set_registered_model_alias("fraude", "production", "2")

print("Alias production :", c.get_model_version_by_alias("fraude", "production").version)

model = mlflow.pyfunc.load_model("models:/fraude@production")
print("v2 :", model.predict(X))


# --- 2. Retour arrière immédiat vers la v1 ---
c.set_registered_model_alias("fraude", "production", "1")

print("Alias production :", c.get_model_version_by_alias("fraude", "production").version)

model = mlflow.pyfunc.load_model("models:/fraude@production")
print("v1 :", model.predict(X))