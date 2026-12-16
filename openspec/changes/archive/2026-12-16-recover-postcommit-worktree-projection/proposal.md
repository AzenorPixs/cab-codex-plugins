# Reprendre la projection locale après un commit attesté

## Why

Une réservation étrangère peut empêcher la projection locale après le commit et avant tout envoi. La preuve de cet arrêt est durable mais la reprise actuelle ne sait admettre que l’interruption du worker.

## What Changes

- Admettre une preuve de projection locale retenue et vérifier à nouveau les chemins, le commit et les références distantes.
- Reprendre la projection et le même reçu sans créer de commit ni de tag.
- Refuser un effet aval ouvert, une nouvelle réservation ou une divergence.

## Capabilities

### Modified Capabilities

- `publication-cycle` couvre la projection locale bloquée avant tout envoi.

## Impact

La commande administrative post-commit existante garde son aperçu, son autorité et son contrôle d’empreinte. L’archive `2026-12-14-recover-interrupted-git-publication-after-commit` conserve le scénario historique et ses preuves.
