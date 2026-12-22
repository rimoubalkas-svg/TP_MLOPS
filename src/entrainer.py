import yaml, os, pandas as pd, joblib
from sklearn.ensemble import RandomForestClassifier

with open("params.yaml", encoding="utf-8-sig") as f:          # utf-8-sig = BOM-proof
    p = yaml.safe_load(f)["entrainement"]

tr = pd.read_csv("data/prepare/train.csv")                    # entree : sortie de l'etape 1
X, y = tr.drop(columns="fraude"), tr["fraude"]

m = RandomForestClassifier(
    n_estimators=p["n_estimators"],
    max_depth=p["max_depth"],
    random_state=42,
).fit(X, y)

os.makedirs("models", exist_ok=True)
joblib.dump(m, "models/model.pkl")                            # sortie : l'artefact modele

print("entrainement : modele ecrit dans models/model.pkl")
