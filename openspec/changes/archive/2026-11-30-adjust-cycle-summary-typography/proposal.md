# Ajuster la typographie du Résumé des étapes du cycle

## Why

La vue Résumé combine des tailles héritées de différents composants. Une grille propre à cette vue fixe la hiérarchie visuelle en Full HD et adapte les textes aux écrans plus étroits.

## What Changes

- Appliquer les tailles approuvées au sous-onglet Résumé et à ses commandes de navigation aux profils Mobile, Tablette, HD et Full HD.
- Conserver la présentation typographique existante au-delà du Full HD et la prise en compte de l’échelle générale.
- Vérifier les tailles calculées dans Chromium et Firefox. La modification concerne la présentation et ne nécessite aucune migration.

## Capacité modifiée

- `system-platform` — Détail de session et présentation du Résumé des étapes du cycle.
