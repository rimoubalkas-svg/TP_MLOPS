# TP10 — Réponses aux questions du compte rendu

1. **Flask 500 / FastAPI 422.** FastAPI aide davantage le developpeur client : la reponse JSON 422 identifie le champ et la raison de la validation. Le 500 de Flask ne precise pas quelle entree est fautive.

2. **404 / 405 / 422.** 404 : route absente ; 405 : route presente mais methode HTTP incorrecte ; 422 : route/methode correctes, donnees non conformes au schema.

3. **Chargement du modele.** Mediane modele charge une fois : **[A RELEVER] ms** ; recharge a chaque appel : **[A RELEVER] ms**, rapport **[A CALCULER]**. Les tests fonctionnels verifient le resultat et les codes HTTP, pas la latence. Un test de performance/charge revele le probleme.

4. **Workers.** Debit a 1 worker : **[A RELEVER] req/s** ; a 2 workers : **[A RELEVER] req/s**. Avec 2 workers, le compteur en memoire n'est pas partage : chaque processus peut autoriser jusqu'a 60 requetes/minute. Il faut un stockage de limite partage, par exemple Redis ou une API gateway.

5. **HTTPS et cle.** Non : meme une cle aleatoire longue serait visible en HTTP. Il faut toujours combiner une authentification solide ET HTTPS.

6. **Protections contre la devinette.** Limiter le debit des reponses 401 par IP ou identifiant, avec ralentissement progressif, blocage temporaire, journalisation et alertes au niveau reverse proxy / API gateway.

7. **Exclusion du secret.** `.gitignore` evite de versionner `.env` ; `.dockerignore` evite de l'inclure dans le contexte et dans l'image Docker. En production, utiliser un gestionnaire de secrets (Vault / solution cloud), pas une cle codifiee en dur.

8. **nuit=7.** Une prediction apparemment valide sur une entree physiquement impossible peut fausser des decisions et passer inapercue. Un 500 signale au contraire explicitement l'echec.

9. **Code vs deploiement.** Le code gere la validation, l'authentification, la verification des secrets charges depuis l'environnement, le rate limiting de demonstration, les erreurs discretes et le journal. Le deploiement assure HTTPS, la fourniture sure des secrets, le conteneur sans privileges et, en production, un rate limiting partage et la collecte/securisation des journaux.
