# Réalisation

- [x] 1. Compter la dispense finale validée de la même tentative, même après un travail local de Changelog.
- [x] 2. Créditer les dispenses du profil et recalculer les projections historiques sur preuve.
- [x] 3. Vérifier les états négatifs, les deux cas observés et la cohérence OpenSpec.

## Preuves

- `STAGE-1121-7-dispensations`. Huit cas du compteur, dont la dispense finale, l’absence de validation, une autre tentative, un effet incertain et les profils de revalidation complet et incomplet.
- `STAGE-1121-7-spec`. Deltas OpenSpec validés en mode strict.
- `DISP-PG-TWO-RUNS`. PostgreSQL 17 isolé avec les preuves natives des deux RUN Actions. La reprise produit 12/12 pour chaque projection. Le retour rétablit 11/12 et 5/12, puis la réapplication reproduit 12/12. Les passages, états, clôtures et épingles sont conservés.
