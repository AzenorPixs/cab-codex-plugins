## Réalisation

- [x] 1. Recalculer le plan du journal depuis le rapprochement attesté.
- [x] 2. Vérifier la reprise après une nouvelle livraison attestée du projet.
- [x] 3. Qualifier les deux cas et les refus sur divergence avec un projet indépendant.

## Vérifications

OpenSpec strict a réussi. Le projet indépendant a vérifié le recalcul
du plan aux mêmes chemins admissibles, la conservation de ce plan au
passage suivant et le rapprochement d’une nouvelle livraison avec
refus d’un brouillon divergent.
Reçus `STAGE-1130-8-journal-spec` et `STAGE-1130-8-journal-runtime`.

## Reprise partielle

Le change `resume-publication-from-verified-boundaries` reprend le lien entre la preuve de réconciliation et le nouveau plan Changelog. Voir les tâches et preuves de sa [proposition](../2026-12-14-resume-publication-from-verified-boundaries/proposal.md) après archivage. Le présent change conserve la mise à jour après une livraison partagée sous NV, ses tâches, ses preuves et ses statistiques.
