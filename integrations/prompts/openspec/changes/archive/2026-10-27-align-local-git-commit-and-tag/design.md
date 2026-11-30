## Séquence locale

Après validation du dépôt, de la branche attendue et de l'absence d'écritures
concurrentes, extraire l'identité locale depuis `project.env`, puis enregistrer
`user.name` et `user.email` dans la configuration locale de ce dépôt. Les
valeurs simples entourées d'une paire correspondante de guillemets simples ou
doubles sont acceptées sans exécuter le fichier ni interpréter de substitutions.

Avant indexation, repérer les chemins suivis ou indexés ignorés avec
`git ls-files -ci --exclude-standard -z` et les retirer de l'index avec
`git rm --cached --force --ignore-unmatch -- <CHEMIN>`, sans supprimer la copie
locale. Puis exécuter `git add .` depuis la racine. Les chemins ignorés restent
hors de l'arbre Git.

Après `git add .`, exécuter `git diff --cached --quiet`. Un index propre
termine l'étape sans commit ni tag. Sinon, afficher `git status --short`,
vérifier l'absence de changements non indexés, puis, si le projet ne fournit
pas de message ou de tag, générer une seule fois le message local
`date '+%Y.%m.%d.%H.%M'` et le tag `v` suivi du même horodatage. Vérifier que
`git show-ref --verify --quiet refs/tags/<TAG>` confirme l'absence du tag avant
le commit. Créer ensuite le commit puis le tag annoté
`git tag -a <TAG> -m <MESSAGE>` sur le commit obtenu.

## Échecs et reprise

Un échec de configuration, d'indexation, de commit ou de tag bloque la clôture
et les publications suivantes. Si le commit a réussi mais le tag a échoué,
conserver le SHA et reprendre uniquement la création ou la vérification du tag,
sans créer un second commit. Aucun tag n'est forcé ou remplacé.

## Publication distante

Les branches distantes déclarées sont remplacées par le même SHA local avec
`git push --force` dans l'ordre Forgejo, GitHub, GitLab. Chaque destination
reste évaluée avec ses propres variables et son résultat est vérifié après le
push. Cette évolution précise la base locale ; elle ne modifie pas les étapes
existantes de publication distante.
