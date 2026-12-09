# Afficher les tâches d’un RUN isolé en temps réel

## Why

Une tâche écrite dans un worktree peut manquer dans les vues du RUN.
L’archive publiée peut rester invisible si la copie principale conserve
des modifications locales et que seul le déplacement automatique est attesté.

## What Changes

- Observer les tâches dans la racine d’écriture autorisée pour chaque RUN.
- Diffuser les changements au compteur et au détail déjà ouvert.
- Conserver les tâches après publication grâce au commit et à l’archive vérifiés.
- Préserver le suivi des changes et les sessions dans la copie partagée.
