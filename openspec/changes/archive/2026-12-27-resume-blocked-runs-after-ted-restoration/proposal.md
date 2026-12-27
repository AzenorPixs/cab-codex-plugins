# Reprendre un RUN bloqué après restauration TED attestée

## Why

Une recette Web échouée peut conduire à une restauration TED attestée et à une clôture bloquée. Le RUN et son worktree restent disponibles mais le propriétaire ne dispose d’aucune reprise admissible pour corriger le candidat.

## What Changes

- Exposer une reprise administrative sur preuves pour un RUN direct bloqué avant publication après une restauration TED confirmée.
- Conserver le reçu de clôture bloquée, le SID, le worktree et les reçus de la recette précédente lors de la reprise du même RUN.
- Renouveler à version constante un candidat TED Web dont la restauration est confirmée, après contrôle des préimages et des réservations.

Les archives reopen-restored-ted-web-preflight, retain-ted-candidate-for-restart-restoration, close-blocked-private-worktree-runs et resume-blocked-runs-after-delivered-recovery conservent leurs scénarios et preuves. Le delta ajoute le cas d’une restauration avant toute publication.
