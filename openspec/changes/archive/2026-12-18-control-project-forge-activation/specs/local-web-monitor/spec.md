## ADDED Requirements

### Requirement: Interrupteur dans l’Overview d’édition d’une forge

L’Overview d’édition d’une forge distante MUST afficher un interrupteur accessible 0/1 en haut à droite du titre et refléter le réglage de la forge.

#### Scenario: Forge désactivée sur la page Forges

- **WHEN** l’état effectif de la forge est 0
- **THEN** sa carte MUST apparaître en niveaux de gris avec un libellé d’état et garder l’accès à l’Overview d’édition.
- **AND** elle MUST omettre les actions et résultats distants courants.

#### Scenario: Relecture après enregistrement

- **WHEN** l’administrateur enregistre et rouvre l’Overview
- **THEN** l’interrupteur MUST afficher l’état effectif enregistré pour cette forge.
