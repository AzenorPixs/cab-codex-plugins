## ADDED Requirements

### Requirement: Refonte structurelle du Changelog avant Publication
CAB MUST contrôler le changelog en entier. CAB MUST refuser les titres, blocs de change et copies de journal encapsulés dans des puces. L’Action MUST indiquer les lignes fautives et la structure attendue et MUST rester ouverte jusqu’à la validation du document et de son index.

#### Scenario: Journal reproduit sous forme de puces
- **WHEN** le fil historique contient des titres ou un journal recopiés dans un bloc de modifications
- **THEN** CAB demande la refonte du document entier et une nouvelle soumission sur la même tentative
- **AND** l’ajout d’une nouvelle version correctement formée ne lève pas le refus.

#### Scenario: Refonte soumise
- **WHEN** un brouillon restructuré est soumis
- **THEN** CAB le compare à l’inventaire initial du RUN avant indexation et validation
- **AND** les versions, les changements identifiables, les dates établies et leurs descriptions sont conservés sans fabrication d’horodatage.
