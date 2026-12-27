## Why

Le catalogue CAB doit gérer PostgreSQL 16 à 19 et rendre ses variantes éditables et actualisables comme les autres paquets. Les moteurs doivent classer leur tableau selon la colonne Application / Paquet.

## What Changes

- Borner le catalogue des serveurs PostgreSQL et les blocs à 16, 17, 18 et 19, avec deux variantes APT pour le bloc 17 unique.
- Éditer et actualiser les métadonnées de chaque variante depuis le tableau APT.
- Trier les trois catalogues par application puis paquet.
- Lier le logo et le titre à la documentation officielle de la majeure et accentuer le titre lorsque le paquet local est installé.

## Impact

Le delta complète system-platform. Le retrait du catalogue est logique et conserve paquets locaux, données et reçus. Les archives existantes sont conservées.
