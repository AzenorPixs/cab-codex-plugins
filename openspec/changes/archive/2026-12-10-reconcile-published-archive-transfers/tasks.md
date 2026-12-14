# Tâches

- [x] 1.1 Vérifier et rafraîchir l’index temporaire du delta publié.
- [x] 1.2 Réconcilier après publication en gardant les préimages divergentes protégées.
- [x] 1.3 Rejouer le lot mixte, les anciennes tâches et un vrai conflit de projection.

## Reprise partielle

Le change `reconcile-published-worktree-before-closure` reprend la vérification des préimages du delta, l’index temporaire et le suivi par chemin. Voir les tâches et preuves de sa [proposition](../2026-12-14-reconcile-published-worktree-before-closure/proposal.md) après archivage. Le présent change conserve le traitement spécifique des transferts d’archives et des preuves de retrait, ses tâches, ses preuves et ses statistiques.
