## MODIFIED Requirements

### Requirement: Frontière initiale entre livraison et exploitation du projet

Une publication de paquet ou d’image vérifiée avec des changes ouverts MUST
permettre le calcul de `released`. Avec zéro change ouvert observé, elle MUST
permettre le calcul de `operational`. CAB MUST conserver séparément la preuve
éventuelle de l’usage effectif. Un jalon déjà atteint MUST NOT régresser
automatiquement.

#### Scenario: Projet en exploitation et évolution ultérieure
- **GIVEN** une publication vérifiée et zéro change ouvert
- **WHEN** la dernière archive est constatée puis un change est rouvert
- **THEN** CAB calcule `operational` et maintient ce jalon lors de la réouverture.

## ADDED Requirements

### Requirement: Calcul non régressif du parcours du projet

CAB MUST distinguer faits déterministes et maturité documentaire. Sans
publication, des changes déclarés et aucune réalisation prouvée donnent
`changes_declared`. Une preuve de réalisation ou une archive donne
`in_development`. Sans change actif ni archive, le LLM motive la maturité du
référentiel ou du cadrage. L’intention suppose zéro cadrage exploitable.

#### Scenario: Projet réalisé en attente de première publication
- **GIVEN** une archive, zéro change ouvert et aucune publication vérifiée
- **THEN** CAB retient `in_development` si la couverture des observations permet cette conclusion.

#### Scenario: Modification manuelle concurrente ou souveraine
- **WHEN** le développeur change la valeur dans `project.env`
- **THEN** CAB projette cette valeur, rejette les écritures fondées sur l’ancienne révision et ne réapplique pas automatiquement les mêmes faits pour l’écraser.
- **AND** un examen des jalons inférieurs requiert une demande explicite.
