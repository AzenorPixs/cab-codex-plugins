# Ajouter les logos des dépôts APT

## Motivation

Un repère visuel aide à distinguer les fournisseurs dans le tableau des dépôts APT.

## Changement

- Afficher Logo en première colonne, suivi de Nom du dépôt.
- Associer les noms reconnus à un logo fourni par le portail. Utiliser un pictogramme de dépôt générique pour les autres noms.
- Couvrir le tableau et son rendu compact dans la recette Chromium et Firefox.

## Portée

Le delta complète `system-platform`. Il conserve les scénarios introduits par `refine-devops-package-table-status` et `fix-apt-repository-name-column-width`. L’association est calculée dans l’interface et utilise les noms déjà fournis par le catalogue APT.
