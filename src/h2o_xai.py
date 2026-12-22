import h2o
import pandas as pd
import shap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split

# Connect to H2O
h2o.init(url="http://127.0.0.1:54321")

# Load dataset
df = pd.read_csv("data/transactions.csv")

tr, te = train_test_split(
    df,
    test_size=0.25,
    random_state=42
)

htr = h2o.H2OFrame(tr)
hte = h2o.H2OFrame(te)

for f in (htr, hte):
    f["fraude"] = f["fraude"].asfactor()

# Train AutoML
aml = H2OAutoML(
    max_models=10,
    seed=42,
    exclude_algos=["DeepLearning"],
    sort_metric="AUC"
)

aml.train(y="fraude", training_frame=htr)

# Prefer XGBoost, otherwise use GBM on Windows
try:
    modele = aml.get_best_model(algorithm="xgboost")
except Exception:
    modele = None

if modele is None:
    print("XGBoost indisponible : utilisation de GBM")
    modele = aml.get_best_model(algorithm="gbm")

if modele is None:
    raise RuntimeError("Aucun modele XGBoost ou GBM disponible")

print("Modele explique :", modele.model_id)

print(
    modele.varimp(use_pandas=True)[
        ["variable", "scaled_importance"]
    ].round(3).to_string(index=False)
)

# Mme Benali
cas = h2o.H2OFrame(pd.DataFrame([{
    "montant": 1800.0,
    "anciennete": 30,
    "freq_24h": 4,
    "nuit": 1
}]))

contrib = modele.predict_contributions(
    cas
).as_data_frame().round(3)

print("Mme Benali (log-cote) :", contrib.iloc[0].to_dict())

prediction = modele.predict(cas).as_data_frame()

print("P(fraude) =", round(prediction["p1"][0], 3))

# Global SHAP graph
c = modele.predict_contributions(
    hte.drop("fraude")
).as_data_frame()

X = te.drop(columns="fraude")

e = shap.Explanation(
    values=c[X.columns].values,
    base_values=c["BiasTerm"].values,
    data=X.values,
    feature_names=list(X.columns)
)

shap.plots.beeswarm(e, show=False)

plt.savefig(
    "reports/h2o_shap.png",
    dpi=110,
    bbox_inches="tight"
)

plt.close()

print("Graphique ecrit : reports/h2o_shap.png")
