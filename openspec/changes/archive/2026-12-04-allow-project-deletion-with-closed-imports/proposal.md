# Autoriser la suppression complète après une clôture d’import prouvée

## Why

La protection d’import bloque la suppression complète de `template` alors
que CAB confirme la clôture du RUN importé.

## What Changes

Lorsque les deux options sont cochées, vérifier la clôture des RUN importés
avant de purger leurs enregistrements PostgreSQL. Préserver les instantanés
SQLite hérités qui peuvent contenir des données d’autres projets.
