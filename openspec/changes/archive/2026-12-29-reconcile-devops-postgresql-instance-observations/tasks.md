## Collecte et protection

- [x] 1.1 Distinguer une directive implicite, une valeur explicite et un échec de lecture. Enregistrer les observations vérifiées par cluster.
- [x] 1.2 Vérifier la régression sur PostgreSQL isolé et le refus API de modifier le cluster protégé.
- [x] 2.1 Qualifier l’Overview de PG 17 `cab` sur le portail actif et comparer les champs à Administration → Base de données.
- [x] 2.2 Vérifier en SQL l’observation horodatée de `postgresql-17/cab` et reporter le correctif qualifié.

## Preuves

- Douze tests sur PostgreSQL isolé et compilation Python réussis, reçus CAB `PGOBS-ted-postgresql-tests` et `STAGE-1316-9-postgresql-observation`. OpenSpec strict réussi.
- Chromium a chargé le portail actif. Le test a utilisé les réponses de l’API locale authentifiée pour l’inventaire et l’administration. Administration affiche `127.0.0.1:5433`. L’Overview de PG 17 `cab` affiche `localhost` et `5433` en lecture seule, avec Enregistrer désactivé et aucune requête de modification.
- L’API et une lecture SQL de `devops_database_instances` concordent pour `postgresql-17/cab`. Les réglages, l’observation et la dernière observation valent `localhost:5433`, relevés à `2026-12-29T10:30:20.099202Z`.
- Révision TED `403f185e375fd6619d2b2247856ab7be3b9d7d389782575b9b798e104b0e1f4a` attestée et reportée. Le schéma PostgreSQL est identique à la référence du prévol.
