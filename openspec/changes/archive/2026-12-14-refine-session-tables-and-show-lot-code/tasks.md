# Tâches

- [x] 1. Persister le code de lot attesté par RUN et l’exposer à l’API et à Electric.
- [x] 2. Partager la présentation des en-têtes et des horodatages dans les six tableaux.
- [x] 3. Qualifier la migration et l’affichage sur le service actif TED, puis reporter les sources vérifiées.
- [x] 4. Vérifier OpenSpec, les documents et la préparation de l’archive.

## Preuves

- Validation visuelle accordée par le développeur le 14 décembre 2026. Tests navigateur dispensés.
- Reçu CAB 2544. Trois contrôles techniques en contexte TED actif, code de retour 0.
- PostgreSQL actif : colonnes `sessions.lot_codes` et `cab_core_sessionprojection.lot_code`. L’appel Electric renvoie HTTP 200 avec le champ `lot_code`.
- Revue et report TED attestés. Les huit empreintes des fichiers reportés concordent avec celles du candidat actif.
- Reçu CAB 2546. OpenSpec strict, code de retour 0.
