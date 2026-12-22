# TP11 — Bilan

**Parcours** React Native avec Expo, dans Chrome en taille mobile. Les essais sont rest?s sur l?interface locale. Le port Django utilis? ?tait 18080, car le port 8080 ?tait occup?. Le port Django utilisé était 18080, car le port 8080 était occupé.

**Modèle** RandomForest archivé dans MLflow. Il reproduit les résultats du sujet, dont **0,8899** pour Mme Benali. Le modèle utilisé dans le TP10 de ce dépôt donne 0,6738 sur le même dossier.

## Contrat de l'API

`POST /v1/predict` reçoit du JSON et attend la clé dans l'en-tête `X-API-Key`.

| Champ envoyé | Type | Bornes |
|---|---|---|
| `montant` | Nombre, en MAD | Strictement positif et ≤ 1 000 000 |
| `anciennete` | Entier, en mois | 0 à 600 |
| `freq_24h` | Entier, opérations sur 24 h | 0 à 500 |
| `nuit` | Entier | 0 = jour, 1 = nuit |

La réponse contient `fraude` (booléen), `probabilite` (nombre), `version_modele` (chaîne) et `id_requete` (chaîne). Les codes vérifiés sont **200** (succès), **401** (clé absente ou incorrecte), **422** (saisie invalide) et **429** (limite atteinte).

| Client | Adresse de l'API |
|---|---|
| Chrome et Django lors des essais | `http://localhost:18000`, port 8000 déjà occupé |
| Chrome et Django, configuration par défaut | `http://localhost:8000` |
| Émulateur Android | `http://10.0.2.2:8000` |
| Téléphone sur le même réseau | IPv4 de l'interface privée du poste et port publié. Connexion sur téléphone non testée |

La pré-vérification OPTIONS renvoie 200 et l'origine attendue pour les ports 8081 et 8082. Le port 9999 reçoit 400 sans en-tête d'autorisation.

## Flask et Django

| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Mme Benali | [Fraude probable, 0,8899](captures/flask-v1-benali.png) | [Fraude probable, 0,8899](captures/flask-v2-benali.png) | [Fraude probable, 0,8899, version et référence](captures/django-benali.png) |
| Montant −5 | [Transaction normale, 0,0011](captures/flask-v1-montant.png) | [Valeur hors bornes](captures/flask-v2-montant.png) | [Refus du formulaire Django](captures/07-django-montant.png) |
| API arrêtée | [Prédiction locale disponible](captures/flask-v1-benali.png) | [Prédiction locale disponible](captures/flask-v2-benali.png) | [Service de prédiction indisponible](captures/04-django-arret.png) |

Django a aussi renvoyé 0,0 pour (250, 84, 1, jour) et 1,0 pour (12000, 2, 15, nuit). Les vérifications réussies apparaissent dans [l'administration](captures/django-admin.png).

## Essais de la couche service

Les [résultats bruts](captures/resultats.txt) couvrent le succès, le montant invalide, la mauvaise clé, le port sans service et le serveur muet avec un délai de 3 secondes. L'interface utilise un délai de 8 secondes.

## Plan de tests

| # | Test | Observé | Capture |
|---|---|---|---|
| 1 | Dossier Benali | Fraude probable, 0,8899, version 1.0.0 et référence | [Expo](captures/01-mobile-benali.png) |
| 2 | Montant −5 | Donnees saisies invalides. | [Expo](captures/02-mobile-montant.png) |
| 3 | Mauvaise clé | Application non autorisee. | [Expo](captures/03-mobile-cle.png) |
| 4 | Conteneur arrêté | Pas de connexion au service. Django affiche le message d'indisponibilité. | [Expo](captures/04-mobile-arret.png), [Django](captures/04-django-arret.png) |
| 5 | API muette | Bouton désactivé durant l'appel, puis Le service ne repond pas, reessayez. Le bouton redevient actif. | [Chargement](captures/mobile-chargement.png), [Délai](captures/05-mobile-delai.png) |
| 6 | Conteneur sans CORS | Pas de connexion au service. Le navigateur signale CORS et le journal contient OPTIONS 400. | [Expo](captures/06-mobile-cors.png), [console et journal](captures/resultats.txt) |
| 7 | Montant −5 dans Django | Refus par le formulaire, journal de l'API inchangé. | [Django](captures/07-django-montant.png) |
| 8 | Mode avion sur téléphone | Hors du parcours navigateur choisi. | — |

Quatre états de l'écran documentés dans les captures [initiale](captures/mobile-initial.png), [chargement](captures/mobile-chargement.png), [résultat](captures/01-mobile-benali.png) et [erreur](captures/02-mobile-montant.png).

## Trace de bout en bout

Expo a affiché `b29946b9` et Django a affiché `f97c55c2`. Voir les deux références et les lignes correspondantes dans la [capture de la trace](captures/trace-journal.png) et les [résultats bruts](captures/resultats.txt). Les journaux contiennent la version, la probabilité et la durée, sans les champs d'entrée.
