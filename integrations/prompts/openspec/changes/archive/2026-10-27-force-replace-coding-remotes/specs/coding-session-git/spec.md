## MODIFIED Requirements

### Requirement: Commit de l'état complet du projet

Les prompts de codage MUST effectuer, après archivage et les rapports requis,
un commit local de l'état complet non ignoré du projet. Ils MUST indexer depuis
la racine avec `git add -A -- .`, en incluant les modifications préexistantes,
sans examiner le contenu des fichiers modifiés pour décider de leur inclusion.
Ils MUST respecter `.gitignore`, vérifier la branche locale attendue et
l'absence d'écriture concurrente, et MUST NOT créer de commit vide. Si un
chemin ignoré déjà suivi reste dans l'index après l'indexation, le commit MUST
être bloqué sans désindexation automatique.

#### Scenario: Changements préexistants présents

- **WHEN** des changements préexistants non ignorés sont présents dans le
  projet avant la clôture du change
- **THEN** le commit local inclut ces changements avec le reste de l'état
  non ignoré du projet
- **AND THEN** le prompt n'inspecte pas leur contenu pour les sélectionner

#### Scenario: Chemin ignoré déjà suivi dans l'index

- **WHEN** un chemin ignoré déjà suivi demeure dans l'index après `git add -A -- .`
- **THEN** le prompt bloque le commit sans désindexer automatiquement ce chemin

### Requirement: Alignement d'une branche distante divergente

Après le commit local vérifié, les prompts MUST publier le même SHA sur les
destinations configurées, dans l'ordre Forgejo, GitHub, puis GitLab. Pour
chaque destination configurée, ils MUST remplacer la seule branche distante
déclarée avec `git push --force <URL_DE_DESTINATION>
HEAD:refs/heads/<BRANCHE_DISTANTE>`, quel que soit son contenu ou son
historique. Ils MUST vérifier après chaque push que la branche pointe sur le
SHA local et MUST NOT utiliser `--mirror` ni publier une autre branche.

#### Scenario: Branche distante déjà publiée

- **WHEN** la branche distante pointe déjà sur le SHA local
- **THEN** le prompt publie tout de même avec `--force` vers le ref déclaré
- **AND THEN** il vérifie que la branche distante pointe sur le SHA local

#### Scenario: Avance rapide possible

- **WHEN** la branche distante est ancêtre du commit local
- **THEN** le prompt publie tout de même avec `--force` vers le ref déclaré
- **AND THEN** il vérifie que la branche distante pointe sur le SHA local

#### Scenario: Branche distante divergente et stable

- **WHEN** la branche distante contient un historique absent du dépôt local
- **THEN** le push forcé la remplace par le SHA local sur cette seule branche
- **AND THEN** le prompt vérifie ce SHA avant de passer à la destination
  suivante

