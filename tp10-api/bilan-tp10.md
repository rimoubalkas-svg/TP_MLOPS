# TP 10 — Bilan

## Comparaison Flask / FastAPI (observee)

| Cas | Flask | FastAPI |
|---|---|---|
| Transaction valide | 200, probabilite 0.6738 | 200, probabilite 0.6738 |
| montant=abc | 500 HTML | 422 JSON avec champ montant |

La probabilite de 0.6738 provient de notre modele local. La valeur 0.8899 est celle du modele de reference du sujet.

## Mesures (a remplir avec VOS sorties)

| Mesure | req/s | Mediane (ms) | p95 (ms) |
|---|---:|---:|---:|
| Modele charge une fois, 200 req / 1 client | A relever | A relever | A relever |
| Modele recharge a chaque appel, 200 req / 1 client | A relever | A relever | A relever |
| 1 worker, 400 req / 20 clients | A relever | A relever | A relever |
| 2 workers, 400 req / 20 clients | A relever | A relever | A relever |

## Securite (resultats attendus : confirmer apres tests)

| Pratique | Attaque | Brouillon | Version securisee |
|---|---|---|---|
| 1 HTTPS | Espion HTTP/HTTPS | Cle et JSON lisibles | Octets TLS illisibles |
| 2 Cle API | Dictionnaire de 14 cles | `admin` trouvee | 14 reponses 401 |
| 3 Secrets | Code / Docker history | Cle en clair | Pas de cle dans l'image |
| 4 Validation | Six entrees piegees | 200 ou 500 | 422 pour les six |
| 5 Limite debit | 100 requetes | Pas de limite | 429 apres plafond |
| 6 Erreurs discretes | montant=abc | Trace detaillee puis 500 discret apres correction | 422 sans trace |
| 7 Sans privileges | whoami + touch | root, ecriture possible | app, permission refusee |
| 8 Journal | Lecture des logs | Cle et donnees journalisees | ID, version, probabilite, duree |

**Captures a joindre :** Flask 500/FastAPI 422 ; espion HTTP/HTTPS ; dictionnaire des deux versions ; whoami/touch des deux conteneurs.
