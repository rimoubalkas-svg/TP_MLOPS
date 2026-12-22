import sys, os, json, subprocess, mlflow, mlflow.sklearn, pandas as pd
import matplotlib
matplotlib.use('Agg')                     # pas de fenetre graphique
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (f1_score, precision_score, recall_score,
                             roc_auc_score, ConfusionMatrixDisplay)

# ---------------------------------------------------------------------------
# Arguments : n_estimators max_depth
# ---------------------------------------------------------------------------
n_estimators = int(sys.argv[1])
max_depth    = int(sys.argv[2])

# ---------------------------------------------------------------------------
# MLflow
# ---------------------------------------------------------------------------
mlflow.set_tracking_uri('http://127.0.0.1:5000')
mlflow.set_experiment('tp3-registre')

# ---------------------------------------------------------------------------
# Donnees
# ---------------------------------------------------------------------------
df = pd.read_csv('data/transactions.csv')
X, y = df.drop(columns='fraude'), df['fraude']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)

os.makedirs('reports', exist_ok=True)     # securite si le dossier n'existe pas

# ---------------------------------------------------------------------------
# Entrainement + journalisation
# ---------------------------------------------------------------------------
with mlflow.start_run(run_name=f'rf-{n_estimators}-{max_depth}'):

    # 1. modele
    m = RandomForestClassifier(n_estimators=n_estimators,
                               max_depth=max_depth,
                               random_state=42).fit(Xtr, ytr)

    pred  = m.predict(Xte)
    proba = m.predict_proba(Xte)[:, 1]

    # 2. parametres
    mlflow.log_params({'n_estimators': n_estimators, 'max_depth': max_depth})

    # 3. metriques
    mlflow.log_metrics({
        'f1':        f1_score(yte, pred),
        'precision': precision_score(yte, pred),
        'recall':    recall_score(yte, pred),
        'roc_auc':   roc_auc_score(yte, proba),
    })

    # 4. tags de tracabilite
    commit = subprocess.getoutput('git rev-parse --short HEAD')   # version du code
    mlflow.set_tags({
        'auteur':         'votre-nom',           # <-- METTEZ VOTRE NOM
        'commit':         commit,
        'jeu_de_donnees': 'transactions v1',
    })

    # 5. artefact 1 : matrice de confusion
    ConfusionMatrixDisplay.from_predictions(yte, pred)
    plt.savefig('reports/confusion.png', dpi=110, bbox_inches='tight')
    mlflow.log_artifact('reports/confusion.png')

    # 6. artefact 2 : importances des variables
    imp = dict(zip(X.columns, m.feature_importances_.round(4)))
    with open('reports/importances.json', 'w', encoding='utf-8') as f:
        json.dump(imp, f, indent=2)
    mlflow.log_artifact('reports/importances.json')

    # 7. modele package avec signature + exemple d'entree
    mlflow.sklearn.log_model(m, name='model', input_example=Xte[:3])

    print('F1 =', round(f1_score(yte, pred), 4))