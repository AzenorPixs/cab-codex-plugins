## Why

Un ancien worktree propre peut empêcher TED de reconstruire les ressources
servies par la version active. Le rapprochement automatique intervient aux
Vérifications, alors que le prévol TED conditionne l’accès à cette étape.

## What Changes

- Prévisualiser une avance de base sans conflit sur un worktree propre.
- Appliquer uniquement l’avance autorisée et lier son reçu à l’aperçu.
- Reprendre le prévol TED du RUN existant avec sa nouvelle base.
