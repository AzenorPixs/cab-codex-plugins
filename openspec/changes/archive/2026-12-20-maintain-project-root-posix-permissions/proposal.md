# Maintenir les droits POSIX des racines des projets

## Why

Les administrateurs doivent pouvoir maintenir le compte, le groupe et les modes des deux racines déjà configurables. Le bit d’exécution de l’index Git et les extensions prioritaires préservent les usages des projets.

## What Changes

- Ajouter les modes dossiers, fichiers exécutables et autres fichiers et la liste d’extensions au formulaire, au JSON et à sa projection Electric.
- Rétablir les attributs en temps réel et quotidiennement, avec une seule traversée d’un arbre imbriqué.
- Qualifier le formulaire et le runtime dans le prévol TED du RUN initial.

## Hors périmètre

Les montages, les liens, les ressources privées protégées et les arbres extérieurs à la politique appliquée sont préservés.
