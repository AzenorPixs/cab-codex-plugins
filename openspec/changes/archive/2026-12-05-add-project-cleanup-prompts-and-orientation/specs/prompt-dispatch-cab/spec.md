## ADDED Requirements

### Requirement: Inventaire de nettoyage contrôlé du projet

NCP et NCPP MUST examiner les chemins dans la racine autorisée en
lecture seule. Ils MUST fonder leurs propositions sur les cadrages,
OpenSpec, le code et ses consommateurs. Chaque suppression MUST attendre
une validation explicite du développeur portant sur des chemins précis
et leur justification. Une limite de lecture ou un usage incertain MUST
être signalé.

#### Scenario: Inventaire direct ou piloté

- **WHEN** le développeur invoque NCP ou NCPP
- **THEN** PROMPT MUST résoudre respectivement le mode direct ou piloté. Le processus inventorie sans modifier le projet

#### Scenario: Sources obsolètes et fichiers étrangers

- **WHEN** un fichier est démontré obsolète ou un artefact sans usage pour le projet est établi
- **THEN** le prompt MUST présenter son chemin, la raison, les preuves et les contrôles du lot. Pour un dossier, la proposition MUST couvrir ses descendants

#### Scenario: Approbation limitée

- **WHEN** le développeur valide un lot précis
- **THEN** le prompt MUST revérifier sa portée et son état courant avant toute suppression autorisée

### Requirement: Orientation rapide vers le nettoyage contrôlé

DOP et DOPP MUST rechercher rapidement des indices de chemins étrangers
ou obsolètes dans la racine du projet. Ils MUST rapporter les constats et
les limites de l’échantillon avant de proposer NCP ou NCPP.

#### Scenario: Indices lors du diagnostic

- **WHEN** le diagnostic observe des résidus ou des sources possiblement obsolètes
- **THEN** DOP MUST orienter vers NCP et DOPP vers NCPP, en préservant leur phase d’analyse en lecture seule
