## Why

Le parcours d’alignement détaille les écarts, mais la confirmation de
préservation laisse les fichiers dans le worktree et empêche son retrait.

## What Changes

Guider la décision branche par branche, comparer les effets par fichier
et vérifier une sauvegarde restaurable avant le retrait avec ou sans fusion.
Réutiliser l’inventaire et les protections des archives
align-cab-session-branches, converge-cab-session-worktrees et
reconcile-integrated-worktree-content. Leurs autres preuves et scénarios
restent dans leurs archives.

Le retrait vérifie aussi la disparition du dossier du worktree sur disque.
