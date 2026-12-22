## Why

Une cible de version redondante peut empêcher la publication d’un RUN GIT NV déjà qualifié. L’incident CCAB-NV-SAME-VERSION-20261222 reproduit ce cas.

## What Changes

- Traiter une cible égale à la version courante comme une conservation sous GIT ou GITF associé à NV.
- Reconnaître la preuve historique d’alignement sans écriture lors de la reprise du même RUN GIT en worktree après une avance de version.
- Préserver les cibles explicites différentes et les protections d’effet ou de source incertaine.

## Impact

Admissibilité et sélection de version des RUN CAB. Le delta complète l’exigence canonique issue de `consolidate-run-versioning-and-git-publication`. L’archive source et les preuves antérieures sont conservées.
