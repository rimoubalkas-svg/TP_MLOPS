# TP11 — Détection de fraude

Parcours mobile retenu **React Native avec Expo**, testé dans Chrome. Les commandes sont prévues pour PowerShell depuis `tp11-projet`.

## Préparation

Avec Python 3.11 ou 3.12 et Node.js 22 ou plus récent, installez les dépendances Python dans l'environnement de votre choix.

```powershell
python -m pip install -r requirements.txt
Copy-Item api/.env.example api/.env
```

`API_KEY` dans `api/.env` est la clé de démonstration. Pour la changer, configurez aussi `EXPO_PUBLIC_API_KEY` avant de lancer Expo. Les variables `EXPO_PUBLIC_*` sont lisibles dans l'application livrée. Redémarrez l'API après chaque modification de `ORIGINES_WEB`.

## API

Lancez l'une des deux variantes dans un terminal dédié.

```powershell
cd api
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --env-file .env
```

```powershell
docker build -t fraude-api:tp11 api
docker run -d --name fraude-tp11 -p 127.0.0.1:8000:8000 --env-file api/.env fraude-api:tp11
docker logs fraude-tp11
```

Swagger est accessible sur http://localhost:8000/docs. Depuis la racine, lancez `python api/verifier_cors.py`. Le dossier Benali `(1800, 30, 4, 1)` donne **0,8899** via `POST /v1/predict` et l'en-tête `X-API-Key`.

Le projet embarque le RandomForest archivé dans MLflow sous
`mlartifacts/1/models/m-3e34ecfa4a2249a0af40ebb72f1bbe2c/artifacts/model.pkl`.
Il reproduit les résultats du sujet. Le modèle déployé dans le TP10 de ce dépôt donne 0,6738 sur Benali.

## Flask et Django

```powershell
python -m flask --app web_flask/app run --port 5000
```

Flask utilise le modèle local. Pour rejouer la version 1, définissez `$env:FLASK_VALIDATION = '1'` avant de lancer Flask. Supprimez cette variable avec `Remove-Item Env:FLASK_VALIDATION` pour revenir à la version 2 après redémarrage.

```powershell
cd web_django
python manage.py migrate
python manage.py createsuperuser
$env:DJANGO_DEBUG = '1'
python manage.py runserver 8080
```

Django appelle l'API et enregistre les succès dans SQLite. L'historique est accessible sur http://localhost:8080/admin/fraude/verification/ après connexion. Le mode debug permet au serveur de développement de servir les fichiers CSS de l'administration.

## Expo

```powershell
cd app_mobile
npm ci
npm run web
```

Expo web utilise le port 8081. Pour un téléphone sur le même Wi-Fi, définissez `$env:EXPO_PUBLIC_API_URL = 'http://ADRESSE_IPV4_DU_POSTE:8000'`, lancez `npm start`, puis ouvrez Expo Go. Sur un émulateur Android, utilisez `http://10.0.2.2:8000`.

Pour les cinq essais sans écran, lancez `python muet.py` depuis la racine dans un terminal séparé puis `node --no-warnings essai.mjs` dans `app_mobile`. Le serveur muet écoute sur 8998 et le port 8999 doit rester libre. Le bilan documente les résultats et contient les liens vers les captures.

## Ports occup?s

Pour utiliser le port 18000 c?t? API, changez le port Uvicorn ou utilisez
`-p 127.0.0.1:18000:8000` avec Docker. Configurez ensuite `$env:API_URL = 'http://localhost:18000/v1/predict'` pour Django et `$env:EXPO_PUBLIC_API_URL = 'http://localhost:18000'` pour Expo, avant de d?marrer chacun des deux clients. Le port Django peut ?galement ?tre chang? dans `runserver`. CORS d?pend du port de la page Expo, qui reste 8081.

Pour un essai sur t?l?phone, faites ?couter ou publier l'API sur l'interface du r?seau priv? du poste et utilisez son adresse dans la configuration Expo.
