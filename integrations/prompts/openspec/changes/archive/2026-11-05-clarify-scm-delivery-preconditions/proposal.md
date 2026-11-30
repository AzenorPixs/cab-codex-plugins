# Clarifier les préconditions de livraison SCM

## Why
Rendre explicites les effets de la CI/CD sur les fichiers protégés et le contenu global du commit avant la validation.

## What Changes
- Autoriser la mise à jour de `PROJECT_VERSION` dans le `project.env` du projet cible par le workflow CI/CD autorisé, sans nouvel avis, sauf restriction explicite pour la session.
- Inventorier les modifications versionnées incluses avant la validation, puis réconcilier les changements ultérieurs non couverts.
- Maintenir la livraison complète par DIU, sans sélection ni exclusion automatique.
- Aligner les prompts SCM/SCMP, leur index, les cadrages et le delta actif GIT08.

## Capabilities
### Modified Capabilities
- `coding-session-git`: préconditions de la livraison SCM/SCMP.

## Impact
Documentation, spécification, aides de processus ; aucune livraison ou CI/CD pour cette session.
