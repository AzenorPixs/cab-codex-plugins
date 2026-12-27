# Stabiliser la colonne Nom du dépôt APT

## Why

Un libellé de dépôt long peut élargir la première colonne et réduire la place disponible pour l’URL. Les noms doivent rester lisibles en entier.

## What Changes

- Donner à la colonne Nom du dépôt une largeur stable en mode tableau, suffisante pour afficher Microsoft Packages (.NET, PowerShell) sur une ligne.
- Envelopper les noms plus longs sans ellipse, avec accès à la fiche du dépôt.
- Ajuster Suite à sa valeur la plus large en mode tableau et conserver les suites sur une ligne.
- Contrôler le rendu et préserver la troncature de l’URL et la clé GPG entière.

Le delta affine l’exigence de présentation introduite par refine-devops-package-table-status, dont l’archive et les preuves restent applicables aux autres colonnes.
