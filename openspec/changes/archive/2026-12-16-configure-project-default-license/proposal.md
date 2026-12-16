# Paramétrer la licence par défaut des projets

## Why

Administration → Projets doit accueillir davantage de réglages et permettre de définir une licence globale.

## What Changes

- Répartir les chemins et la licence à gauche, le compte et le groupe POSIX à droite.
- Proposer toutes les licences du catalogue PostgreSQL et initialiser la préférence à WTFPL en base.
- Réserver la lecture et l’écriture de la préférence aux administrateurs.

## Capabilities

### Modified Capabilities

- `system-platform` ajoute la préférence globale et adapte la disposition des réglages POSIX.

## Impact

Administration, API des réglages de projet et migration PostgreSQL.

## Provenance

Le scénario POSIX reprend `2026-12-02-sync-administration-project-settings`. Le catalogue réutilise les contributions de `2026-12-15-add-forgejo-license-catalog` et de `2026-12-16-categorize-forgejo-license-catalog`. La disposition conserve la navigation et les associations de comptes décrites par `2026-12-12-consolidate-administration-appearance`.
