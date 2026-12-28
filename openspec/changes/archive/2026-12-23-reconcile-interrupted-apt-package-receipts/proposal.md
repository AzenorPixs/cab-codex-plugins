## Why

Une interruption du worker peut laisser tout le catalogue APT protégé par un reçu indéterminé, même si les versions confirmées sont déjà installées.

## What Changes

- Enregistrer l’état attendu du plan des paquets avant son exécution.
- Réconcilier par observation locale les reçus de paquets dont le résultat est démontré.
- Conserver les protections des opérations encore ambiguës et des reçus dépourvus de l’état attendu.

## Capabilities

### Modified Capabilities

- `system-platform` — Opérations confirmées des paquets APT.

## Impact

Moteur APT et reçus JSON existants. La récupération utilise la base dpkg standard. Les reçus historiques sans postconditions et les reçus de dépôts restent protégés.
