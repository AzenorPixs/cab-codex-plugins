## Réalisation

- [x] 1. Admettre le remplacement explicite du prévol et conserver son lien.
- [x] 2. Retirer le prédécesseur prouvé après clôture livrée en réutilisant les protections du retrait CAB.
- [x] 3. Vérifier le refus TED, le prévol direct ordinaire, les protections et l’idempotence.

## Provenance

Le change archivé `manage-concurrent-direct-runs` documente les scénarios d’annulation d’un cadrage neuf et de régularisation historique. Ces scénarios et leurs preuves restent dans l’archive. La qualification de ce change couvre le nouveau cas après rattachement natif.

## Vérifications

OpenSpec strict vérifié dans l’atelier du RUN. Quatre essais PostgreSQL et Git isolés vérifient le refus TED, le prévol ordinaire, l’effet UNKNOWN, la divergence du worktree, la concurrence et le retrait effectif du RUN, de son worktree et de sa branche privée. La branche commune, le SID et le reçu du successeur sont préservés.
