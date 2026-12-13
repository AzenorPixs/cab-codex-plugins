## Pourquoi

Le prévol TED peut vérifier et restaurer les fichiers Web servis. Une évolution qui ajoute un runtime applicatif et une migration PostgreSQL exige une preuve de mise en service et de restauration pour les trois composants. Le besoin a été constaté lors du cadrage de l’épinglage des changes.

## Évolution

- Étendre TED avec un adaptateur de confiance déclarant la transaction de déploiement, son état observé et la protection du périmètre de données.
- Lier Web, runtime, schéma et recette métier au même reçu avant revue et report.
- Prendre en charge en première livraison les migrations PostgreSQL additives et réversibles. Qualifier la restauration sans retour de toute la base à un instant antérieur.
- Conserver les preuves d’origine des déploiements et les parcours Web existants.

## Périmètre

Le change porte sur le moteur et ses adaptateurs. La recette reproduit les besoins d’un changement qui ajoute des données persistantes et une projection. L’épinglage des changes relève de son propre change.

## Impact

Spécification `coding-session-autonomy`, service TED, mandat distribué et documentation d’exploitation. Livraison CICDF et activation CABU sur le reçu du paquet.
