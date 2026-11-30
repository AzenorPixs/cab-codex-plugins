# Conception

## Commit local

Après archivage, rapport de statistiques et nettoyage conditionnel du bilan de
blocage, indexer depuis la racine avec `git add -A -- .`. Cette opération
inclut les modifications préexistantes et tout l'état non ignoré. Ne pas ouvrir
les contenus des fichiers modifiés pour sélectionner ce qui entre dans le
commit. Conserver les règles `.gitignore`, l'exclusion des secrets, la branche
locale attendue, l'identité limitée à la commande et l'absence de commit vide.

## Publication distante

Chaque destination reprend le même SHA local vérifié, dans l'ordre Forgejo,
GitHub, puis GitLab. La branche est résolue depuis les variables du projet et
le SHA distant est vérifié après chaque push. Une étape requise en échec bloque
la suivante.

Avant chaque push, récupérer la branche ciblée et son SHA observé. Si la
branche distante est déjà sur le SHA local, ne rien pousser. Si elle est
ancêtre du commit local, utiliser une avance rapide. Si elle contient un
historique absent du dépôt local, pousser le SHA local avec
`--force-with-lease=refs/heads/<BRANCHE>:<SHA_DISTANT_OBSERVÉ>`. Ce lease
remplace l'historique divergent de la branche, mais refuse si son SHA a changé
depuis l'observation. Ne jamais utiliser `--force` ou `--mirror`. Après un
refus du lease, conserver les résultats déjà vérifiés et attendre une
réconciliation explicite avant la reprise.

## Maintien de l'agnosticité

Les prompts décrivent le comportement Git sans appeler d'outil ou de commande
propre à un projet de gestion. Les identifiants de projet, destinations,
branches et accès sont toujours résolus à partir des paramètres du projet
cible, selon ses règles de sécurité existantes.
