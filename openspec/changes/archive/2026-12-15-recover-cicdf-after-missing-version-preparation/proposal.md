## Why

Une livraison CICDF peut échouer au contrôle de sa préparation de version dans le worker, alors que le prévol avait accepté des fichiers alignés. Une fois la préparation enregistrée, le reçu doit pouvoir reprendre avec ses preuves.

## What Changes

- Vérifier l’attestation de préparation avant l’admission.
- Ouvrir une reprise administrative après un échec certain de version, avant tout effet.
- Réutiliser le reçu, sa version et ses étapes protégées, et demander une nouvelle qualification si les sources ont changé.
