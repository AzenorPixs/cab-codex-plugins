## MODIFIED Requirements

### Requirement: Commit de l'état complet du projet

Après archivage et rapports, les prompts MUST committer tous les chemins
non ignorés, modifications préexistantes comprises. Vérifier branche locale et
absence d'écriture concurrente ; pas de commit vide. Avant `git add -A -- .`,
lister depuis la racine les chemins ignorés suivis ou indexés avec
`git ls-files -ci --exclude-standard -z`, les retirer par `git rm --cached`
sans supprimer les copies locales et vérifier que la liste est vide. Ne pas
lire le contenu modifié.

#### Scenario: Changements préexistants présents

- **WHEN** des changements préexistants non ignorés sont présents dans le
  projet avant la clôture du change
- **THEN** le commit local inclut ces changements avec le reste de l'état
  non ignoré du projet
- **AND THEN** le prompt n'inspecte pas leur contenu pour les sélectionner

#### Scenario: Chemin ignoré déjà suivi dans l'index

- **WHEN** un chemin ignoré déjà suivi reste dans l'index
- **THEN** le prompt le retire de l'index avec `git rm --cached` sans supprimer
  la copie locale
- **AND THEN** le prochain commit exclut ce chemin de son arbre Git
