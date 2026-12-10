# Publier les reprises d’archives dans le périmètre Git du change

## Why

Le retrait d’une archive impose le périmètre projet et inspecte la copie
principale. Un RUN GIT utilise un worktree et un index isolés. Les anciennes
tâches OpenSpec sans identifiant empêchent aussi de vérifier la couverture.

## What Changes

- Retirer les dossiers entièrement repris dans le worktree à l’étape 10.
- Publier la suppression exacte et la destination dans le même RUN GIT.
- Réconcilier la copie principale et SGS après vérification des forges.
- Accepter les tâches sans identifiant sur référence de leur document.
