## Why

Le pictogramme de mise à jour des catalogues APT, Github et Flatpak affiche son libellé en permanence dans la colonne État, alors que le même libellé sert déjà d'infobulle.

## What Changes

Afficher uniquement le pictogramme dans la cellule. Conserver son nom accessible, son infobulle native au survol et l'ouverture de la fiche du paquet.

## Capabilities

- Modifier le scénario de la colonne État dans `system-platform`.

## Impact

Le composant partagé et son style sont concernés. Les archives `manage-devops-package-updates` et `align-devops-package-pages-with-cab` fournissent les scénarios d'état, de surlignage et de présentation des catalogues. Leurs preuves et les autres parcours restent applicables.
