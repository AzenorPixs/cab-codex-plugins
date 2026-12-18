# Contrôler le Changelog dans le répertoire du RUN

## Motif

En publication, CAB lit le Changelog dans le worktree isolé, puis confronte l’index de session au dépôt principal. Un journal correctement indexé dans le worktree est alors refusé.

## Évolution

Réserver et modifier le journal pendant l’Action Changelog de l’étape 11. Vérifier ses octets et son index dans le même répertoire de travail, pour un RUN direct sur le projet comme pour un RUN isolé en worktree.
