# Tâches

- [x] Qualifier le worktree et la branche dans l’aperçu de suppression.
- [x] Persister l’intention et reprendre le retrait ciblé sans force ni rejeu.
- [x] Tester sur dépôts isolés les cas sain, partagé, modifié et interrompu.

## Vérifications

- `STAGE-1236-7-private-worktree-cleanup-runtime` : sept cas réussis dans des dépôts Git jetables. Worktree et branche retirés avec préservation d’une copie voisine, reprise après retrait partiel et demandes concurrentes.
- `STAGE-1236-7-private-worktree-cleanup-spec` : delta OpenSpec strict valide.
