# Compteurs et édition intégrale du catalogue Actions

Code de lot non attribué.

## Pourquoi

Les tableaux Mandats et Prompts doivent donner la taille des documents dès leur chargement. Les fiches doivent également permettre l’édition du fichier Markdown entier depuis un seul écran.

## Ce qui change

- Afficher les colonnes Mots et Tokens à partir de compteurs PostgreSQL recalculés en arrière-plan et actualisés via Electric.
- Réduire le titre de la fiche et placer Version, Mots et Tokens sur une ligne dédiée.
- Ouvrir l’éditeur intégral avant les onglets, avec défilement vertical et actions Modifier et Annuler.

## Capacités affectées

- `action-catalog`

## Impact

Projection du catalogue, migration additive, flux Electric, tableaux Actions et fiches Markdown.
