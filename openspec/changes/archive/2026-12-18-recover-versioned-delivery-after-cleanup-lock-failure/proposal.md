## Why

Une livraison au commit local attesté peut s’interrompre en verrouillant une relation nullable lors du nettoyage des worktrees. Le même reçu reste protégé alors qu’aucun effet aval n’a été émis.

## What Changes

- Borner le verrou de nettoyage à la ligne de livraison.
- Admettre sur preuves la reprise du reçu versionné interrompu à cette frontière.
- Couvrir le cas par une qualification PostgreSQL et conserver la provenance CCAB.
