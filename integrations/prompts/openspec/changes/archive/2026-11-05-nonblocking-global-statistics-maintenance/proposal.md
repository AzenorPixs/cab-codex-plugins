# Rendre non bloquante la maintenance des statistiques globales

## Why
Une absence ou une panne de maintenance du rapport statistique global ne doit pas empêcher la clôture d’un change dont les validations et le rapport individuel sont établis.

## What Changes
- Maintenir le delta global lorsqu’il est réalisable, avec protections existantes.
- Signaler toute absence ou tout échec, sans bloquer finalisation, archivage, nettoyage, clôture, livraison ou change suivant pour ce seul motif.
- Inviter le développeur à mandater SGS pour régénérer le rapport global ; ne pas le lancer automatiquement.
- Préserver séparément les exigences relatives au rapport individuel et les autres validations.

## Capabilities
### New Capabilities
- `global-statistics-nonblocking`: maintenance globale et clôture des processus producteurs.

## Impact
Douze prompts producteurs, contrat SGS commun, index, documentation et spécifications ; aucune modification du moteur SGS ni CI/CD.
