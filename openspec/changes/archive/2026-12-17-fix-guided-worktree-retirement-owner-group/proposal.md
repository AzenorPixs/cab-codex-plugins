## Why

Le retrait guidé échoue après la sauvegarde quand le projet ne configure
pas de groupe POSIX. Une livraison entre la sauvegarde et la reprise
peut aussi avancer la branche principale.

## What Changes

Réutiliser le groupe déjà résolu pour les opérations Git. Pour une
reprise sans fusion, accepter une avance de la même branche principale
qui conserve l’ancienne tête, après vérification de la sauvegarde,
de la référence de session et du worktree. Conserver l’archive
guide-and-recover-branch-alignment, ses preuves et ses scénarios.
