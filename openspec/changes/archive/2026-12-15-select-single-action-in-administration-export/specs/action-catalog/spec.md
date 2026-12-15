## ADDED Requirements

### Requirement: Sélection indépendante des prompts et mandats à exporter

Pour chaque famille cochée parmi Prompts et Mandats, le formulaire d’Administration MUST afficher une liste déroulante permettant de choisir tous les documents exportables ou un seul document. Le choix MUST être indépendant pour chaque famille et lié à l’aperçu. Les actions en corbeille MUST être exclues.

#### Scenario: Exporter tous les documents d’une famille

- **WHEN** la famille est cochée et la valeur « Tous les prompts » ou « Tous les mandats » est choisie
- **THEN** CAB prévisualise le référentiel complet dans sa destination configurée

#### Scenario: Exporter un seul document

- **WHEN** un code de prompt ou de mandat est sélectionné
- **THEN** CAB prévisualise uniquement le fichier Markdown courant de ce code pour cette famille

#### Scenario: Combiner des choix distincts

- **WHEN** les deux familles sont cochées et un document unique est choisi pour l’une
- **THEN** l’aperçu couvre le document choisi dans sa famille et le choix indépendant de l’autre famille
- **AND** CAB demande un nouvel aperçu si un choix change après la prévisualisation
