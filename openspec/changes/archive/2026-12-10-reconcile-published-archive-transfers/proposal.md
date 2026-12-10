# Réconcilier la copie principale après un transfert d’archives publié

## Why

Une publication GIT peut réussir sur les forges alors que la réconciliation
de la copie principale échoue sur l’index temporaire de projection.

## What Changes

- Vérifier les préimages et les fichiers déjà appliqués avant le report.
- Rafraîchir le seul index temporaire et conserver les modifications étrangères.
- Terminer la réconciliation SGS sur le même reçu après le report vérifié.
