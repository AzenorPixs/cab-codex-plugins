# Suppression d’un projet depuis sa configuration

## Pourquoi

Le catalogue CAB permet de créer ou d’ajouter un projet. Sa page Configuration doit également permettre à un administrateur d’en retirer les données et, sur choix séparé, d’effacer son dossier.

## Portée

- Corbeille à gauche du bouton de modification de la carte Configuration.
- Sélection obligatoire de la purge CAB, sélection facultative de la suppression récursive du dossier, puis récapitulatif et confirmation définitive.
- Suppression des enregistrements dépendants et protection des opérations actives, des effets incertains et des autres projets.
- Contrôles sur des projets de test, archivage OpenSpec, livraison CICDF et activation CABU.

La corbeille de session existante fournit le précédent fonctionnel pour les confirmations. Son archive couvre une session et conserve son projet. L’archive de l’éditeur Configuration couvre l’édition des métadonnées. Cette évolution ajoute une opération distincte au catalogue `system-platform`.
