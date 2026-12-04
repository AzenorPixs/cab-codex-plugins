# Autoriser la suppression complète après l’arrêt d’un job SGS

## Why

Un ancien reçu SGS incertain portant uniquement sur le rapport global peut
bloquer la suppression d’un projet alors que l’administrateur a demandé
l’effacement de tout son dossier.

## What Changes

La suppression complète ignore ce reçu si le job est arrêté et son seul
effet concerne l’indexation du rapport global du projet. Les conditions
de sécurité de la suppression et la protection de la purge seule restent
applicables. La purge suit le parcours existant.
