## Why

Une clôture locale peut rester en attente pendant les synchronisations statistiques du projet, puis attendre un nouveau balayage pour restituer l’index privé.

## What Changes

- Donner la priorité au rapport de clôture déjà attendu, sans interrompre le titulaire d’un verrou.
- Sérialiser la clôture du RUN et tenter la restitution de l’index après le scellement. Le balayage existant reprend après un arrêt.
- Conserver les protections et les reçus de la réconciliation existante.

## Capabilities

### Modified Capabilities

- `publication-cycle` — clôture locale et réconciliation de l’index privé.

## Impact

Moteur de clôture et admission des synchronisations statistiques automatiques. Aucun commit ni publication dans ce parcours.
