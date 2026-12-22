## Why

L’accueil de DevOps Système doit résumer le système d’exploitation de l’hôte et les trois moteurs de paquets.

## What Changes

- Renommer le lien Paquets et présenter l’OS, APT, GitHub et Flatpak en blocs de même hauteur.
- Lire les caractéristiques de l’hôte par une API authentifiée et réutiliser les relevés de paquets.
- Conserver les routes, les collecteurs et la persistance actuels.

## Impact

Vue DevOps Système et API de lecture. Aucune migration PostgreSQL.

Les routes et les relevés proviennent de `add-devops-navigation`, `add-devops-system-inventory` et `manage-github-packages-from-devops`. Leurs archives et qualifications restent les références pour la navigation DevOps, les collecteurs et les opérations GitHub. La qualification de ce change couvre le libellé et la nouvelle vue.
