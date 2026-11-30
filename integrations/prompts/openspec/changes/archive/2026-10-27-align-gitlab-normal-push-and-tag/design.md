## Remote GitLab

Résoudre l'URL depuis les variables GitLab, en préservant les sous-groupes.
Si le remote nommé localement est absent, l'ajouter avec cette URL. S'il existe
avec une URL différente, bloquer sans la réaligner. Utiliser les identifiants
locaux sans les inclure dans l'URL ou les sorties.

## Branche

Depuis la racine, pousser la branche locale déclarée vers la branche distante
avec `git push --set-upstream <REMOTE_GITLAB_NAME>
<BRANCHE_LOCALE>:<BRANCHE_DISTANTE>`. Ne pas ajouter `--force` ni
`--force-with-lease`, ne pas fusionner ou rebaser automatiquement. Un rejet,
notamment pour divergence, bloque la publication GitLab et la clôture.

## Tag

Après vérification de la branche, pousser le tag annoté créé avec le commit
par une commande séparée sans forçage :
`git push <REMOTE_GITLAB_NAME> refs/tags/<TAG>:refs/tags/<TAG>`. Vérifier que
le tag distant, une fois pelé, pointe sur le SHA local. Si le tag échoue après
la branche, conserver le succès de la branche, bloquer la clôture et reprendre
uniquement l'étape du tag si le commit local n'a pas changé.
