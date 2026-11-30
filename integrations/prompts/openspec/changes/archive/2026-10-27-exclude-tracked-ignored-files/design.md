## Séquence d'indexation

Depuis la racine du dépôt, obtenir avec `git ls-files -ci --exclude-standard
-z` la liste des chemins suivis ou déjà indexés qui correspondent aux règles
`.gitignore` et aux exclusions standard. Ne lire aucun contenu. Retirer chaque
chemin exact de l'index avec `git rm --cached --force --ignore-unmatch --
<CHEMIN>`. Cette opération conserve la copie de travail et prépare le retrait
du chemin de l'arbre Git au prochain commit.

Vérifier que la liste des chemins ignorés dans l'index est vide, puis exécuter
`git add -A -- .` pour indexer tout le reste. Le commit contient ainsi tous les
chemins non ignorés et aucun chemin ignoré déjà suivi. Ne jamais utiliser
`git add -f`.

## Limites

Le changement concerne le prochain commit et l'arbre Git qui en résulte. Il ne
réécrit pas les commits antérieurs. Les fichiers ignorés restent présents dans
la copie locale.
