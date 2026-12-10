## ADDED Requirements

### Requirement: Priorité et second inventaire pour un lot FCM

FCM et FCMP MUST inventorier OpenSpec et les preuves CAB et SGS en lecture
seule. En l’absence de cible, ils MUST prioriser une lacune de réalisation
avérée parmi les changes pouvant progresser, puis une lacune de traçabilité.
Une absence normale ou une donnée indisponible MUST rester distinguée d’une
lacune avérée.

#### Scenario: Cible déterminée

- **WHEN** la cible a été indiquée par le développeur ou sélectionnée par le prompt
- **THEN** le prompt MUST refaire un inventaire centré sur cette cible dans tout le référentiel
- **AND** le prompt MUST proposer les changes compatibles avec les preuves de recouvrement, les limites et les exclusions.

#### Scenario: Aucune lacune éligible

- **WHEN** aucune lacune avérée ne justifie une sélection sans cible
- **THEN** le prompt MUST restituer ce résultat sans créer de change.
