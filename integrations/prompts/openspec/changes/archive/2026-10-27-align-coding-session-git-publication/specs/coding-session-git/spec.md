# Session de codage — commits et publications Git

## ADDED Requirements

### Requirement: Commit de l'état complet du projet

Les prompts de codage MUST effectuer, après archivage et les rapports requis,
un commit local de l'état complet non ignoré du projet. Ils MUST indexer depuis
la racine avec `git add -A -- .`, en incluant les modifications préexistantes,
sans examiner le contenu des fichiers modifiés pour décider de leur inclusion.
Ils MUST respecter `.gitignore` et les protections applicables aux secrets,
vérifier la branche locale attendue et l'absence d'écriture concurrente, et
MUST NOT créer de commit vide.

#### Scenario: Changements préexistants présents

- **WHEN** des changements préexistants non ignorés sont présents dans le
  projet avant la clôture du change
- **THEN** le commit local inclut ces changements avec le reste de l'état
  non ignoré du projet
- **AND THEN** le prompt n'inspecte pas leur contenu pour les sélectionner

### Requirement: Publication séquentielle du même SHA

Après le commit local vérifié, les prompts MUST publier ce même SHA sur les
destinations configurées, dans l'ordre Forgejo, GitHub, puis GitLab. Ils MUST
vérifier le SHA distant après chaque push. Une destination absente ou non
configurée est rapportée comme non applicable. L'échec d'une destination
requise MUST bloquer la suivante.

#### Scenario: Publications réussies

- **WHEN** les destinations sont configurées et chaque push réussit
- **THEN** Forgejo, GitHub et GitLab pointent chacun sur le SHA du commit local
- **AND THEN** le bilan distingue le résultat de chaque destination

### Requirement: Alignement d'une branche distante divergente

Avant le push, le prompt MUST relever le SHA de la seule branche distante
déclarée. Si elle contient un historique absent du dépôt local, il MUST
employer `--force-with-lease` lié à ce SHA pour l'aligner sur le commit local.
Le prompt MUST NOT employer `--force` ou `--mirror`.

#### Scenario: Branche distante déjà publiée

- **WHEN** la branche distante pointe déjà sur le SHA local
- **THEN** le prompt rapporte l'égalité sans nouveau push

#### Scenario: Avance rapide possible

- **WHEN** la branche distante est ancêtre du commit local
- **THEN** le prompt publie le commit local par avance rapide

#### Scenario: Branche distante divergente et stable

- **WHEN** la branche distante contient un historique absent du dépôt local
  et n'a pas changé depuis la lecture de son SHA
- **THEN** le push avec lease la fait pointer sur le SHA local
- **AND THEN** le prompt vérifie le SHA distant avant de passer au fournisseur
  suivant

### Requirement: Refus du lease si la branche évolue

Si la branche distante change après l'observation de son SHA, le lease MUST
refuser le push. Le prompt MUST bloquer la chaîne, conserver les résultats
précédents et attendre une réconciliation avant toute reprise.

#### Scenario: Branche distante modifiée pendant la publication

- **WHEN** la branche distante change après la lecture de son SHA
- **THEN** le lease refuse le push
- **AND THEN** le prompt ne force pas la publication et ne passe pas à la
  destination suivante

### Requirement: Prompts agnostiques

Les prompts MUST résoudre l'identité, les dépôts distants, les branches et les
accès depuis les paramètres et cadrages du projet cible. Ils MUST NOT contenir
de commande ou de dépendance propre à un autre projet ou à un outil de gestion
de projets.

#### Scenario: Exécution dans un projet consommateur

- **WHEN** un prompt de codage s'exécute dans un projet consommateur
- **THEN** il résout l'identité, les destinations, les branches et les accès
  depuis le projet cible sans invoquer de commande d'un autre projet
