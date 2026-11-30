## MODIFIED Requirements

### Requirement: Commit de l'état complet du projet

Après archivage et rapports requis, les prompts MUST enregistrer l'identité
locale et indexer tous les chemins non ignorés avec `git add .` depuis la
racine, puis créer un commit et un tag annoté uniquement lorsqu'il existe un
changement indexé. Les changements préexistants sont inclus sans inspection
de leur contenu. La branche locale attendue et l'absence d'écriture concurrente
MUST être vérifiées ; aucun commit vide ni remplacement de tag n'est autorisé.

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
- **AND THEN** `git add .` conserve ce chemin hors de l'arbre du prochain commit

#### Scenario: Aucun changement indexé

- **WHEN** `git diff --cached --quiet` retourne zéro après `git add .`
- **THEN** le prompt termine l'étape sans commit ni tag

#### Scenario: Commit suivi d'un tag annoté

- **WHEN** des changements sont indexés et `git status --short` confirme qu'il
  n'y a pas de changement concurrent non indexé
- **THEN** le prompt crée un commit avec `git commit -m <MESSAGE>`
- **AND THEN** il crée un tag annoté sur ce commit avec
  `git tag -a <TAG> -m <MESSAGE>`

#### Scenario: Tag local déjà existant

- **WHEN** le tag prévu existe déjà avant le commit
- **THEN** le prompt bloque sans créer le commit ni remplacer le tag

#### Scenario: Identité et noms Git par défaut

- **WHEN** le projet ne fournit pas d'autres valeurs de message et de tag
- **THEN** le prompt génère une seule fois un message local au format
  `YYYY.MM.DD.HH.MM` et un tag `v` suivi de ce même horodatage
- **AND THEN** il enregistre `user.name` et `user.email` avec
  `git config --local` avant l'indexation

### Requirement: Alignement d'une branche distante divergente

Après le commit local vérifié, les prompts MUST publier le même SHA sur les
destinations configurées, dans l'ordre Forgejo, GitHub, puis GitLab. Pour
chaque destination configurée, ils MUST remplacer la seule branche distante
déclarée avec `git push --force <URL_DE_DESTINATION>
HEAD:refs/heads/<BRANCHE_DISTANTE>`, quel que soit son contenu ou son
historique. Ils MUST vérifier après le push que la branche pointe sur le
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

## REMOVED Requirements

### Requirement: Refus du lease si la branche évolue

Si la branche distante change après l'observation de son SHA, le lease MUST
refuser le push. Le prompt MUST bloquer la chaîne, conserver les résultats
précédents et attendre une réconciliation avant toute reprise.

#### Scenario: Branche distante modifiée pendant la publication

- **WHEN** la branche distante change après la lecture de son SHA
- **THEN** le lease refuse le push
- **AND THEN** le prompt ne force pas la publication et ne passe pas à la
  destination suivante
