# Réconcilier la base d’un worktree Git qualifié

## Why

Une livraison de la branche cible entre la qualification et la publication
peut rendre obsolètes les empreintes de l’index commun sans créer de conflit.

## What Changes

- Accepter l’entrée commune identique à la tête Git vérifiée.
- Reporter un diff GIT sous NV sur une tête descendante quand ses chemins
  métier restent identiques. Réutiliser l’Action Changelog sur l’historique
  courant.
- Conserver le même RUN, ses preuves et les protections en cas de divergence.
