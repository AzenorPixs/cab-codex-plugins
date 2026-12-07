## ADDED Requirements

### Requirement: Parcours d’un projet

Le protocole distribué CAB MUST définir le parcours à l’échelle du projet et
les preuves des onze états `intention`, `framing`, `framing_complete`,
`specifying`, `specification_complete`, `changes_declared`, `in_development`,
`released`, `operational`, `decommissioning` et `retired`. CAB MUST
NOT assimiler un état de change ou de session seul à un état du projet.

#### Scenario: Préparation de la réalisation

- **GIVEN** un référentiel couvrant le cadrage validé
- **WHEN** les changes déclarés couvrent le périmètre de la première réalisation et que l’implémentation reste à démarrer
- **THEN** le projet est à l’état `changes_declared`.

### Requirement: Détermination conjointe de l’état initial

En l’absence d’affectation `PROJECT_STATE`, CAB MUST fournir des observations
vérifiables sur le projet. Le LLM MUST motiver sa proposition à partir des
preuves et des sources applicables. CAB MUST vérifier ses observations
corrélées et leur fraîcheur avant toute écriture. L’ajout MUST préserver le
contenu existant et utiliser la révision du fichier observé.

#### Scenario: Proposition corroborée

- **GIVEN** une clé absente et une proposition motivée concordant avec les observations CAB
- **WHEN** le LLM soumet la décision pour cette révision
- **THEN** CAB ajoute la déclaration au fichier source et synchronise la valeur vérifiée.

#### Scenario: Absence d’accord ou source modifiée

- **WHEN** les preuves sont insuffisantes, une affectation est déjà présente ou la révision a changé
- **THEN** CAB MUST refuser l’écriture et permettre une nouvelle observation.
