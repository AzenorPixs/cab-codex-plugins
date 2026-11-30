## Remote GitHub

Résoudre l'URL depuis les variables GitHub. Si le remote nommé localement est
absent, l'ajouter avec l'URL déclarée. S'il existe avec une URL différente,
bloquer sans la réaligner. Les accès restent dans le processus local
d'authentification et la vérification TLS reste active.

## Branche

Récupérer les références du remote, puis publier la branche locale déclarée
avec `git push --force-with-lease --set-upstream <REMOTE_GITHUB_NAME>
<BRANCHE_LOCALE>:<BRANCHE_DISTANTE>`. Un lease refusé bloque sans nouvelle
tentative automatique, fusion ou rebase. Vérifier que la branche distante
pointe sur le SHA local.

## Tag

Après réussite de la branche, publier le tag annoté associé par un push séparé
sans forçage : `git push <REMOTE_GITHUB_NAME>
refs/tags/<TAG>:refs/tags/<TAG>`. Vérifier que le tag distant pelé pointe sur
le SHA local. En cas d'échec après réussite de la branche, conserver ce résultat,
bloquer GitLab et reprendre uniquement le tag si le commit local est inchangé.
