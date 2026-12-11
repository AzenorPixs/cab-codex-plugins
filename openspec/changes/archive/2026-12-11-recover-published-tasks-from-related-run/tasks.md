# Réalisation

- [x] 1. Retrouver l’archive attestée par un RUN lié au même projet et au même change.
- [x] 2. Garder la provenance et les protections du RUN consulté.
- [x] 3. Qualifier les cas positif et négatifs et vérifier la session archivée.

## Preuves

- `STAGE-1125-7-tasks` et `STAGE-1125-7-spec`. Quatre contrôles Python et OpenSpec strict.
- `RELATED-PG-PROJECTION`. PostgreSQL 17 isolé. Projection 6/6 et provenance de la livraison d’un autre RUN. Une lecture indisponible conserve les tâches observées, les étapes et le reçu terminal.
- Le candidat appliqué en lecture seule aux preuves réelles du RUN `CCAB-CHANGELOG-WORKTREE-20261208-01` retrouve 6/6 dans l’archive vérifiée de la livraison 419 du RUN `cab-scm-changelog-common-20261209-01`.
