# Nettoyer la copie Git privée après suppression d’un RUN

## Why

Une suppression autorisée peut retirer le RUN de CAB tout en laissant sa
branche privée et son worktree. L’incident CCAB reproduit ce cas avec un
prévol refusé, une branche intégrée et un SID partagé.

## What Changes

- Présenter la décision de nettoyage dans l’aperçu de suppression.
- Conserver une intention dans le reçu puis retirer uniquement la copie
  privée propre, intégrée et sans autre propriétaire.
- Reprendre sur preuves un retrait interrompu en préservant les ressources
  partagées et les reçus de publication.
