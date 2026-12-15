# Reprendre un prévol TED devenu obsolète

## Why

Une livraison CAB entre le prévol et les premières écritures TED peut laisser un RUN avec une base privée et un prévol antérieurs à la version installée. Les fichiers OpenSpec enregistrés dans le RUN ne doivent pas empêcher un rapprochement sans conflit.

## What Changes

- Appliquer le rapprochement déjà prévisualisé d’un worktree avec des fichiers locaux, sous contrôle de son empreinte.
- Renouveler le prévol Web d’une cible mise à jour si aucune écriture TED ni opération de qualification n’a commencé.
- Conserver les protections de révision, de réservation, de cible et de restauration.

La provenance est conservée dans les archives `reconcile-dirty-worktrees-before-verification`, `reconcile-clean-worktree-before-preflight`, `align-ted-host-and-source-versions` et `generalize-ted-stateful-plans`. Le nouveau change prolonge leurs scénarios sans reprendre leurs tâches historiques ni retirer leurs preuves.
