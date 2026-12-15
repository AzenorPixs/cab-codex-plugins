## ADDED Requirements

### Requirement: Reprise de la Publication après rattachement au premier commit

CAB MUST préserver l’identité du RUN et sa version cible lorsqu’il réconcilie un index sans base après un refus du prévol de Publication.

#### Scenario: Nouvelle tentative après un refus sans livraison

- **WHEN** le reçu de Publication est terminé en échec avant création de livraison, le rapprochement de l’index est attesté et les références distantes attendues concordent
- **THEN** CAB MUST permettre une nouvelle tentative à l’étape 11 pour le même RUN, la même version et le même périmètre de publication
- **AND** CAB MUST conserver le reçu du refus initial, le changelog soumis et les attestations qui couvrent encore le candidat

#### Scenario: Qualification affectée

- **WHEN** le candidat issu du rapprochement ne correspond plus aux preuves de qualification
- **THEN** CAB MUST demander les contrôles affectés avant d’autoriser la Publication
