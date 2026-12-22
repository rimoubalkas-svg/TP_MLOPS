# Fiche modele - detection-fraude

## Usage prevu
Signaler les transactions suspectes pour verification humaine.

## Usages exclus
Blocage definitif sans revue humaine. Octroi de credit.

## Donnees
transactions.csv : 5000 transactions.
Taux de fraude : 11.36%.
Variables : montant, anciennete, freq_24h, nuit.

## Performances
Evaluation sur 1250 transactions de test.
F1 : 0.8636
Precision : 0.8769
Rappel : 0.8507

## Explicabilite
SHAP, importance par permutation, PDP et ICE.
Les explications individuelles ne prouvent pas une causalite.

## Equite
Groupes A/B fictifs pour l'exercice.
Fausses alertes A : 1.08%
Fausses alertes B : 2.13%
Ecart : 0.0105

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
