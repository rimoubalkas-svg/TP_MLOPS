import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.metrics import f1_score, precision_score, recall_score
from fairlearn.metrics import false_positive_rate
from xai_commun import m, df, Xte, yte

pred = m.predict(Xte)

f1 = f1_score(yte, pred)
precision = precision_score(yte, pred, zero_division=0)
rappel = recall_score(yte, pred, zero_division=0)

rng = np.random.default_rng(7)
p_b = np.where(Xte["anciennete"] < 24, 0.75, 0.25)
groupe = pd.Series(
    np.where(rng.random(len(Xte)) < p_b, "B", "A"),
    index=Xte.index
)

fpr = {}
for g in ["A", "B"]:
    mask = (groupe == g)
    fpr[g] = false_positive_rate(yte.loc[mask], pred[mask])

ecart = abs(fpr["A"] - fpr["B"])

texte = f"""# Fiche modele - detection-fraude

## Usage prevu
Signaler les transactions suspectes pour verification humaine.

## Usages exclus
Blocage definitif sans revue humaine. Octroi de credit.

## Donnees
transactions.csv : {len(df)} transactions.
Taux de fraude : {df["fraude"].mean():.2%}.
Variables : montant, anciennete, freq_24h, nuit.

## Performances
Evaluation sur {len(yte)} transactions de test.
F1 : {f1:.4f}
Precision : {precision:.4f}
Rappel : {rappel:.4f}

## Explicabilite
SHAP, importance par permutation, PDP et ICE.
Les explications individuelles ne prouvent pas une causalite.

## Equite
Groupes A/B fictifs pour l'exercice.
Fausses alertes A : {fpr["A"]:.2%}
Fausses alertes B : {fpr["B"]:.2%}
Ecart : {ecart:.4f}

## Alternatives interpretables
Regression logistique, arbre de decision et EBM testes au TP8.

## Limites connues
- Donnees de TP non representatives de toutes les fraudes reelles.
- Risque de derive des donnees dans le temps.
- Validation sur un decoupage aleatoire et non temporel.
- Differences possibles entre les versions du modele.
- Le groupe A/B est fictif : aucune conclusion demographique reelle.
- Les explications SHAP et LIME ne sont pas causales.
- Decision finale soumise a une verification humaine.

## Revue
Revue du modele prevue dans 6 mois.
"""

Path("MODEL_CARD.md").write_text(texte, encoding="utf-8")
Path("reports").mkdir(exist_ok=True)

Path("reports/xai_metrics.json").write_text(
    pd.Series({
        "f1": f1,
        "precision": precision,
        "rappel": rappel,
        "ecart_fausses_alertes": ecart
    }).to_json(indent=2),
    encoding="utf-8"
)

print("MODEL_CARD.md cree")
print("F1 :", round(f1, 4))
print("Ecart fausses alertes :", round(ecart, 4))
