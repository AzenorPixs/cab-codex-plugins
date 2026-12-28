## Why

L’indexation d’un rapport de blocage peut rester indéterminée après le déplacement du rapport dans l’archive OpenSpec. La réconciliation SGS actuelle ne sait vérifier que le rapport global. Un ancien verrou peut alors empêcher la clôture de plusieurs RUN déjà livrés.

## What Changes

- Étendre la réconciliation administrative existante au rapport de blocage archivé et livré.
- Vérifier l’absence du chemin retiré et la concordance de la copie archivée sur disque et dans Git.
- Conserver le reçu incertain et les livraisons. La clôture ordinaire reprend après libération du verrou vérifié.
