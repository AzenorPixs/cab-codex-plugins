## Why

Une première installation de Dive depuis CAB doit utiliser le paquet Debian publié sur GitHub comme le DIU. L’état et les opérations Dive doivent être accessibles depuis le bloc Docker.

## What Changes

- Télécharger et vérifier le .deb officiel, puis installer Dive par APT.
- Afficher Dive après Docker Compose et ajouter ses actions confirmées dans Éditer.
- Nettoyer les téléchargements du moteur GitHub dans un espace dédié sous /tmp.

## Impact

Les moteurs GitHub et Docker ainsi que la capacité `system-platform` sont concernés.
