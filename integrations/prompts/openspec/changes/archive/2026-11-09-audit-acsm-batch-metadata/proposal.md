# Audit ciblé des codes de lot et sous-lots dans ACSM/ACSMP

## Why

ACSM/ACSMP lisent `DEVELOPMENT_MAP.md` et peuvent auditer un change actif ou
archivé, mais leur contrat n’explicite pas le contrôle des références de lot
et de sous-lots. L’audit peut donc omettre des incohérences de traçabilité ou
confondre une attribution en attente avec un défaut.

## What Changes

- Ajouter à ACSM un contrôle documentaire ciblé des références de lot et des
  sous-lots du change audité, en confrontant la carte, le registre exploitable,
  les artefacts OpenSpec et les preuves.
- Faire transmettre et vérifier ce contrôle dans les mandats ACSMP.
- Préserver la lecture seule : aucun code attribué ou corrigé, aucune
  normalisation ni annotation d’archive, aucun lancement d’ACL.
- Traiter les archives comme des traces historiques et ne pas exiger de
  sous-lots lorsqu’aucune unité n’est nécessaire au périmètre.

## Capacités

### Capacités modifiées

- `change-sublot-normalization` : ajouter l’exigence d’audit ciblé en lecture
  seule pour ACSM/ACSMP.

## Impact

Fichiers de prompts : `ACSM.md` et `ACSMP.md`. Le contrat canonique est mis à
jour dans `openspec/specs/change-sublot-normalization/spec.md`. La carte, le
registre et le changelog enregistrent le change documentaire. Aucun code de
lot n’est attribué ; ACL conserve cette responsabilité.
