## Why

Une publication Git sous NV peut conserver une version plus récente que celle observée à l’étape Versionning. Le retrait du worktree après publication fait perdre le contexte utilisé par la règle d’admission, alors que le reçu terminal permet de vérifier la version effectivement conservée.

## What Changes

- À la clôture, utiliser la preuve de publication du même RUN et de la tentative active pour un worktree retiré.
- Réutiliser la vérification d’une publication successeur déjà scellée lorsque la branche a avancé.
- Conserver les attestations historiques et les protections relatives aux effets incertains.

## Capabilities

- `publication-cycle`
