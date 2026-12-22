# FINIR TP10 — PowerShell, depuis `C:\Users\RimOu\tp-mlops\tp10-api`

## 0. Preparation
Decompressez le ZIP DANS `tp10-api` (pas dans un sous-dossier). Ne copiez pas un `.env` d'un autre projet. Les fichiers `api/main.py`, `appel.py`, `models/model.pkl` et `tests/test_api.py` sont ceux que vous avez deja crees : ils ne sont pas remplaces.

```powershell
cd C:\Users\RimOu\tp-mlops\tp10-api
python -m pip install trustme python-dotenv
python -m pytest -q
```

## 1. Mesures (etapes 6-7)
**Terminal A :** `uvicorn api.main:app --port 8000`
**Terminal B :** `python tests/charge.py http://localhost:8000/v1/predict 200 1`
**Terminal C :** `uvicorn api.main_lent:app --port 8001`
**Terminal B :** `python tests/charge.py http://localhost:8001/v1/predict 200 1`
Notez les 2 debits, medianes et p95 dans `bilan-tp10.md`. Arretez le terminal C avec Ctrl+C.

**Terminal B :** `python tests/charge.py http://localhost:8000/v1/predict 400 20`
Arretez A avec Ctrl+C. Redemarrez A avec `uvicorn api.main:app --port 8000 --workers 2`.
**Terminal B :** `python tests/charge.py http://localhost:8000/v1/predict 400 20`
Notez les mesures. Arretez A. Ces valeurs varient selon la machine.

## 2. Secrets et HTTPS (etape 8)
```powershell
# Reutiliser le secret existant si .env existe deja
if (!(Test-Path .env)) { python -c "import secrets; open('.env','w').write('API_KEY='+secrets.token_urlsafe(32))" }
New-Item -ItemType Directory -Force certs | Out-Null
python -m trustme -d certs
$CLE = ((Get-Content .env -Raw).Trim() -split '=',2)[1]
```
Laissez cette variable `$CLE` dans le terminal des tests. Ne collez jamais la valeur du secret dans un rapport ou un chat.
**Terminal A :** `uvicorn api.brouillon:app --port 8001`
**Terminal B :** `uvicorn api.main_securisee:app --port 8443 --env-file .env --ssl-certfile certs/server.pem --ssl-keyfile certs/server.key`
**Terminal C :**
```powershell
python appel.py POST http://localhost:8001/v1/predict --cle admin
python appel.py POST https://localhost:8443/v1/predict --cle $CLE
```
Attendu 200 pour chacun (probabilite ~0.6738 avec votre modele).

## 3. Attaques controlees, uniquement sur vos services localhost (etapes 9-10)
**Terminal D :** `python attaques/espion.py 9001 8001`
**Terminal C :** `python appel.py POST http://localhost:9001/v1/predict --cle admin`
Capture : cle et JSON visibles en HTTP. Arretez D (`Ctrl+C`).

**Terminal D :** `python attaques/espion.py 9443 8443`
**Terminal C :** `python appel.py POST https://localhost:9443/v1/predict --cle $CLE`
Capture : octets TLS illisibles. Arretez D (`Ctrl+C`).

**Terminal C :**
```powershell
python attaques/deviner_cle.py http://localhost:8001/v1/predict
python attaques/deviner_cle.py https://localhost:8443/v1/predict
```
Capture : `admin` est trouvee dans le brouillon ; la bonne cle de la version securisee n'est pas dans le dictionnaire.

## 4. Docker et tests de securite (etapes 11-16)
```powershell
# Terminal C
Select-String 'CLE_API =' api\brouillon.py,api\main_securisee.py
docker build -f Dockerfile.mauvais -t fraude-api:mauvais .
docker build -t fraude-api:securisee .
docker history --no-trunc fraude-api:mauvais | Select-String API_KEY
docker run --rm fraude-api:mauvais printenv API_KEY
docker history --no-trunc fraude-api:securisee | Select-String API_KEY
docker run --rm fraude-api:securisee printenv API_KEY
# la derniere commande ne renvoie rien et peut sortir avec le code 1 : c'est attendu

python attaques/entrees_piegees.py http://localhost:8001/v1/predict admin
python attaques/entrees_piegees.py https://localhost:8443/v1/predict $CLE

python attaques/inonder.py http://localhost:8001/v1/predict admin 100
python attaques/inonder.py https://localhost:8443/v1/predict $CLE 100
# HTTP 429 apparait cote securise (le nombre de 200 depend des appels precedents)

python attaques/provoquer_erreur.py http://localhost:8001/v1/predict admin
python attaques/provoquer_erreur.py https://localhost:8443/v1/predict $CLE
```
Pour la correction de la faille debug (etape 14), arretez A, puis executez dans C :
```powershell
(Get-Content api\brouillon.py) -replace 'debug=True','debug=False' | Set-Content -Encoding ascii api\brouillon.py
```
Redemarrez A : `uvicorn api.brouillon:app --port 8001` et rejouez `python attaques/provoquer_erreur.py http://localhost:8001/v1/predict admin`.

Test des privileges (Terminal C) :
```powershell
docker run -d --name mauvais -p 8081:8000 fraude-api:mauvais
docker run -d --name securisee -p 8082:8000 --env-file .env fraude-api:securisee
python appel.py POST http://localhost:8082/v1/predict --cle $CLE
docker exec mauvais whoami
docker exec mauvais touch models/modele_pirate.pkl
docker exec securisee whoami
docker exec securisee touch models/modele_pirate.pkl
```
Captures : le mauvais est `root` et peut ecrire ; le securise est `app` et renvoie `Permission denied` sur `touch`.
Lisez les logs des terminaux A et B (etape 16) : les journaux securises n'exposent pas la cle ni les donnees du client.

## 5. Bilan, captures, Git (etape 17)
- Renseignez **vos chiffres reels** dans `bilan-tp10.md`, et remplacez les `[A RELEVER]` dans `compte_rendu_tp10.md`.
- Ajoutez les captures demandees : Flask 500 vs FastAPI 422 ; espion HTTP/HTTPS ; dictionnaire brouillon/securisee ; `whoami`/`touch` Docker.
- Arretez les serveurs A et B (`Ctrl+C`).
```powershell
docker rm -f mauvais securisee
docker rmi fraude-api:mauvais
# garder fraude-api:securisee
cd C:\Users\RimOu\tp-mlops
git add tp10-api
git status --short -- tp10-api
git ls-files --cached -- tp10-api/.env tp10-api/certs
# La derniere commande ne doit RIEN afficher ; sinon ne commitez pas et corrigez l'index.
git commit -m "tp10: API REST securisee et bilan"
```
**Le TP n'est fini que lorsque tests, benchmarks, 8 demonstrations, rapport, captures et commit sont verifies.**
