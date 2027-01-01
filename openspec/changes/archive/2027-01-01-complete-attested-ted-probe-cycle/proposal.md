## Why

Une sonde de prévol TED exclusif peut être clôturée sur le refus attendu et conserver un affichage de 0 étape validée. Son résultat natif permet à CAB de compléter administrativement ce cycle sans relancer le prévol.

## What Changes

- Ajouter un aperçu et une reprise bornée sur le reçu d’une sonde clôturée.
- Conserver les événements natifs et le reçu terminal d’origine. Ajouter un reçu de complétion sur le même RUN.
- Afficher les étapes attestées et celles dispensées pour ce cycle.

## Capabilities

### Modified Capabilities

- `system-platform` : reprise bornée d’une sonde exclusive historique attestée.
- `publication-cycle` : projection d’un cycle de sonde complété sur preuves.

## Impact

Moteur de reprise CAB, projection de progression et vue de détail du RUN. Aucun changement de schéma.
