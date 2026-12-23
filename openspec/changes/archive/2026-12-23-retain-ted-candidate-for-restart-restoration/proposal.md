## Why

Un redémarrage peut effacer l’atelier privé d’un TED Web actif. Le contrôleur confirme la restauration, mais la lecture du candidat disparu bloque ensuite sa confirmation dans CAB.

## What Changes

- Conserver les sources qualifiées du candidat sous l’identité de sa génération avant la bascule.
- Relire les preuves et l’opération existantes après disparition de l’atelier.
- Refuser un instantané divergent ou une restauration non prouvée.

## Impact

Le parcours TED Web actif et ses preuves locales de restauration sont concernés. Le schéma PostgreSQL, le protocole du contrôleur et le chemin nominal de lecture de l’atelier restent identiques.
