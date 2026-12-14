## Réalisation

- [x] Qualifier les divergences du candidat complet et conserver leurs preuves.
- [x] Exposer un aperçu et une voie de reprise avant effet via le registre de récupération CAB.
- [x] Vérifier la réconciliation compatible, les conflits réels, la fraîcheur des preuves et les effets protégés.

## Vérifications

- Recette Git temporaire réussie. Fusion compatible, conflit réel, reprise du RUN, index périmé, attente et protection d’un effet indéterminé. Reçu CAB `STAGE-1147-9-reconciliation-regression`.
- Validation OpenSpec stricte réussie. Reçu CAB `STAGE-1147-9-openspec-reconciliation`.
- Revue du candidat complet, du refus de projection et des garde-fous du même RUN.

## Reprise partielle

Le change `resume-publication-from-verified-boundaries` reprend les prochaines actions et le diagnostic du candidat CICDF. Voir les tâches et preuves de sa [proposition](../2026-12-14-resume-publication-from-verified-boundaries/proposal.md) après archivage. Le présent change conserve la classification des divergences à la préparation du candidat, ses tâches, ses preuves et ses statistiques.
