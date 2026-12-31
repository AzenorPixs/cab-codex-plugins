## Why

Une bascule TED concurrente peut rencontrer une nouvelle préimage publiée alors que le candidat privé a déjà été qualifié. Des fichiers de test du worktree peuvent en outre différer des tests embarqués dans le paquet installé alors qu’aucun module de production n’a changé.

## What Changes

- Recalculer une fusion sans conflit des éditions d’un candidat avec les préimages actualisées vérifiées.
- Conserver les preuves du candidat précédent et exiger un nouveau build et de nouveaux essais de la révision fusionnée.
- Comparer les modules runtime et les fichiers cadrés indépendamment des modules de test non sélectionnés.
